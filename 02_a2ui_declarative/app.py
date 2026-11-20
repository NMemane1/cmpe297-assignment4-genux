"""A2UI Declarative Mode: AI returns a UI specification schema, frontend interprets it."""
import json
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="A2UI Declarative Mode")

UI_SPECS = {
    "contact form": {
        "type": "form",
        "title": "Contact Form",
        "description": "A simple contact form with validation",
        "fields": [
            {"name": "name", "type": "text", "label": "Full Name", "required": True, "placeholder": "John Doe"},
            {"name": "email", "type": "email", "label": "Email", "required": True, "placeholder": "john@example.com"},
            {"name": "subject", "type": "select", "label": "Subject", "options": ["General", "Support", "Sales", "Partnership"]},
            {"name": "priority", "type": "radio", "label": "Priority", "options": ["Low", "Medium", "High"]},
            {"name": "message", "type": "textarea", "label": "Message", "required": True, "placeholder": "Your message..."},
            {"name": "subscribe", "type": "checkbox", "label": "Subscribe to newsletter"},
        ],
        "submit": {"label": "Send Message", "color": "#3b82f6"},
    },
    "employee registration": {
        "type": "form",
        "title": "Employee Registration",
        "description": "New employee onboarding form",
        "fields": [
            {"name": "first_name", "type": "text", "label": "First Name", "required": True},
            {"name": "last_name", "type": "text", "label": "Last Name", "required": True},
            {"name": "email", "type": "email", "label": "Work Email", "required": True},
            {"name": "department", "type": "select", "label": "Department", "options": ["Engineering", "Marketing", "Sales", "HR", "Finance", "Operations"]},
            {"name": "role", "type": "text", "label": "Job Title", "required": True},
            {"name": "start_date", "type": "date", "label": "Start Date", "required": True},
            {"name": "remote", "type": "checkbox", "label": "Remote Worker"},
            {"name": "bio", "type": "textarea", "label": "Short Bio", "placeholder": "Tell us about yourself..."},
        ],
        "submit": {"label": "Register Employee", "color": "#22c55e"},
    },
    "survey": {
        "type": "form",
        "title": "Customer Satisfaction Survey",
        "description": "Help us improve our service",
        "fields": [
            {"name": "rating", "type": "range", "label": "Overall Satisfaction (1-10)", "min": 1, "max": 10, "value": 7},
            {"name": "recommend", "type": "radio", "label": "Would you recommend us?", "options": ["Definitely", "Probably", "Not Sure", "No"]},
            {"name": "best_feature", "type": "select", "label": "Best Feature", "options": ["Speed", "Reliability", "Support", "Price", "UI/UX"]},
            {"name": "improve", "type": "textarea", "label": "What can we improve?", "placeholder": "Your suggestions..."},
            {"name": "contact_ok", "type": "checkbox", "label": "OK to contact me for follow-up"},
        ],
        "submit": {"label": "Submit Survey", "color": "#a855f7"},
    },
    "dashboard config": {
        "type": "form",
        "title": "Dashboard Configuration",
        "description": "Customize your dashboard layout",
        "fields": [
            {"name": "theme", "type": "radio", "label": "Theme", "options": ["Dark", "Light", "Auto"]},
            {"name": "layout", "type": "select", "label": "Layout", "options": ["Grid", "List", "Kanban", "Timeline"]},
            {"name": "refresh_rate", "type": "range", "label": "Auto-refresh (seconds)", "min": 5, "max": 300, "value": 30},
            {"name": "show_charts", "type": "checkbox", "label": "Show Charts"},
            {"name": "show_tables", "type": "checkbox", "label": "Show Tables"},
            {"name": "show_alerts", "type": "checkbox", "label": "Show Alerts"},
            {"name": "timezone", "type": "select", "label": "Timezone", "options": ["UTC", "US/Pacific", "US/Eastern", "Europe/London", "Asia/Tokyo"]},
        ],
        "submit": {"label": "Save Configuration", "color": "#f59e0b"},
    },
}


@app.post("/api/generate-ui")
async def generate_ui(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "").lower().strip()
    for key, spec in UI_SPECS.items():
        if key in prompt or any(w in prompt for w in key.split()):
            return {"spec": spec, "matched": key}
    return {"spec": UI_SPECS["contact form"], "matched": "contact form (default)"}


@app.get("/api/presets")
async def presets():
    return [{"id": k, "title": v["title"]} for k, v in UI_SPECS.items()]


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A2UI Declarative Mode</title>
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
.presets{display:flex;gap:.5rem;margin-bottom:1.5rem;flex-wrap:wrap}
.preset-btn{padding:.4rem .8rem;border:1px solid #334155;border-radius:.25rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.8rem}
.preset-btn:hover{background:#1e293b;color:#e2e8f0}
.two-col{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
@media(max-width:768px){.two-col{grid-template-columns:1fr}}
.panel{background:#1e293b;border-radius:.75rem;padding:1.5rem}
.panel-title{font-size:1rem;font-weight:600;margin-bottom:1rem;color:#94a3b8}
.rendered-form{display:flex;flex-direction:column;gap:1rem}
.field-group{display:flex;flex-direction:column;gap:.3rem}
.field-label{font-size:.85rem;color:#94a3b8}
.field-label .req{color:#ef4444}
input[type=text],input[type=email],input[type=date],textarea,select{padding:.6rem .8rem;border:1px solid #334155;border-radius:.4rem;background:#0f172a;color:#e2e8f0;font-size:.9rem;width:100%}
textarea{min-height:80px;resize:vertical}
.radio-group,.checkbox-group{display:flex;gap:1rem;flex-wrap:wrap}
.radio-group label,.checkbox-group label{display:flex;align-items:center;gap:.4rem;font-size:.9rem;cursor:pointer}
input[type=range]{width:100%;accent-color:#3b82f6}
.range-val{font-size:.8rem;color:#60a5fa;text-align:right}
.submit-btn{padding:.75rem 1.5rem;border:none;border-radius:.5rem;color:white;font-weight:600;cursor:pointer;font-size:1rem;margin-top:.5rem}
.json-code{font-family:monospace;font-size:.7rem;color:#94a3b8;white-space:pre-wrap;max-height:500px;overflow:auto}
.form-title{font-size:1.3rem;font-weight:700;margin-bottom:.25rem}
.form-desc{font-size:.85rem;color:#64748b;margin-bottom:1rem}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">DECLARATIVE MODE</span>
<h1>A2UI Declarative Mode Demo</h1>
<p class="subtitle">Describe the UI you want in natural language. AI returns a declarative schema the frontend renders.</p>
<div class="flow">
<span class="flow-step">Natural Language</span><span class="flow-arrow">→</span>
<span class="flow-step">UI Schema (JSON)</span><span class="flow-arrow">→</span>
<span class="flow-step">Rendered Form/Dashboard</span>
</div>
<div class="prompt-row">
<input type="text" id="prompt" placeholder='Describe the UI you want, e.g. "contact form", "survey", "dashboard config"...'>
<button onclick="generate()">Generate UI</button>
</div>
<div class="presets" id="presets"></div>
<div class="two-col">
<div class="panel"><div class="panel-title">Rendered UI</div><div id="rendered"></div></div>
<div class="panel"><div class="panel-title">Declarative Schema (JSON)</div><div class="json-code" id="schema"></div></div>
</div>
</div>
<script>
async function loadPresets(){
  const p=await(await fetch('/api/presets')).json();
  document.getElementById('presets').innerHTML=p.map(x=>
    `<button class="preset-btn" onclick="document.getElementById('prompt').value='${x.id}';generate()">${x.title}</button>`
  ).join('');
}
async function generate(){
  const prompt=document.getElementById('prompt').value;
  if(!prompt)return;
  const res=await(await fetch('/api/generate-ui',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt})})).json();
  document.getElementById('schema').textContent=JSON.stringify(res.spec,null,2);
  renderSpec(res.spec);
}
function renderSpec(spec){
  const el=document.getElementById('rendered');
  if(spec.type==='form'){
    let html=`<div class="form-title">${spec.title}</div><div class="form-desc">${spec.description}</div><div class="rendered-form">`;
    spec.fields.forEach(f=>{
      html+=`<div class="field-group"><label class="field-label">${f.label}${f.required?' <span class="req">*</span>':''}</label>`;
      if(f.type==='text'||f.type==='email'||f.type==='date')
        html+=`<input type="${f.type}" placeholder="${f.placeholder||''}" ${f.required?'required':''}>`;
      else if(f.type==='textarea')
        html+=`<textarea placeholder="${f.placeholder||''}" ${f.required?'required':''}></textarea>`;
      else if(f.type==='select')
        html+=`<select>${(f.options||[]).map(o=>`<option>${o}</option>`).join('')}</select>`;
      else if(f.type==='radio')
        html+=`<div class="radio-group">${(f.options||[]).map(o=>`<label><input type="radio" name="${f.name}"> ${o}</label>`).join('')}</div>`;
      else if(f.type==='checkbox')
        html+=`<label class="checkbox-group"><input type="checkbox"> ${f.label}</label>`;
      else if(f.type==='range')
        html+=`<input type="range" min="${f.min||0}" max="${f.max||100}" value="${f.value||50}" oninput="this.nextElementSibling.textContent=this.value"><div class="range-val">${f.value||50}</div>`;
      html+=`</div>`;
    });
    html+=`<button class="submit-btn" style="background:${spec.submit.color}">${spec.submit.label}</button></div>`;
    el.innerHTML=html;
  }
}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter')generate()});
loadPresets();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9002)
