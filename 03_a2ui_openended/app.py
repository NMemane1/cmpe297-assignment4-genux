"""A2UI Open-ended Mode: AI generates raw HTML/CSS/JS injected into an iframe."""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="A2UI Open-ended Mode")

TEMPLATES = {
    "calculator": """<div style="max-width:300px;margin:2rem auto;font-family:system-ui;background:#1e293b;border-radius:1rem;padding:1.5rem;color:#e2e8f0">
<div id="display" style="background:#0f172a;border-radius:.5rem;padding:1rem;text-align:right;font-size:2rem;margin-bottom:1rem;min-height:3rem;word-break:break-all">0</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:.5rem">
<button onclick="cl()" style="grid-column:span 2;padding:.8rem;border:none;border-radius:.5rem;background:#ef4444;color:white;font-size:1.1rem;cursor:pointer">C</button>
<button onclick="ap('/')" style="padding:.8rem;border:none;border-radius:.5rem;background:#334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">/</button>
<button onclick="ap('*')" style="padding:.8rem;border:none;border-radius:.5rem;background:#334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">*</button>
<button onclick="ap('7')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">7</button>
<button onclick="ap('8')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">8</button>
<button onclick="ap('9')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">9</button>
<button onclick="ap('-')" style="padding:.8rem;border:none;border-radius:.5rem;background:#334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">-</button>
<button onclick="ap('4')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">4</button>
<button onclick="ap('5')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">5</button>
<button onclick="ap('6')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">6</button>
<button onclick="ap('+')" style="padding:.8rem;border:none;border-radius:.5rem;background:#334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">+</button>
<button onclick="ap('1')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">1</button>
<button onclick="ap('2')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">2</button>
<button onclick="ap('3')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">3</button>
<button onclick="eq()" style="grid-row:span 2;padding:.8rem;border:none;border-radius:.5rem;background:#3b82f6;color:white;font-size:1.3rem;cursor:pointer">=</button>
<button onclick="ap('0')" style="grid-column:span 2;padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">0</button>
<button onclick="ap('.')" style="padding:.8rem;border:none;border-radius:.5rem;background:#1e293b;border:1px solid #334155;color:#e2e8f0;font-size:1.1rem;cursor:pointer">.</button>
</div></div>
<script>let expr='0';function ap(c){if(expr==='0'&&c!=='.')expr='';expr+=c;document.getElementById('display').textContent=expr}function cl(){expr='0';document.getElementById('display').textContent='0'}function eq(){try{expr=String(eval(expr));document.getElementById('display').textContent=expr}catch(e){document.getElementById('display').textContent='Error';expr='0'}}</script>""",
    "clock": """<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:300px;font-family:system-ui;color:#e2e8f0">
<div id="time" style="font-size:4rem;font-weight:200;letter-spacing:.2rem;color:#60a5fa"></div>
<div id="date" style="font-size:1.2rem;color:#94a3b8;margin-top:.5rem"></div>
<div style="display:flex;gap:2rem;margin-top:2rem">
<div style="text-align:center"><div id="hours" style="font-size:2rem;color:#22c55e;font-weight:700">0</div><div style="font-size:.7rem;color:#64748b">HOURS</div></div>
<div style="text-align:center"><div id="mins" style="font-size:2rem;color:#f59e0b;font-weight:700">0</div><div style="font-size:.7rem;color:#64748b">MINUTES</div></div>
<div style="text-align:center"><div id="secs" style="font-size:2rem;color:#ef4444;font-weight:700">0</div><div style="font-size:.7rem;color:#64748b">SECONDS</div></div>
</div></div>
<script>function tick(){const n=new Date();document.getElementById('time').textContent=n.toLocaleTimeString();document.getElementById('date').textContent=n.toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'});document.getElementById('hours').textContent=n.getHours();document.getElementById('mins').textContent=n.getMinutes();document.getElementById('secs').textContent=n.getSeconds()}tick();setInterval(tick,1000)</script>""",
    "todo list": """<div style="max-width:400px;margin:2rem auto;font-family:system-ui;color:#e2e8f0">
<h2 style="color:#60a5fa;margin-bottom:1rem">Quick Todo</h2>
<div style="display:flex;gap:.5rem;margin-bottom:1rem">
<input id="ti" type="text" placeholder="Add task..." style="flex:1;padding:.6rem;border:1px solid #334155;border-radius:.4rem;background:#1e293b;color:#e2e8f0">
<button onclick="addT()" style="padding:.6rem 1rem;border:none;border-radius:.4rem;background:#3b82f6;color:white;cursor:pointer">Add</button>
</div><ul id="tl" style="list-style:none"></ul></div>
<script>let todos=[];function addT(){const i=document.getElementById('ti');if(!i.value)return;todos.push({text:i.value,done:false});i.value='';render()}function toggle(idx){todos[idx].done=!todos[idx].done;render()}function del(idx){todos.splice(idx,1);render()}function render(){document.getElementById('tl').innerHTML=todos.map((t,i)=>`<li style="display:flex;align-items:center;gap:.5rem;padding:.5rem;background:#1e293b;border-radius:.4rem;margin-bottom:.4rem;${t.done?'opacity:.5':''}"><input type="checkbox" ${t.done?'checked':''} onchange="toggle(${i})" style="accent-color:#22c55e"><span style="${t.done?'text-decoration:line-through':''};flex:1">${t.text}</span><button onclick="del(${i})" style="border:none;background:#ef4444;color:white;padding:.2rem .5rem;border-radius:.25rem;cursor:pointer;font-size:.8rem">X</button></li>`).join('')}document.getElementById('ti').addEventListener('keydown',e=>{if(e.key==='Enter')addT()})</script>""",
    "progress tracker": """<div style="max-width:500px;margin:2rem auto;font-family:system-ui;color:#e2e8f0">
<h2 style="color:#60a5fa;margin-bottom:1.5rem">Project Progress</h2>
<div id="bars"></div></div>
<script>const projects=[{name:'Frontend',pct:85,color:'#3b82f6'},{name:'Backend API',pct:72,color:'#22c55e'},{name:'Database',pct:95,color:'#a855f7'},{name:'Testing',pct:45,color:'#f59e0b'},{name:'Deployment',pct:30,color:'#ef4444'}];
document.getElementById('bars').innerHTML=projects.map(p=>`<div style="margin-bottom:1rem"><div style="display:flex;justify-content:space-between;margin-bottom:.3rem"><span>${p.name}</span><span style="color:${p.color}">${p.pct}%</span></div><div style="background:#1e293b;border-radius:1rem;height:.6rem;overflow:hidden"><div style="background:${p.color};height:100%;width:${p.pct}%;border-radius:1rem;transition:width 1s"></div></div></div>`).join('')</script>""",
}


@app.post("/api/generate")
async def generate(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "").lower()
    for key, html in TEMPLATES.items():
        if key in prompt or any(w in prompt for w in key.split()):
            return {"html": html, "matched": key}
    fallback = f"""<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:200px;font-family:system-ui;color:#e2e8f0">
<h2 style="color:#60a5fa">Generated UI for: "{body.get('prompt','')}"</h2>
<p style="color:#94a3b8;margin-top:1rem">This is a dynamically generated UI component. In a production system, this would be generated by an LLM producing full HTML/CSS/JS.</p>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-top:1.5rem">
<div style="background:#1e293b;padding:1.5rem;border-radius:.75rem;text-align:center"><div style="font-size:2rem;color:#3b82f6">42</div><div style="font-size:.8rem;color:#64748b">Items</div></div>
<div style="background:#1e293b;padding:1.5rem;border-radius:.75rem;text-align:center"><div style="font-size:2rem;color:#22c55e">98%</div><div style="font-size:.8rem;color:#64748b">Score</div></div>
<div style="background:#1e293b;padding:1.5rem;border-radius:.75rem;text-align:center"><div style="font-size:2rem;color:#a855f7">7</div><div style="font-size:.8rem;color:#64748b">Active</div></div>
</div></div>"""
    return {"html": fallback, "matched": "generic"}


@app.get("/api/examples")
async def examples():
    return list(TEMPLATES.keys())


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A2UI Open-ended Mode</title>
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
.prompt-row{display:flex;gap:.5rem;margin-bottom:1rem}
.prompt-row input{flex:1;padding:.75rem 1rem;border:1px solid #334155;border-radius:.5rem;background:#1e293b;color:#e2e8f0;font-size:1rem}
.prompt-row button{padding:.75rem 1.5rem;border:none;border-radius:.5rem;background:#3b82f6;color:white;font-weight:600;cursor:pointer}
.examples{display:flex;gap:.5rem;margin-bottom:1.5rem;flex-wrap:wrap}
.ex-btn{padding:.4rem .8rem;border:1px solid #334155;border-radius:.25rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.8rem}
.ex-btn:hover{background:#1e293b;color:#e2e8f0}
.preview-frame{background:#0f172a;border:1px solid #334155;border-radius:.75rem;min-height:350px;overflow:hidden}
iframe{width:100%;min-height:350px;border:none;background:#0f172a}
.code-view{margin-top:1rem;background:#1e293b;border-radius:.5rem;padding:1rem;max-height:250px;overflow:auto}
.code-view pre{font-family:monospace;font-size:.7rem;color:#94a3b8;white-space:pre-wrap}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">OPEN-ENDED MODE</span>
<h1>A2UI Open-ended Mode Demo</h1>
<p class="subtitle">AI generates raw HTML/CSS/JS that renders in a sandboxed iframe. Fully dynamic UI generation.</p>
<div class="flow">
<span class="flow-step">User Prompt</span><span class="flow-arrow">→</span>
<span class="flow-step">Generated HTML/CSS/JS</span><span class="flow-arrow">→</span>
<span class="flow-step">Live Preview in iframe</span>
</div>
<div class="prompt-row">
<input type="text" id="prompt" placeholder='Describe any UI: "calculator", "clock", "todo list", "progress tracker"...'>
<button onclick="gen()">Generate</button>
</div>
<div class="examples" id="examples"></div>
<div class="preview-frame"><iframe id="preview" sandbox="allow-scripts"></iframe></div>
<div class="code-view"><pre id="code">// Generated HTML will appear here</pre></div>
</div>
<script>
async function loadExamples(){
  const ex=await(await fetch('/api/examples')).json();
  document.getElementById('examples').innerHTML=ex.map(e=>
    `<button class="ex-btn" onclick="document.getElementById('prompt').value='${e}';gen()">${e}</button>`
  ).join('');
}
async function gen(){
  const prompt=document.getElementById('prompt').value;
  if(!prompt)return;
  const res=await(await fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt})})).json();
  document.getElementById('code').textContent=res.html;
  const iframe=document.getElementById('preview');
  const doc=iframe.contentDocument||iframe.contentWindow.document;
  doc.open();
  doc.write(`<!DOCTYPE html><html><head><style>body{margin:0;background:#0f172a;font-family:system-ui,sans-serif}</style></head><body>${res.html}</body></html>`);
  doc.close();
}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter')gen()});
loadExamples();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9003)
