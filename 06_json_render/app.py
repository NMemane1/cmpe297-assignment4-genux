"""JSON Auto-Render: Paste any JSON and get an automatic visualization (tables, charts, trees, stats)."""
import json
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="JSON Auto-Render")

SAMPLE_DATA = {
    "api_response": {
        "status": "success",
        "data": {
            "users": [
                {"id": 1, "name": "Alice Chen", "role": "Engineer", "projects": 12, "rating": 4.8},
                {"id": 2, "name": "Bob Smith", "role": "Designer", "projects": 8, "rating": 4.5},
                {"id": 3, "name": "Carol Davis", "role": "Manager", "projects": 15, "rating": 4.9},
                {"id": 4, "name": "Dan Lee", "role": "Engineer", "projects": 10, "rating": 4.6},
                {"id": 5, "name": "Eve Brown", "role": "Analyst", "projects": 6, "rating": 4.3},
            ],
            "summary": {"total": 5, "avg_rating": 4.62, "total_projects": 51},
        },
        "timestamp": "2026-11-19T10:30:00Z",
    },
    "metrics": {
        "cpu": [65, 72, 68, 80, 75, 70, 85, 78, 72, 68],
        "memory": [4.2, 4.5, 4.3, 4.8, 4.6, 4.4, 5.1, 4.7, 4.5, 4.3],
        "requests_per_sec": [2340, 2510, 2280, 2690, 2450, 2380, 2890, 2560, 2410, 2300],
        "labels": ["10:00", "10:05", "10:10", "10:15", "10:20", "10:25", "10:30", "10:35", "10:40", "10:45"],
    },
    "config": {
        "app": {"name": "MyService", "version": "2.1.0", "debug": False},
        "database": {"host": "db.example.com", "port": 5432, "pool_size": 10, "ssl": True},
        "cache": {"enabled": True, "ttl": 300, "max_size": "512MB"},
        "features": {"dark_mode": True, "beta_access": False, "analytics": True},
    },
    "sales_data": [
        {"month": "Jul", "revenue": 32000, "expenses": 24000, "profit": 8000},
        {"month": "Aug", "revenue": 38000, "expenses": 26000, "profit": 12000},
        {"month": "Sep", "revenue": 41000, "expenses": 27000, "profit": 14000},
        {"month": "Oct", "revenue": 39000, "expenses": 25000, "profit": 14000},
        {"month": "Nov", "revenue": 45000, "expenses": 28000, "profit": 17000},
        {"month": "Dec", "revenue": 52000, "expenses": 30000, "profit": 22000},
    ],
}


def analyze_json(data):
    """Determine what visualizations fit the data shape."""
    viz_types = []
    if isinstance(data, list):
        if data and isinstance(data[0], dict):
            viz_types.append("table")
            num_keys = [k for k, v in data[0].items() if isinstance(v, (int, float))]
            str_keys = [k for k, v in data[0].items() if isinstance(v, str)]
            if num_keys and str_keys:
                viz_types.append("chart")
        elif data and isinstance(data[0], (int, float)):
            viz_types.append("sparkline")
            viz_types.append("stats")
    elif isinstance(data, dict):
        has_arrays = any(isinstance(v, list) for v in data.values())
        has_nested = any(isinstance(v, dict) for v in data.values())
        has_numbers = any(isinstance(v, (int, float)) for v in data.values())
        if has_arrays:
            viz_types.append("multi_chart")
        if has_nested:
            viz_types.append("tree")
        if has_numbers:
            viz_types.append("stats")
        list_vals = {k: v for k, v in data.items() if isinstance(v, list) and v and isinstance(v[0], dict)}
        if list_vals:
            viz_types.append("table")
    if not viz_types:
        viz_types.append("raw")
    return viz_types


@app.post("/api/analyze")
async def api_analyze(request: Request):
    body = await request.json()
    raw = body.get("json_text", "")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON: {e}"}
    viz_types = analyze_json(data)
    return {"data": data, "viz_types": viz_types}


@app.get("/api/samples")
async def samples():
    return {k: json.dumps(v, indent=2)[:100] + "..." for k, v in SAMPLE_DATA.items()}


@app.get("/api/sample/{name}")
async def get_sample(name: str):
    if name in SAMPLE_DATA:
        return {"json_text": json.dumps(SAMPLE_DATA[name], indent=2), "name": name}
    return {"error": "Sample not found"}


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JSON Auto-Render</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.container{max-width:1200px;margin:0 auto;padding:2rem}
h1{font-size:1.8rem;margin-bottom:.5rem;color:#60a5fa}
.subtitle{color:#94a3b8;margin-bottom:1.5rem;font-size:.9rem}
.mode-badge{display:inline-block;padding:.25rem .75rem;background:#1e3a5f;color:#60a5fa;border-radius:1rem;font-size:.75rem;font-weight:600;margin-bottom:1rem}
.flow{display:flex;align-items:center;gap:.5rem;margin-bottom:1.5rem;font-size:.85rem;color:#94a3b8;flex-wrap:wrap}
.flow-step{padding:.4rem .8rem;background:#1e293b;border-radius:.25rem;color:#e2e8f0}
.flow-arrow{color:#3b82f6}
.samples{display:flex;gap:.5rem;margin-bottom:1rem;flex-wrap:wrap}
.sample-btn{padding:.4rem .8rem;border:1px solid #334155;border-radius:.25rem;background:transparent;color:#94a3b8;cursor:pointer;font-size:.8rem}
.sample-btn:hover{background:#1e293b;color:#e2e8f0}
.input-area{margin-bottom:1.5rem}
textarea{width:100%;min-height:120px;padding:1rem;border:1px solid #334155;border-radius:.5rem;background:#1e293b;color:#e2e8f0;font-family:monospace;font-size:.8rem;resize:vertical}
.btn-row{display:flex;gap:.5rem;margin-top:.5rem}
.btn{padding:.6rem 1.2rem;border:none;border-radius:.4rem;color:white;cursor:pointer;font-weight:600}
.btn-blue{background:#3b82f6}
.viz-badges{display:flex;gap:.4rem;margin-bottom:1rem;flex-wrap:wrap}
.viz-badge{padding:.3rem .6rem;background:#334155;border-radius:.25rem;font-size:.75rem;color:#e2e8f0}
.render-area{display:grid;gap:1.5rem}
.viz-panel{background:#1e293b;border-radius:.75rem;padding:1.5rem}
.viz-title{font-size:1rem;font-weight:600;margin-bottom:1rem;color:#94a3b8}
.stats-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem;margin-bottom:1rem}
.stat{background:#0f172a;padding:1rem;border-radius:.5rem;text-align:center}
.stat-val{font-size:1.5rem;font-weight:700;color:#60a5fa}
.stat-lbl{font-size:.75rem;color:#94a3b8;margin-top:.25rem}
table{width:100%;border-collapse:collapse}
th{text-align:left;padding:.5rem .75rem;border-bottom:1px solid #334155;color:#94a3b8;font-size:.8rem}
td{padding:.5rem .75rem;border-bottom:1px solid #0f172a;font-size:.85rem}
.tree{font-family:monospace;font-size:.8rem;line-height:1.6}
.tree-key{color:#60a5fa}
.tree-str{color:#22c55e}
.tree-num{color:#f59e0b}
.tree-bool{color:#a855f7}
.tree-null{color:#ef4444}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">JSON AUTO-RENDER</span>
<h1>JSON to Auto-Visualization</h1>
<p class="subtitle">Paste any JSON. The system analyzes the structure and automatically picks the best visualization.</p>
<div class="flow">
<span class="flow-step">Raw JSON</span><span class="flow-arrow">→</span>
<span class="flow-step">Structure Analysis</span><span class="flow-arrow">→</span>
<span class="flow-step">Auto Visualization</span>
</div>
<div class="samples" id="samples"></div>
<div class="input-area">
<textarea id="jsonInput" placeholder='Paste JSON here or click a sample above...'></textarea>
<div class="btn-row"><button class="btn btn-blue" onclick="render()">Render</button></div>
</div>
<div class="viz-badges" id="vizBadges"></div>
<div class="render-area" id="renderArea"></div>
</div>
<script>
let charts=[];

async function loadSamples(){
  const s=await(await fetch('/api/samples')).json();
  document.getElementById('samples').innerHTML=Object.keys(s).map(k=>
    `<button class="sample-btn" onclick="loadSample('${k}')">${k.replace(/_/g,' ')}</button>`
  ).join('');
}

async function loadSample(name){
  const s=await(await fetch('/api/sample/'+name)).json();
  document.getElementById('jsonInput').value=s.json_text;
  render();
}

async function render(){
  charts.forEach(c=>c.destroy());charts=[];
  const text=document.getElementById('jsonInput').value;
  if(!text)return;
  const res=await(await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({json_text:text})})).json();
  if(res.error){document.getElementById('renderArea').innerHTML=`<div class="viz-panel" style="color:#ef4444">${res.error}</div>`;return}
  document.getElementById('vizBadges').innerHTML=res.viz_types.map(t=>`<span class="viz-badge">${t}</span>`).join('');
  const area=document.getElementById('renderArea');
  area.innerHTML='';
  res.viz_types.forEach(vt=>renderViz(area,vt,res.data));
}

function renderViz(area,type,data){
  const panel=document.createElement('div');panel.className='viz-panel';
  if(type==='table'){
    let rows=data;
    if(!Array.isArray(data)){
      for(const v of Object.values(data)){
        if(Array.isArray(v)&&v.length&&typeof v[0]==='object'){rows=v;break}
        if(typeof v==='object'&&v!==null){
          for(const vv of Object.values(v)){
            if(Array.isArray(vv)&&vv.length&&typeof vv[0]==='object'){rows=vv;break}
          }
          if(Array.isArray(rows))break;
        }
      }
    }
    if(Array.isArray(rows)&&rows.length&&typeof rows[0]==='object'){
      const keys=Object.keys(rows[0]);
      panel.innerHTML=`<div class="viz-title">Table View</div><table><thead><tr>${keys.map(k=>`<th>${k}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${keys.map(k=>`<td>${r[k]}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
    }
  }else if(type==='chart'){
    const rows=Array.isArray(data)?data:[];
    if(rows.length&&typeof rows[0]==='object'){
      const keys=Object.keys(rows[0]);
      const strKey=keys.find(k=>typeof rows[0][k]==='string');
      const numKeys=keys.filter(k=>typeof rows[0][k]==='number');
      const colors=['#3b82f6','#22c55e','#a855f7','#f59e0b','#ef4444'];
      panel.innerHTML=`<div class="viz-title">Chart View</div><canvas id="ch_${Math.random().toString(36).slice(2)}"></canvas>`;
      area.appendChild(panel);
      const canvas=panel.querySelector('canvas');
      const ch=new Chart(canvas,{type:'bar',data:{
        labels:rows.map(r=>r[strKey]),
        datasets:numKeys.map((k,i)=>({label:k,data:rows.map(r=>r[k]),backgroundColor:colors[i%5]+'66',borderColor:colors[i%5],borderWidth:2}))
      },options:{responsive:true,plugins:{legend:{labels:{color:'#94a3b8'}}},scales:{x:{ticks:{color:'#64748b'},grid:{color:'#1e293b'}},y:{ticks:{color:'#64748b'},grid:{color:'#334155'}}}}});
      charts.push(ch);return;
    }
  }else if(type==='multi_chart'){
    const numArrays={};const labels=data.labels||[];
    for(const[k,v] of Object.entries(data)){if(Array.isArray(v)&&v.length&&typeof v[0]==='number')numArrays[k]=v}
    if(Object.keys(numArrays).length){
      const colors=['#3b82f6','#22c55e','#a855f7','#f59e0b'];
      panel.innerHTML=`<div class="viz-title">Multi-Series Chart</div><canvas id="mc_${Math.random().toString(36).slice(2)}"></canvas>`;
      area.appendChild(panel);
      const canvas=panel.querySelector('canvas');
      const ch=new Chart(canvas,{type:'line',data:{
        labels:labels.length?labels:numArrays[Object.keys(numArrays)[0]].map((_,i)=>i+1),
        datasets:Object.entries(numArrays).map(([k,v],i)=>({label:k,data:v,borderColor:colors[i%4],backgroundColor:colors[i%4]+'22',fill:true,tension:.3}))
      },options:{responsive:true,plugins:{legend:{labels:{color:'#94a3b8'}}},scales:{x:{ticks:{color:'#64748b'},grid:{color:'#1e293b'}},y:{ticks:{color:'#64748b'},grid:{color:'#334155'}}}}});
      charts.push(ch);return;
    }
  }else if(type==='stats'){
    let nums={};
    if(typeof data==='object'&&!Array.isArray(data)){
      for(const[k,v] of Object.entries(data)){
        if(typeof v==='number')nums[k]=v;
        else if(typeof v==='object'&&v!==null&&!Array.isArray(v)){
          for(const[kk,vv] of Object.entries(v)){if(typeof vv==='number')nums[kk]=vv}
        }
      }
    }
    if(Object.keys(nums).length){
      panel.innerHTML=`<div class="viz-title">Statistics</div><div class="stats-row">${Object.entries(nums).map(([k,v])=>`<div class="stat"><div class="stat-val">${typeof v==='number'&&v%1!==0?v.toFixed(2):v}</div><div class="stat-lbl">${k.replace(/_/g,' ')}</div></div>`).join('')}</div>`;
    }
  }else if(type==='tree'){
    panel.innerHTML=`<div class="viz-title">Tree View</div><div class="tree">${renderTree(data,0)}</div>`;
  }else{
    panel.innerHTML=`<div class="viz-title">Raw JSON</div><pre style="font-size:.75rem;color:#94a3b8;white-space:pre-wrap">${JSON.stringify(data,null,2)}</pre>`;
  }
  area.appendChild(panel);
}

function renderTree(obj,depth){
  if(obj===null)return '<span class="tree-null">null</span>';
  if(typeof obj==='boolean')return `<span class="tree-bool">${obj}</span>`;
  if(typeof obj==='number')return `<span class="tree-num">${obj}</span>`;
  if(typeof obj==='string')return `<span class="tree-str">"${obj}"</span>`;
  if(Array.isArray(obj))return `[${obj.map(v=>renderTree(v,depth+1)).join(', ')}]`;
  const pad='  '.repeat(depth+1);
  return `{<br>${Object.entries(obj).map(([k,v])=>`${pad}<span class="tree-key">"${k}"</span>: ${renderTree(v,depth+1)}`).join(',<br>')}<br>${'  '.repeat(depth)}}`;
}

document.getElementById('jsonInput').addEventListener('keydown',e=>{if(e.key==='Enter'&&e.ctrlKey)render()});
loadSamples();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9006)
