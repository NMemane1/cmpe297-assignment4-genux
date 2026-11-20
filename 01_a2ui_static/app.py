"""A2UI Static Mode: AI returns structured JSON, frontend renders predefined components."""
import json
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="A2UI Static Mode")

COMPONENTS_DB = {
    "sales_dashboard": {
        "type": "dashboard",
        "title": "Q4 Sales Dashboard",
        "components": [
            {"type": "stat_card", "label": "Total Revenue", "value": "$2.4M", "change": "+12.5%", "color": "#22c55e"},
            {"type": "stat_card", "label": "Active Customers", "value": "1,847", "change": "+8.3%", "color": "#3b82f6"},
            {"type": "stat_card", "label": "Avg Order Value", "value": "$342", "change": "-2.1%", "color": "#ef4444"},
            {"type": "stat_card", "label": "Conversion Rate", "value": "3.8%", "change": "+0.5%", "color": "#a855f7"},
            {"type": "chart", "chartType": "bar", "title": "Monthly Revenue",
             "labels": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
             "datasets": [{"label": "Revenue ($K)", "data": [320, 380, 410, 390, 450, 480], "color": "#3b82f6"}]},
            {"type": "table", "title": "Top Products",
             "headers": ["Product", "Units Sold", "Revenue", "Growth"],
             "rows": [
                 ["Widget Pro", "1,234", "$423K", "+15%"],
                 ["DataSync", "987", "$356K", "+22%"],
                 ["CloudBase", "756", "$289K", "+8%"],
                 ["AI Toolkit", "543", "$198K", "+45%"],
             ]},
        ],
    },
    "user_profile": {
        "type": "profile",
        "title": "User Profile",
        "components": [
            {"type": "stat_card", "label": "Projects", "value": "23", "change": "+3", "color": "#3b82f6"},
            {"type": "stat_card", "label": "Commits", "value": "1,456", "change": "+127", "color": "#22c55e"},
            {"type": "stat_card", "label": "Reviews", "value": "89", "change": "+12", "color": "#a855f7"},
            {"type": "chart", "chartType": "line", "title": "Activity Over Time",
             "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
             "datasets": [{"label": "Commits", "data": [5, 12, 8, 15, 10, 3, 1], "color": "#22c55e"}]},
            {"type": "table", "title": "Recent Projects",
             "headers": ["Name", "Language", "Stars", "Status"],
             "rows": [
                 ["ml-pipeline", "Python", "234", "Active"],
                 ["web-dashboard", "TypeScript", "189", "Active"],
                 ["data-etl", "Python", "145", "Archived"],
             ]},
        ],
    },
    "system_metrics": {
        "type": "dashboard",
        "title": "System Health Metrics",
        "components": [
            {"type": "stat_card", "label": "CPU Usage", "value": "67%", "change": "+5%", "color": "#f59e0b"},
            {"type": "stat_card", "label": "Memory", "value": "4.2 GB", "change": "+0.3", "color": "#3b82f6"},
            {"type": "stat_card", "label": "Uptime", "value": "99.97%", "change": "+0.02%", "color": "#22c55e"},
            {"type": "stat_card", "label": "Requests/s", "value": "2,340", "change": "+180", "color": "#a855f7"},
            {"type": "chart", "chartType": "line", "title": "Response Time (ms)",
             "labels": ["12:00", "12:15", "12:30", "12:45", "13:00", "13:15"],
             "datasets": [
                 {"label": "P50", "data": [45, 48, 52, 47, 44, 46], "color": "#22c55e"},
                 {"label": "P99", "data": [120, 135, 180, 125, 110, 115], "color": "#ef4444"},
             ]},
            {"type": "table", "title": "Service Status",
             "headers": ["Service", "Status", "Latency", "Error Rate"],
             "rows": [
                 ["API Gateway", "Healthy", "23ms", "0.01%"],
                 ["Auth Service", "Healthy", "15ms", "0.00%"],
                 ["DB Primary", "Warning", "89ms", "0.05%"],
                 ["Cache Layer", "Healthy", "2ms", "0.00%"],
             ]},
        ],
    },
}


@app.get("/api/views")
async def list_views():
    return [{"id": k, "title": v["title"]} for k, v in COMPONENTS_DB.items()]


@app.get("/api/render/{view_id}")
async def render_view(view_id: str):
    if view_id not in COMPONENTS_DB:
        return {"error": "View not found"}
    return COMPONENTS_DB[view_id]


@app.get("/", response_class=HTMLResponse)
async def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A2UI Static Mode</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.container{max-width:1100px;margin:0 auto;padding:2rem}
h1{font-size:1.8rem;margin-bottom:.5rem;color:#60a5fa}
.subtitle{color:#94a3b8;margin-bottom:1.5rem;font-size:.9rem}
.mode-badge{display:inline-block;padding:.25rem .75rem;background:#1e3a5f;color:#60a5fa;border-radius:1rem;font-size:.75rem;font-weight:600;margin-bottom:1rem}
.view-buttons{display:flex;gap:.5rem;margin-bottom:1.5rem;flex-wrap:wrap}
.view-btn{padding:.6rem 1.2rem;border:1px solid #334155;border-radius:.5rem;background:#1e293b;color:#e2e8f0;cursor:pointer;font-size:.9rem;transition:all .2s}
.view-btn:hover,.view-btn.active{background:#3b82f6;border-color:#3b82f6;color:white}
.render-area{min-height:200px}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin-bottom:1.5rem}
.stat-card{background:#1e293b;border-radius:.75rem;padding:1.25rem;border-left:4px solid}
.stat-value{font-size:1.8rem;font-weight:700}
.stat-label{font-size:.85rem;color:#94a3b8;margin-top:.25rem}
.stat-change{font-size:.8rem;margin-top:.25rem}
.chart-container{background:#1e293b;border-radius:.75rem;padding:1.25rem;margin-bottom:1.5rem}
.chart-title{font-size:1rem;font-weight:600;margin-bottom:1rem}
.table-container{background:#1e293b;border-radius:.75rem;padding:1.25rem;margin-bottom:1.5rem;overflow-x:auto}
.table-title{font-size:1rem;font-weight:600;margin-bottom:1rem}
table{width:100%;border-collapse:collapse}
th{text-align:left;padding:.6rem 1rem;border-bottom:1px solid #334155;color:#94a3b8;font-size:.8rem;text-transform:uppercase}
td{padding:.6rem 1rem;border-bottom:1px solid #1e293b;font-size:.9rem}
.json-preview{background:#1e293b;border-radius:.5rem;padding:1rem;margin-top:1.5rem;font-family:monospace;font-size:.75rem;color:#94a3b8;max-height:200px;overflow:auto;white-space:pre-wrap}
.flow{display:flex;align-items:center;gap:.5rem;margin-bottom:1.5rem;font-size:.85rem;color:#94a3b8}
.flow-step{padding:.4rem .8rem;background:#1e293b;border-radius:.25rem;color:#e2e8f0}
.flow-arrow{color:#3b82f6}
</style>
</head>
<body>
<div class="container">
<span class="mode-badge">STATIC MODE</span>
<h1>A2UI Static Mode Demo</h1>
<p class="subtitle">AI returns structured JSON schemas that map to predefined UI components</p>
<div class="flow">
<span class="flow-step">AI Output</span>
<span class="flow-arrow">→</span>
<span class="flow-step">Structured JSON</span>
<span class="flow-arrow">→</span>
<span class="flow-step">Static UI Rendering</span>
</div>
<div class="view-buttons" id="viewBtns"></div>
<div class="render-area" id="renderArea"><p style="color:#64748b;text-align:center;padding:3rem">Select a view above to render</p></div>
<div class="json-preview" id="jsonPreview">// JSON schema will appear here</div>
</div>
<script>
let chartInstances=[];
async function loadViews(){
  const views=await(await fetch('/api/views')).json();
  document.getElementById('viewBtns').innerHTML=views.map(v=>
    `<button class="view-btn" onclick="loadView('${v.id}')">${v.title}</button>`
  ).join('');
}
async function loadView(id){
  document.querySelectorAll('.view-btn').forEach(b=>b.classList.remove('active'));
  event.target.classList.add('active');
  const data=await(await fetch('/api/render/'+id)).json();
  document.getElementById('jsonPreview').textContent=JSON.stringify(data,null,2);
  renderComponents(data.components);
}
function renderComponents(components){
  chartInstances.forEach(c=>c.destroy());
  chartInstances=[];
  const area=document.getElementById('renderArea');
  area.innerHTML='';
  const stats=components.filter(c=>c.type==='stat_card');
  if(stats.length){
    const grid=document.createElement('div');
    grid.className='stats-grid';
    grid.innerHTML=stats.map(s=>{
      const isPos=s.change.startsWith('+');
      return `<div class="stat-card" style="border-color:${s.color}">
        <div class="stat-value" style="color:${s.color}">${s.value}</div>
        <div class="stat-label">${s.label}</div>
        <div class="stat-change" style="color:${isPos?'#22c55e':'#ef4444'}">${s.change}</div>
      </div>`;
    }).join('');
    area.appendChild(grid);
  }
  components.filter(c=>c.type==='chart').forEach(c=>{
    const wrap=document.createElement('div');
    wrap.className='chart-container';
    wrap.innerHTML=`<div class="chart-title">${c.title}</div><canvas id="chart_${Math.random().toString(36).slice(2)}"></canvas>`;
    area.appendChild(wrap);
    const canvas=wrap.querySelector('canvas');
    const chart=new Chart(canvas,{
      type:c.chartType,
      data:{labels:c.labels,datasets:c.datasets.map(d=>({
        label:d.label,data:d.data,
        backgroundColor:d.color+'33',borderColor:d.color,borderWidth:2,
        fill:c.chartType==='line',tension:0.3,pointRadius:3
      }))},
      options:{responsive:true,plugins:{legend:{labels:{color:'#94a3b8'}}},
        scales:{x:{ticks:{color:'#64748b'},grid:{color:'#1e293b'}},
                y:{ticks:{color:'#64748b'},grid:{color:'#334155'}}}}
    });
    chartInstances.push(chart);
  });
  components.filter(c=>c.type==='table').forEach(c=>{
    const wrap=document.createElement('div');
    wrap.className='table-container';
    wrap.innerHTML=`<div class="table-title">${c.title}</div>
    <table><thead><tr>${c.headers.map(h=>`<th>${h}</th>`).join('')}</tr></thead>
    <tbody>${c.rows.map(r=>`<tr>${r.map(cell=>`<td>${cell}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
    area.appendChild(wrap);
  });
}
loadViews();
</script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9001)
