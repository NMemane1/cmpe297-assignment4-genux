"""MCP App: Web UI for the MCP server/client interaction demo."""
import json
import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="MCP Demo App")

# Import client inline to manage subprocess per-request
SERVER_PATH = os.path.join(os.path.dirname(__file__), "server.py")


def get_client():
    from client import McpClient
    return McpClient(SERVER_PATH)


@app.post("/api/initialize")
async def initialize():
    client = get_client()
    init = client.initialize()
    tools = client.list_tools()
    client.close()
    return {"server_info": init.get("result", {}).get("serverInfo", {}), "tools": tools}


@app.post("/api/call-tool")
async def call_tool(request: Request):
    body = await request.json()
    client = get_client()
    client.initialize()
    result = client.call_tool(body.get("name", ""), body.get("arguments", {}))
    client.close()
    return {"result": result, "tool": body.get("name")}


@app.post("/api/run-sequence")
async def run_sequence(request: Request):
    body = await request.json()
    calls = body.get("calls", [])
    client = get_client()
    client.initialize()
    results = []
    for c in calls:
        r = client.call_tool(c.get("name", ""), c.get("arguments", {}))
        results.append({"tool": c.get("name"), "arguments": c.get("arguments"), "result": r})
    client.close()
    return {"results": results}


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MCP Demo</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.container{max-width:1100px;margin:0 auto;padding:2rem}
h1{font-size:1.8rem;margin-bottom:.5rem;color:#60a5fa}
.subtitle{color:#94a3b8;margin-bottom:1.5rem;font-size:.9rem}
.mode-badge{display:inline-block;padding:.25rem .75rem;background:#1e3a5f;color:#60a5fa;border-radius:1rem;font-size:.75rem;font-weight:600;margin-bottom:1rem}
.flow{display:flex;align-items:center;gap:.5rem;margin-bottom:1.5rem;font-size:.85rem;color:#94a3b8;flex-wrap:wrap}
.flow-step{padding:.4rem .8rem;background:#1e293b;border-radius:.25rem;color:#e2e8f0}
.flow-arrow{color:#3b82f6}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
@media(max-width:768px){.grid{grid-template-columns:1fr}}
.panel{background:#1e293b;border-radius:.75rem;padding:1.5rem}
.panel-title{font-size:1rem;font-weight:600;margin-bottom:1rem;color:#94a3b8}
.server-info{padding:.75rem;background:#0f172a;border-radius:.5rem;margin-bottom:1rem;font-size:.8rem}
.server-info .label{color:#64748b}
.server-info .val{color:#22c55e}
.tool-cards{display:flex;flex-direction:column;gap:.5rem;margin-bottom:1rem}
.tool-card{padding:.75rem;background:#0f172a;border-radius:.5rem;border:1px solid #334155;cursor:pointer;transition:all .2s}
.tool-card:hover,.tool-card.active{border-color:#3b82f6}
.tool-card .name{color:#60a5fa;font-weight:600;font-size:.9rem}
.tool-card .desc{color:#94a3b8;font-size:.75rem;margin-top:.2rem}
.param-fields{margin-bottom:1rem}
.param-field{margin-bottom:.5rem}
.param-field label{display:block;font-size:.8rem;color:#94a3b8;margin-bottom:.2rem}
.param-field input{width:100%;padding:.5rem;border:1px solid #334155;border-radius:.4rem;background:#0f172a;color:#e2e8f0;font-size:.85rem}
.btn{padding:.6rem 1.2rem;border:none;border-radius:.4rem;color:white;cursor:pointer;font-weight:600;font-size:.9rem}
.btn-blue{background:#3b82f6}
.btn-green{background:#22c55e}
.btn-purple{background:#a855f7}
.results{max-height:400px;overflow-y:auto}
.result-item{padding:.75rem;background:#0f172a;border-radius:.5rem;margin-bottom:.5rem;border-left:3px solid #3b82f6}
.result-tool{color:#60a5fa;font-weight:600;font-size:.85rem}
.result-args{color:#a855f7;font-size:.75rem;font-family:monospace}
.result-text{color:#e2e8f0;font-size:.85rem;margin-top:.3rem;white-space:pre-wrap}
.presets{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:1rem}
.preset{padding:.3rem .6rem;border:1px solid #334155;border-radius:.25rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.7rem}
.preset:hover{background:#334155;color:#e2e8f0}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">MCP PROTOCOL</span>
<h1>Model Context Protocol Demo</h1>
<p class="subtitle">MCP server exposes tools via JSON-RPC. Client discovers and calls tools through the protocol.</p>
<div class="flow">
<span class="flow-step">Client Request</span><span class="flow-arrow">→</span>
<span class="flow-step">JSON-RPC / stdio</span><span class="flow-arrow">→</span>
<span class="flow-step">MCP Server</span><span class="flow-arrow">→</span>
<span class="flow-step">Tool Execution</span><span class="flow-arrow">→</span>
<span class="flow-step">Result</span>
</div>
<div class="server-info" id="serverInfo"><span class="label">Server:</span> <span class="val">Connecting...</span></div>
<div class="grid">
<div class="panel">
<div class="panel-title">Available Tools</div>
<div class="tool-cards" id="toolCards"></div>
<div class="param-fields" id="paramFields"></div>
<div style="display:flex;gap:.5rem">
<button class="btn btn-blue" onclick="callTool()">Call Tool</button>
<button class="btn btn-purple" onclick="runPreset()">Run All Demo</button>
</div>
<div class="presets" style="margin-top:1rem">
<button class="preset" onclick="quickCall('get_weather',{city:'San Jose'})">Weather: SJ</button>
<button class="preset" onclick="quickCall('get_weather',{city:'Tokyo'})">Weather: Tokyo</button>
<button class="preset" onclick="quickCall('calculate',{expression:'(42+18)*3'})">Calc: (42+18)*3</button>
<button class="preset" onclick="quickCall('search_docs',{query:'tools'})">Docs: tools</button>
<button class="preset" onclick="quickCall('get_time',{})">Get Time</button>
</div>
</div>
<div class="panel">
<div class="panel-title">Results</div>
<div class="results" id="results"><div style="color:#64748b;padding:.5rem">Call a tool to see results...</div></div>
</div>
</div>
</div>
<script>
let tools=[], selectedTool=null;

async function init(){
  const res=await(await fetch('/api/initialize',{method:'POST'})).json();
  document.getElementById('serverInfo').innerHTML=
    `<span class="label">Server:</span> <span class="val">${res.server_info.name} v${res.server_info.version}</span> | <span class="label">Tools:</span> <span class="val">${res.tools.length} available</span>`;
  tools=res.tools;
  renderTools();
}

function renderTools(){
  document.getElementById('toolCards').innerHTML=tools.map((t,i)=>
    `<div class="tool-card" id="tc_${i}" onclick="selectTool(${i})"><div class="name">${t.name}</div><div class="desc">${t.description}</div></div>`
  ).join('');
  if(tools.length)selectTool(0);
}

function selectTool(i){
  selectedTool=tools[i];
  document.querySelectorAll('.tool-card').forEach(c=>c.classList.remove('active'));
  document.getElementById('tc_'+i).classList.add('active');
  const schema=selectedTool.inputSchema||{};
  const props=schema.properties||{};
  document.getElementById('paramFields').innerHTML=Object.entries(props).map(([k,v])=>
    `<div class="param-field"><label>${k} (${v.type})</label><input type="text" id="param_${k}" placeholder="${k}"></div>`
  ).join('');
}

async function callTool(){
  if(!selectedTool)return;
  const schema=selectedTool.inputSchema||{};
  const props=schema.properties||{};
  const args={};
  Object.keys(props).forEach(k=>{
    const v=document.getElementById('param_'+k)?.value;
    if(v)args[k]=v;
  });
  const res=await(await fetch('/api/call-tool',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:selectedTool.name,arguments:args})})).json();
  addResult(res.tool,args,res.result);
}

async function quickCall(name,args){
  const res=await(await fetch('/api/call-tool',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,arguments:args})})).json();
  addResult(res.tool,args,res.result);
}

async function runPreset(){
  const calls=[
    {name:'get_weather',arguments:{city:'San Jose'}},
    {name:'calculate',arguments:{expression:'(100+200)*0.15'}},
    {name:'search_docs',arguments:{query:'transport'}},
    {name:'get_time',arguments:{}},
  ];
  const res=await(await fetch('/api/run-sequence',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({calls})})).json();
  res.results.forEach(r=>addResult(r.tool,r.arguments,r.result));
}

function addResult(tool,args,text){
  const el=document.getElementById('results');
  if(el.querySelector('[style]'))el.innerHTML='';
  el.innerHTML=`<div class="result-item"><div class="result-tool">${tool}</div><div class="result-args">${JSON.stringify(args)}</div><div class="result-text">${text}</div></div>`+el.innerHTML;
}

init();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9005)
