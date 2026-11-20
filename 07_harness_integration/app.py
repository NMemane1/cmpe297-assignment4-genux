"""Harness Integration: Chat interface with mixed text + UI components (cards, charts, tables, forms)."""
import json
import random
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="Harness Integration")

RESPONSES = {
    "dashboard": {
        "text": "Here's your project dashboard with key metrics and recent activity.",
        "components": [
            {"type": "stat_cards", "data": [
                {"label": "Active Tasks", "value": "23", "color": "#3b82f6"},
                {"label": "Completed", "value": "156", "color": "#22c55e"},
                {"label": "Blockers", "value": "3", "color": "#ef4444"},
                {"label": "Team Members", "value": "8", "color": "#a855f7"},
            ]},
            {"type": "chart", "chartType": "bar", "title": "Sprint Progress",
             "labels": ["Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4"],
             "datasets": [
                 {"label": "Planned", "data": [20, 25, 22, 28], "color": "#3b82f6"},
                 {"label": "Done", "data": [18, 23, 22, 15], "color": "#22c55e"},
             ]},
        ],
    },
    "table": {
        "text": "Here's the team member information you requested.",
        "components": [
            {"type": "table", "title": "Team Directory",
             "headers": ["Name", "Role", "Status", "Tasks"],
             "rows": [
                 ["Alice Chen", "Lead Engineer", "Active", "8"],
                 ["Bob Smith", "Senior Designer", "Active", "5"],
                 ["Carol Davis", "PM", "In Meeting", "12"],
                 ["Dan Lee", "DevOps", "Active", "6"],
                 ["Eve Brown", "QA Lead", "Away", "4"],
             ]},
        ],
    },
    "form": {
        "text": "I need a few details to create the task. Please fill out this form.",
        "components": [
            {"type": "form", "title": "Create New Task", "fields": [
                {"name": "title", "type": "text", "label": "Task Title", "placeholder": "Enter task title..."},
                {"name": "assignee", "type": "select", "label": "Assignee", "options": ["Alice", "Bob", "Carol", "Dan", "Eve"]},
                {"name": "priority", "type": "radio", "label": "Priority", "options": ["Low", "Medium", "High", "Critical"]},
                {"name": "description", "type": "textarea", "label": "Description", "placeholder": "Describe the task..."},
            ], "submit_label": "Create Task"},
        ],
    },
    "chart": {
        "text": "Here's the performance trend over the last 6 months.",
        "components": [
            {"type": "chart", "chartType": "line", "title": "Performance Trends",
             "labels": ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"],
             "datasets": [
                 {"label": "Response Time (ms)", "data": [120, 115, 108, 95, 88, 82], "color": "#22c55e"},
                 {"label": "Error Rate (%)", "data": [2.1, 1.8, 1.5, 1.2, 0.9, 0.7], "color": "#ef4444"},
             ]},
            {"type": "stat_cards", "data": [
                {"label": "Avg Response", "value": "82ms", "color": "#22c55e"},
                {"label": "Error Rate", "value": "0.7%", "color": "#ef4444"},
                {"label": "Uptime", "value": "99.98%", "color": "#3b82f6"},
            ]},
        ],
    },
    "help": {
        "text": "I can show you different types of UI components mixed with text. Try these commands:",
        "components": [
            {"type": "action_buttons", "buttons": [
                {"label": "Show Dashboard", "action": "dashboard"},
                {"label": "Show Table", "action": "table"},
                {"label": "Create Task", "action": "form"},
                {"label": "View Charts", "action": "chart"},
                {"label": "Quick Stats", "action": "stats"},
            ]},
        ],
    },
    "stats": {
        "text": "Here are the latest system metrics at a glance.",
        "components": [
            {"type": "stat_cards", "data": [
                {"label": "CPU", "value": "67%", "color": "#f59e0b"},
                {"label": "Memory", "value": "4.2GB", "color": "#3b82f6"},
                {"label": "Disk", "value": "45%", "color": "#22c55e"},
                {"label": "Network", "value": "1.2Gbps", "color": "#a855f7"},
                {"label": "Containers", "value": "24", "color": "#06b6d4"},
                {"label": "Alerts", "value": "2", "color": "#ef4444"},
            ]},
        ],
    },
}


@app.post("/api/chat")
async def chat(request: Request):
    body = await request.json()
    msg = body.get("message", "").lower().strip()
    for key in RESPONSES:
        if key in msg:
            return RESPONSES[key]
    if any(w in msg for w in ["hi", "hello", "hey", "start"]):
        return RESPONSES["help"]
    return {
        "text": f"I understood: \"{body.get('message', '')}\". Try asking for 'dashboard', 'table', 'form', 'chart', 'stats', or 'help'.",
        "components": [],
    }


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Harness Integration</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh;display:flex;flex-direction:column}
.header{padding:1rem 2rem;border-bottom:1px solid #1e293b}
.header h1{font-size:1.3rem;color:#60a5fa}
.header .sub{color:#94a3b8;font-size:.8rem}
.mode-badge{display:inline-block;padding:.2rem .6rem;background:#1e3a5f;color:#60a5fa;border-radius:1rem;font-size:.7rem;font-weight:600;margin-right:.5rem}
.chat-area{flex:1;overflow-y:auto;padding:1.5rem 2rem;max-width:900px;margin:0 auto;width:100%}
.msg{margin-bottom:1.5rem;animation:fadeIn .3s}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.msg-user{text-align:right}
.msg-user .bubble{display:inline-block;background:#3b82f6;padding:.6rem 1rem;border-radius:1rem 1rem 0 1rem;max-width:70%;text-align:left;font-size:.9rem}
.msg-ai .text{color:#e2e8f0;font-size:.9rem;margin-bottom:.75rem;line-height:1.5}
.comp-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:.75rem;margin-bottom:.75rem}
.comp-card{background:#1e293b;padding:1rem;border-radius:.6rem;text-align:center;border-left:3px solid}
.comp-card .val{font-size:1.5rem;font-weight:700}
.comp-card .lbl{font-size:.75rem;color:#94a3b8;margin-top:.25rem}
.comp-chart{background:#1e293b;border-radius:.6rem;padding:1rem;margin-bottom:.75rem}
.comp-chart-title{font-size:.85rem;color:#94a3b8;margin-bottom:.5rem}
.comp-table{background:#1e293b;border-radius:.6rem;padding:1rem;margin-bottom:.75rem;overflow-x:auto}
.comp-table-title{font-size:.85rem;color:#94a3b8;margin-bottom:.5rem}
table{width:100%;border-collapse:collapse}
th{text-align:left;padding:.4rem .6rem;border-bottom:1px solid #334155;color:#94a3b8;font-size:.75rem}
td{padding:.4rem .6rem;border-bottom:1px solid #0f172a;font-size:.8rem}
.comp-form{background:#1e293b;border-radius:.6rem;padding:1rem;margin-bottom:.75rem}
.comp-form-title{font-size:.85rem;color:#94a3b8;margin-bottom:.75rem}
.form-field{margin-bottom:.6rem}
.form-field label{display:block;font-size:.8rem;color:#94a3b8;margin-bottom:.2rem}
.form-field input,.form-field textarea,.form-field select{width:100%;padding:.5rem;border:1px solid #334155;border-radius:.3rem;background:#0f172a;color:#e2e8f0;font-size:.85rem}
.form-field textarea{min-height:60px;resize:vertical}
.radio-row{display:flex;gap:.75rem;flex-wrap:wrap}
.radio-row label{display:flex;align-items:center;gap:.3rem;font-size:.85rem;cursor:pointer}
.form-submit{padding:.5rem 1rem;border:none;border-radius:.3rem;background:#3b82f6;color:white;cursor:pointer;font-size:.85rem;margin-top:.5rem}
.action-btns{display:flex;gap:.5rem;flex-wrap:wrap}
.action-btn{padding:.5rem 1rem;border:1px solid #334155;border-radius:2rem;background:transparent;color:#60a5fa;cursor:pointer;font-size:.8rem;transition:all .2s}
.action-btn:hover{background:#1e3a5f;border-color:#3b82f6}
.input-bar{padding:1rem 2rem;border-top:1px solid #1e293b;max-width:900px;margin:0 auto;width:100%}
.input-row{display:flex;gap:.5rem}
.input-row input{flex:1;padding:.7rem 1rem;border:1px solid #334155;border-radius:2rem;background:#1e293b;color:#e2e8f0;font-size:.9rem}
.input-row button{padding:.7rem 1.2rem;border:none;border-radius:2rem;background:#3b82f6;color:white;cursor:pointer;font-weight:600}
.suggestions{display:flex;gap:.4rem;margin-top:.5rem;flex-wrap:wrap}
.sug{padding:.25rem .6rem;border:1px solid #334155;border-radius:1rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.7rem}
.sug:hover{background:#1e293b;color:#e2e8f0}
</style>
</head>
<body>
<div class="header"><span class="mode-badge">HARNESS</span><span style="font-size:1.1rem;font-weight:600;color:#60a5fa">AI Chat + UI Components</span><div class="sub">Chat interface with mixed text and interactive UI components</div></div>
<div class="chat-area" id="chatArea"></div>
<div class="input-bar">
<div class="input-row">
<input type="text" id="msgInput" placeholder="Type a message... try 'dashboard', 'table', 'chart', 'form'">
<button onclick="sendMsg()">Send</button>
</div>
<div class="suggestions">
<button class="sug" onclick="send('Show me the dashboard')">Dashboard</button>
<button class="sug" onclick="send('Show team table')">Team Table</button>
<button class="sug" onclick="send('Create a task form')">Create Task</button>
<button class="sug" onclick="send('Show charts')">Charts</button>
<button class="sug" onclick="send('Quick stats')">Stats</button>
<button class="sug" onclick="send('Help')">Help</button>
</div>
</div>
<script>
let chartInst=[];
function send(text){document.getElementById('msgInput').value=text;sendMsg()}

async function sendMsg(){
  const input=document.getElementById('msgInput');
  const msg=input.value.trim();
  if(!msg)return;
  input.value='';
  addUser(msg);
  const res=await(await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:msg})})).json();
  addAI(res);
}

function addUser(text){
  const area=document.getElementById('chatArea');
  area.innerHTML+=`<div class="msg msg-user"><div class="bubble">${text}</div></div>`;
  area.scrollTop=area.scrollHeight;
}

function addAI(res){
  const area=document.getElementById('chatArea');
  const div=document.createElement('div');div.className='msg msg-ai';
  let html=`<div class="text">${res.text}</div>`;
  (res.components||[]).forEach(c=>{
    if(c.type==='stat_cards'){
      html+=`<div class="comp-cards">${c.data.map(s=>`<div class="comp-card" style="border-color:${s.color}"><div class="val" style="color:${s.color}">${s.value}</div><div class="lbl">${s.label}</div></div>`).join('')}</div>`;
    }else if(c.type==='chart'){
      const id='ch_'+Math.random().toString(36).slice(2);
      html+=`<div class="comp-chart"><div class="comp-chart-title">${c.title}</div><canvas id="${id}"></canvas></div>`;
      setTimeout(()=>{
        const canvas=document.getElementById(id);if(!canvas)return;
        const colors=['#3b82f6','#22c55e','#a855f7','#f59e0b','#ef4444'];
        const ch=new Chart(canvas,{type:c.chartType,data:{labels:c.labels,datasets:c.datasets.map((d,i)=>({label:d.label,data:d.data,backgroundColor:d.color+'44',borderColor:d.color,borderWidth:2,fill:c.chartType==='line',tension:.3}))},options:{responsive:true,plugins:{legend:{labels:{color:'#94a3b8'}}},scales:{x:{ticks:{color:'#64748b'},grid:{color:'#1e293b'}},y:{ticks:{color:'#64748b'},grid:{color:'#334155'}}}}});
        chartInst.push(ch);
      },100);
    }else if(c.type==='table'){
      html+=`<div class="comp-table"><div class="comp-table-title">${c.title}</div><table><thead><tr>${c.headers.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${c.rows.map(r=>`<tr>${r.map(cell=>`<td>${cell}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    }else if(c.type==='form'){
      html+=`<div class="comp-form"><div class="comp-form-title">${c.title}</div>`;
      c.fields.forEach(f=>{
        html+=`<div class="form-field"><label>${f.label}</label>`;
        if(f.type==='text')html+=`<input type="text" placeholder="${f.placeholder||''}">`;
        else if(f.type==='textarea')html+=`<textarea placeholder="${f.placeholder||''}"></textarea>`;
        else if(f.type==='select')html+=`<select>${f.options.map(o=>`<option>${o}</option>`).join('')}</select>`;
        else if(f.type==='radio')html+=`<div class="radio-row">${f.options.map(o=>`<label><input type="radio" name="${f.name}"> ${o}</label>`).join('')}</div>`;
        html+=`</div>`;
      });
      html+=`<button class="form-submit" onclick="this.textContent='Submitted!';this.disabled=true">${c.submit_label||'Submit'}</button></div>`;
    }else if(c.type==='action_buttons'){
      html+=`<div class="action-btns">${c.buttons.map(b=>`<button class="action-btn" onclick="send('${b.action}')">${b.label}</button>`).join('')}</div>`;
    }
  });
  div.innerHTML=html;
  area.appendChild(div);
  area.scrollTop=area.scrollHeight;
}

document.getElementById('msgInput').addEventListener('keydown',e=>{if(e.key==='Enter')sendMsg()});
setTimeout(()=>send('hello'),500);
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9007)
