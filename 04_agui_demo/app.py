"""AGUI Demo: Agent with GUI tools that can inspect, manipulate, and report on UI elements."""
import json
import random
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="AGUI Demo")

VIRTUAL_DOM = {
    "header": {"tag": "nav", "text": "AGUI Dashboard", "visible": True, "style": {"background": "#1e293b", "color": "#e2e8f0"}},
    "sidebar": {"tag": "aside", "text": "Navigation", "visible": True, "children": ["Home", "Settings", "Profile", "Logout"]},
    "main_title": {"tag": "h1", "text": "Welcome to AGUI", "visible": True, "style": {"color": "#60a5fa"}},
    "counter": {"tag": "div", "text": "0", "visible": True, "style": {"fontSize": "2rem"}},
    "status_bar": {"tag": "div", "text": "Ready", "visible": True, "style": {"color": "#22c55e"}},
    "data_table": {"tag": "table", "visible": True, "rows": [
        ["Alice", "Engineer", "Active"],
        ["Bob", "Designer", "Away"],
        ["Carol", "Manager", "Active"],
    ]},
    "search_input": {"tag": "input", "value": "", "visible": True, "placeholder": "Search..."},
    "notification": {"tag": "div", "text": "", "visible": False, "style": {"color": "#f59e0b"}},
}

AGENT_TOOLS = {
    "inspect_element": "Returns properties of a named UI element",
    "click_element": "Simulates a click on a UI element",
    "set_value": "Sets the value of an input element",
    "toggle_visibility": "Shows or hides a UI element",
    "read_table": "Reads data from a table element",
    "update_text": "Updates the text content of an element",
    "get_screenshot": "Returns a text description of current UI state",
    "highlight_element": "Highlights an element with a colored border",
}


@app.post("/api/agent-action")
async def agent_action(request: Request):
    body = await request.json()
    tool = body.get("tool", "")
    target = body.get("target", "")
    value = body.get("value", "")
    steps = []

    if tool == "inspect_element":
        el = VIRTUAL_DOM.get(target)
        if el:
            steps.append({"action": "inspect", "target": target, "result": el})
            return {"steps": steps, "result": json.dumps(el, indent=2)}
        return {"steps": [], "error": f"Element '{target}' not found"}

    elif tool == "click_element":
        if target == "counter":
            cur = int(VIRTUAL_DOM["counter"]["text"])
            VIRTUAL_DOM["counter"]["text"] = str(cur + 1)
            steps.append({"action": "click", "target": "counter", "result": f"Counter incremented to {cur + 1}"})
        else:
            steps.append({"action": "click", "target": target, "result": f"Clicked {target}"})
        return {"steps": steps, "dom": VIRTUAL_DOM}

    elif tool == "set_value":
        if target in VIRTUAL_DOM and VIRTUAL_DOM[target]["tag"] == "input":
            VIRTUAL_DOM[target]["value"] = value
            steps.append({"action": "set_value", "target": target, "value": value})
            return {"steps": steps, "dom": VIRTUAL_DOM}
        return {"steps": [], "error": "Not an input element"}

    elif tool == "toggle_visibility":
        if target in VIRTUAL_DOM:
            VIRTUAL_DOM[target]["visible"] = not VIRTUAL_DOM[target]["visible"]
            vis = VIRTUAL_DOM[target]["visible"]
            steps.append({"action": "toggle", "target": target, "visible": vis})
            return {"steps": steps, "dom": VIRTUAL_DOM}
        return {"steps": [], "error": "Element not found"}

    elif tool == "read_table":
        el = VIRTUAL_DOM.get(target)
        if el and el["tag"] == "table":
            steps.append({"action": "read_table", "target": target, "rows": el["rows"]})
            return {"steps": steps, "result": el["rows"]}
        return {"steps": [], "error": "Not a table element"}

    elif tool == "update_text":
        if target in VIRTUAL_DOM:
            VIRTUAL_DOM[target]["text"] = value
            steps.append({"action": "update_text", "target": target, "new_text": value})
            return {"steps": steps, "dom": VIRTUAL_DOM}
        return {"steps": [], "error": "Element not found"}

    elif tool == "get_screenshot":
        desc = []
        for name, el in VIRTUAL_DOM.items():
            if el["visible"]:
                desc.append(f"[{el['tag']}#{name}] text='{el.get('text', el.get('value', ''))}' visible={el['visible']}")
        steps.append({"action": "screenshot", "elements_visible": len(desc)})
        return {"steps": steps, "result": "\n".join(desc)}

    elif tool == "highlight_element":
        if target in VIRTUAL_DOM:
            steps.append({"action": "highlight", "target": target, "color": value or "#f59e0b"})
            return {"steps": steps, "dom": VIRTUAL_DOM}
        return {"steps": [], "error": "Element not found"}

    return {"steps": [], "error": f"Unknown tool: {tool}"}


@app.post("/api/agent-run")
async def agent_run(request: Request):
    body = await request.json()
    task = body.get("task", "").lower()
    steps = []

    if "count" in task or "increment" in task or "click" in task:
        for i in range(3):
            cur = int(VIRTUAL_DOM["counter"]["text"])
            VIRTUAL_DOM["counter"]["text"] = str(cur + 1)
            steps.append({"tool": "click_element", "target": "counter", "result": f"Counter = {cur + 1}"})
        VIRTUAL_DOM["status_bar"]["text"] = "Counter updated by agent"
        steps.append({"tool": "update_text", "target": "status_bar", "result": "Status updated"})

    elif "inspect" in task or "audit" in task or "check" in task:
        for name, el in VIRTUAL_DOM.items():
            steps.append({"tool": "inspect_element", "target": name, "result": f"tag={el['tag']} visible={el['visible']}"})
        steps.append({"tool": "get_screenshot", "result": f"Audit complete: {len(VIRTUAL_DOM)} elements inspected"})

    elif "hide" in task or "show" in task:
        target = "notification" if "notif" in task else "sidebar"
        VIRTUAL_DOM[target]["visible"] = "show" in task
        steps.append({"tool": "toggle_visibility", "target": target, "result": f"{'Shown' if 'show' in task else 'Hidden'} {target}"})

    elif "search" in task or "find" in task:
        query = task.split("for")[-1].strip() if "for" in task else "test"
        VIRTUAL_DOM["search_input"]["value"] = query
        steps.append({"tool": "set_value", "target": "search_input", "value": query})
        matching = [r for r in VIRTUAL_DOM["data_table"]["rows"] if any(query.lower() in c.lower() for c in r)]
        steps.append({"tool": "read_table", "result": f"Found {len(matching)} matching rows"})

    elif "table" in task or "data" in task or "read" in task:
        steps.append({"tool": "read_table", "target": "data_table", "result": VIRTUAL_DOM["data_table"]["rows"]})

    else:
        steps.append({"tool": "get_screenshot", "result": "Captured current UI state"})
        steps.append({"tool": "inspect_element", "target": "main_title", "result": VIRTUAL_DOM["main_title"]["text"]})
        VIRTUAL_DOM["status_bar"]["text"] = f"Agent processed: {task}"
        steps.append({"tool": "update_text", "target": "status_bar", "result": f"Status: {task}"})

    return {"task": task, "steps": steps, "dom": VIRTUAL_DOM}


@app.get("/api/tools")
async def tools():
    return AGENT_TOOLS


@app.get("/api/elements")
async def elements():
    return list(VIRTUAL_DOM.keys())


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AGUI Demo</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.container{max-width:1200px;margin:0 auto;padding:2rem}
h1{font-size:1.8rem;margin-bottom:.5rem;color:#60a5fa}
.subtitle{color:#94a3b8;margin-bottom:1.5rem;font-size:.9rem}
.mode-badge{display:inline-block;padding:.25rem .75rem;background:#1e3a5f;color:#60a5fa;border-radius:1rem;font-size:.75rem;font-weight:600;margin-bottom:1rem}
.layout{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
@media(max-width:768px){.layout{grid-template-columns:1fr}}
.panel{background:#1e293b;border-radius:.75rem;padding:1.5rem}
.panel-title{font-size:1rem;font-weight:600;margin-bottom:1rem;color:#94a3b8;display:flex;align-items:center;gap:.5rem}
.task-row{display:flex;gap:.5rem;margin-bottom:1rem}
.task-row input{flex:1;padding:.6rem .8rem;border:1px solid #334155;border-radius:.4rem;background:#0f172a;color:#e2e8f0;font-size:.9rem}
.task-row button{padding:.6rem 1rem;border:none;border-radius:.4rem;background:#3b82f6;color:white;cursor:pointer;font-weight:600}
.tool-grid{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;margin-bottom:1rem}
.tool-btn{padding:.5rem;border:1px solid #334155;border-radius:.4rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.75rem;text-align:left}
.tool-btn:hover{background:#334155;color:#e2e8f0}
.tool-btn.active{border-color:#3b82f6;color:#3b82f6}
.param-row{display:flex;gap:.5rem;margin-bottom:1rem}
.param-row select,.param-row input{flex:1;padding:.5rem;border:1px solid #334155;border-radius:.4rem;background:#0f172a;color:#e2e8f0;font-size:.85rem}
.param-row button{padding:.5rem .8rem;border:none;border-radius:.4rem;background:#22c55e;color:white;cursor:pointer;font-size:.85rem}
.steps-log{max-height:300px;overflow-y:auto;font-family:monospace;font-size:.75rem}
.step{padding:.5rem .75rem;margin-bottom:.4rem;background:#0f172a;border-radius:.4rem;border-left:3px solid #3b82f6}
.step .tool-name{color:#60a5fa;font-weight:600}
.step .target{color:#a855f7}
.step .result{color:#94a3b8}
.vdom-view{font-family:monospace;font-size:.7rem;color:#94a3b8;max-height:300px;overflow:auto;background:#0f172a;border-radius:.5rem;padding:.75rem}
.el-row{padding:.3rem .5rem;margin-bottom:.3rem;border-radius:.25rem;cursor:pointer;transition:background .2s}
.el-row:hover{background:#1e293b}
.el-row.visible{border-left:3px solid #22c55e}
.el-row.hidden{border-left:3px solid #ef4444;opacity:.5}
.el-name{color:#60a5fa;font-weight:600}
.el-tag{color:#a855f7}
.el-text{color:#e2e8f0}
.presets{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:1rem}
.preset{padding:.3rem .6rem;border:1px solid #334155;border-radius:.25rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.7rem}
.preset:hover{background:#334155;color:#e2e8f0}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">AGUI DEMO</span>
<h1>Agent GUI Interaction Demo</h1>
<p class="subtitle">An agent that uses GUI tools to inspect, manipulate, and report on UI elements in a virtual DOM.</p>
<div class="layout">
<div class="panel">
<div class="panel-title">Agent Controls</div>
<div class="task-row">
<input type="text" id="task" placeholder="Describe a task: 'click the counter 3 times', 'audit all elements'...">
<button onclick="runTask()">Run Agent</button>
</div>
<div class="presets" id="presets"></div>
<div class="panel-title" style="margin-top:1rem">Manual Tool Use</div>
<div class="tool-grid" id="toolGrid"></div>
<div class="param-row">
<select id="targetEl"></select>
<input type="text" id="valueParam" placeholder="Value (optional)">
<button onclick="runTool()">Execute</button>
</div>
<div class="panel-title" style="margin-top:1rem">Agent Steps Log</div>
<div class="steps-log" id="stepsLog"><div style="color:#64748b;padding:.5rem">Run a task or tool to see agent steps...</div></div>
</div>
<div class="panel">
<div class="panel-title">Virtual DOM State</div>
<div class="vdom-view" id="vdomView"></div>
</div>
</div>
</div>
<script>
let selectedTool='inspect_element';
const presetTasks=['Click counter 3 times','Audit all elements','Hide sidebar','Show notification','Search for Alice','Read table data'];

async function init(){
  const tools=await(await fetch('/api/tools')).json();
  document.getElementById('toolGrid').innerHTML=Object.entries(tools).map(([k,v])=>
    `<button class="tool-btn${k===selectedTool?' active':''}" onclick="selectTool('${k}',this)" title="${v}">${k.replace(/_/g,' ')}</button>`
  ).join('');
  const els=await(await fetch('/api/elements')).json();
  document.getElementById('targetEl').innerHTML=els.map(e=>`<option value="${e}">${e}</option>`).join('');
  document.getElementById('presets').innerHTML=presetTasks.map(t=>
    `<button class="preset" onclick="document.getElementById('task').value='${t}';runTask()">${t}</button>`
  ).join('');
  renderDOM();
}

function selectTool(t,btn){
  selectedTool=t;
  document.querySelectorAll('.tool-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
}

async function runTool(){
  const target=document.getElementById('targetEl').value;
  const value=document.getElementById('valueParam').value;
  const res=await(await fetch('/api/agent-action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tool:selectedTool,target,value})})).json();
  logSteps(res.steps||[]);
  if(res.dom)renderDOMData(res.dom);
  else renderDOM();
}

async function runTask(){
  const task=document.getElementById('task').value;
  if(!task)return;
  const res=await(await fetch('/api/agent-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task})})).json();
  logSteps(res.steps||[]);
  if(res.dom)renderDOMData(res.dom);
  else renderDOM();
}

function logSteps(steps){
  const log=document.getElementById('stepsLog');
  log.innerHTML=steps.map((s,i)=>
    `<div class="step"><span class="tool-name">[${i+1}] ${s.tool||s.action}</span> <span class="target">${s.target||''}</span><br><span class="result">${typeof s.result==='object'?JSON.stringify(s.result):s.result||''}</span></div>`
  ).join('')||'<div style="color:#64748b;padding:.5rem">No steps executed</div>';
}

async function renderDOM(){
  const res=await(await fetch('/api/agent-action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tool:'get_screenshot'})})).json();
  const lines=(res.result||'').split('\\n');
  document.getElementById('vdomView').innerHTML=lines.map(l=>
    `<div class="el-row visible">${l}</div>`
  ).join('');
}

function renderDOMData(dom){
  document.getElementById('vdomView').innerHTML=Object.entries(dom).map(([name,el])=>
    `<div class="el-row ${el.visible?'visible':'hidden'}"><span class="el-name">${name}</span> <span class="el-tag">&lt;${el.tag}&gt;</span> <span class="el-text">${el.text||el.value||''}</span> ${el.visible?'':'[HIDDEN]'}</div>`
  ).join('');
}

document.getElementById('task').addEventListener('keydown',e=>{if(e.key==='Enter')runTask()});
init();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9004)
