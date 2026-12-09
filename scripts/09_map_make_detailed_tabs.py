import re
src=open('page_template_v3_detailed.html',encoding='utf-8').read()
cur=open('page_template.html',encoding='utf-8').read()   # simple template, source of the county-label code
t=src
def rep(t,old,new):
    assert t.count(old)==1,(t.count(old),old[:80]); return t.replace(old,new)
def swap(t,start,end,new):
    i=t.index(start); j=t.index(end,i); return t[:i]+new+t[j:]

# ---------- 1. county borders + labels (same code as the simple page) ----------
t=rep(t,'<g id="gLand"></g><g id="gZips"></g><g id="gRing"></g>','<g id="gLand"></g><g id="gZips"></g><g id="gCty"></g><g id="gRing"></g>')
old='path.land{fill:var(--land);stroke:#fff;stroke-width:.5px;vector-effect:non-scaling-stroke;pointer-events:none}'
assert t.count(old)==2
t=t.replace(old,'path.land{fill:var(--land);stroke:var(--land);stroke-width:.6px;vector-effect:non-scaling-stroke;pointer-events:none}')
t=rep(t,'const svg=$("map"), gZ=$("gZips"), gR=$("gRing"), gL=$("gLabels");','const svg=$("map"), gZ=$("gZips"), gR=$("gRing"), gL=$("gLabels");\nconst gC=$("gCty");')
t=rep(t,'const cent={};','''D.geo_land.features.forEach(f=>{const p=document.createElementNS("http://www.w3.org/2000/svg","path");p.setAttribute("d",geomD(f.geometry));p.setAttribute("fill-rule","evenodd");p.setAttribute("class","cty"+(f.properties.name==="Contra Costa"?" cc":""));p.setAttribute("aria-hidden","true");gC.appendChild(p);});
const cent={};''')
t=rep(t,'  curVB=[vx,vy,vw,vh]; curScale=s;','  curVB=[vx,vy,vw,vh]; curScale=s; curFree=[vx+padL/s,vy+padT/s,vx+(W-padR)/s,vy+(H-padB)/s];')
t=rep(t,'let curVB=[0,0,1,1], curScale=1;','let curVB=[0,0,1,1], curScale=1, curFree=[0,0,1,1];')
blk=cur[cur.index('function clipRect(poly,r){'):cur.index('function renderLabels(){')]
assert 'function countyLabels' in blk and 'function labelPoint' in blk
t=rep(t,'function renderLabels(){\n  gL.innerHTML="";',blk+'function renderLabels(){\n  gL.innerHTML="";')
t=rep(t,'  if(!S.labels&&!S.sel){}\n  const vb=curVB;\n  const fs=(S.view==="rich"?11:9)/curScale;','  const vb=curVB;\n  const fs=(S.view==="rich"?11:9)/curScale;\n  if(S.labels) countyLabels(fs);')
t=rep(t,'<li>Land and water context: simplified California county outlines (a copy of the Census Bureau 2020 cartographic boundary county file at 1:500,000, not yet compared with the original). Land and water are drawn from these outlines, so the shoreline is approximate. No roads are drawn.</li>','<li>Land and county lines: U.S. Census Bureau, 2020 cartographic boundary file for counties at 1:500,000 (cb_2020_us_county_500k), downloaded Dec. 9, 2026. Counties near the study area are drawn from it, with coordinates rounded to four decimals (about 10 meters). The file is generalized, so the shoreline is approximate. Water is the area outside the county outlines. No roads are drawn.</li>')

# ---------- 2. tabs: HTML ----------
t=swap(t,'<nav class="toolbar float"','<section id="legend"','''<div class="topbar float" id="topbar">
  <div class="tabs" role="tablist" aria-label="Choose a map">
    <button type="button" role="tab" id="tab-rich" data-tab="rich" aria-selected="true" aria-controls="mapwrap" tabindex="0">Richmond area</button>
    <button type="button" role="tab" id="tab-county" data-tab="county" aria-selected="false" aria-controls="mapwrap" tabindex="-1">Whole county</button>
    <button type="button" role="tab" id="tab-ring" data-tab="ring" aria-selected="false" aria-controls="mapwrap" tabindex="-1">Inside vs. outside the ring</button>
  </div>
  <div class="tools">
    <button type="button" class="solo" id="cmpToggle" hidden>Show comparison</button>
    <button type="button" class="solo" id="tblBtn">Data table</button>
    <button type="button" class="solo" id="noteBtn">Notes and sources</button>
  </div>
</div>

''')
t=rep(t,'<div id="mapwrap" class="stage">','<div id="mapwrap" class="stage" role="tabpanel" aria-labelledby="tab-rich">')
t=rep(t,'<section class="card controls" aria-label="Choose what the map shows">','<section class="card controls" aria-label="Choose what the map shows">\n    <p class="tabnote" id="tabNote"></p>')

# ---------- 3. tabs: CSS ----------
css='''path.cty{fill:none;stroke:#8396a4;stroke-width:.9px;stroke-linejoin:round;vector-effect:non-scaling-stroke;pointer-events:none}
path.cty.cc{stroke:#243746;stroke-width:1.4px}
.ctylbl{font-style:italic;font-weight:600;letter-spacing:.05em;fill:#5f7484;text-anchor:middle;dominant-baseline:central;paint-order:stroke;stroke:#f2f2f2;stroke-width:3px;stroke-opacity:.9;stroke-linejoin:round;pointer-events:none}
.topbar{top:14px;left:388px;right:14px;display:flex;gap:8px 12px;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;pointer-events:none}
.topbar>*{pointer-events:auto}
.tabs{display:flex;box-shadow:0 2px 8px rgba(30,24,12,.15);border-radius:7px}
.tabs button{font:700 14px var(--sans);padding:9px 16px;border:1.5px solid var(--ink);background:var(--card);color:var(--ink);cursor:pointer}
.tabs button:first-child{border-radius:7px 0 0 7px}
.tabs button:last-child{border-radius:0 7px 7px 0}
.tabs button+button{border-left:0}
.tabs button[aria-selected=true]{background:var(--ink);color:var(--card)}
.tabs button:focus-visible,.tools button:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.tools{display:flex;gap:8px}
.tools button{font:600 13px var(--sans);padding:9px 13px;border:1.5px solid var(--ink);border-radius:6px;background:var(--card);color:var(--ink);cursor:pointer;box-shadow:0 2px 8px rgba(30,24,12,.15)}
.tabnote{font-size:12.5px;line-height:1.4;color:var(--ink2);margin:0;padding-bottom:8px;border-bottom:1px solid var(--rule)}
svg#map.ringtab path.ring{stroke-width:3.4px}
@media (max-width:1100px){.topbar{left:334px}}
@media (max-width:820px){
  .topbar{left:8px;right:8px;top:8px;flex-direction:column;gap:6px}
  .tabs{width:100%}
  .tabs button{flex:1;font-size:12px;padding:9px 4px}
  .tools button{font-size:12px;padding:6px 9px}
}
</style>'''
i=t.rindex('</style>'); t=t[:i]+css+t[i+len('</style>'):]

# ---------- 4. tabs: JS ----------
t=rep(t,'const S={layer:"asthma",period:"2013-2015",view:"rich",sel:null,labels:true,cmp:false};','''const S={layer:"asthma",period:"2013-2015",view:"rich",sel:null,labels:true,cmp:false,tab:"rich"};
const TABS={
  rich:{view:"rich",layers:null,note:"Zoomed in on the 3-mile ring around the refinery. Click a ZIP area for its full profile."},
  county:{view:"county",layers:null,note:"All of Contra Costa County. ZIP areas with no data for the chosen layer are hatched."},
  ring:{view:"rich",layers:["income","poverty","renter","pre1960","uninsured","nonocc","ho"],note:"Pick a measure to compare the area inside the 3-mile ring with the area outside it. The comparison table shows both groups. Click a ZIP area to see its own numbers; Close returns to the comparison."}
};
const TS={rich:{layer:"asthma",period:"2013-2015",sel:null},county:{layer:"asthma",period:"2013-2015",sel:null},ring:{layer:"renter",period:"2013-2015",sel:null}};''')
t=swap(t,'(function buildControls(){','/* ---------- map geometry ---------- */','''function buildLayerPills(){
  const allowed=TABS[S.tab].layers, groups={};
  LAYERS.filter(l=>!allowed||allowed.includes(l.id)).forEach(l=>{(groups[l.grp]=groups[l.grp]||[]).push(l);});
  const host=$("layerGroups"); host.innerHTML="";
  Object.entries(groups).forEach(([g,ls])=>{
    const fs=document.createElement("fieldset");
    fs.innerHTML=`<legend>${g}</legend><div class="pills" role="radiogroup" aria-label="${g}"></div>`;
    const box=fs.querySelector(".pills");
    ls.forEach(l=>{
      const lab=document.createElement("label");lab.className="pill";
      lab.innerHTML=`<input type="radio" name="layer" value="${l.id}" ${l.id===S.layer?"checked":""}><span>${l.label}</span>`;
      box.appendChild(lab);
    });
    host.appendChild(fs);
  });
}
function syncPeriod(){ document.querySelectorAll('input[name=period]').forEach(r=>{r.checked=(r.value===S.period);}); }
(function buildControls(){
  buildLayerPills();
  $("layerGroups").addEventListener("change",e=>{ if(e.target.name==="layer"){S.layer=e.target.value;renderAll();} });
  const pb=$("periodPills");
  PERIODS.forEach(([p,lab])=>{
    const l=document.createElement("label");l.className="pill";
    l.innerHTML=`<input type="radio" name="period" value="${p}" ${p===S.period?"checked":""}><span>${lab}</span>`;
    pb.appendChild(l);
  });
  pb.addEventListener("change",e=>{ if(e.target.name==="period"){S.period=e.target.value;renderAll();} });
  $("lblChk").addEventListener("change",e=>{S.labels=e.target.checked;renderLabels();});
  const sel=$("zipSel");
  sel.innerHTML='<option value="">Choose a ZIP area</option>'+ZIPS.map(z=>`<option value="${z}">${z}</option>`).join("");
  sel.addEventListener("change",e=>select(e.target.value||null));
  $("clearBtn").addEventListener("click",()=>select(null));
  document.addEventListener("keydown",e=>{ if(e.key==="Escape"&&!document.querySelector("dialog[open]")){ select(null);} });
})();

''')
t=swap(t,'function setView(v){','function clipRect(','''function setView(v){ S.view=v; fit(); renderLabels(); }

''')
t=rep(t,'  const padT=mob?($("legend").offsetHeight+16):64;\n  const padB=mob?Math.round(H*0.40)+88:($("legend").offsetHeight+30);','''  const tb=$("topbar").getBoundingClientRect();
  if(mob) $("legend").style.top=(tb.bottom+8)+"px"; else $("legend").style.top="";
  pc.style.top=(tb.bottom+(mob?8:10))+"px"; pc.style.maxHeight=mob?"":("calc(100vh - "+(tb.bottom+24)+"px)");
  const padT=mob?($("legend").getBoundingClientRect().bottom+10):(tb.bottom+20);
  const padB=mob?Math.round(H*0.40)+16:($("legend").offsetHeight+30);''')
t=swap(t,'function updatePanelVis(){','$("tblBtn").addEventListener','''function updatePanelVis(){
  const mob=innerWidth<=820;
  const show=!!S.sel||(S.cmp&&(!mob||S.cmpOpen));
  $("panelCard").hidden=!show;
  $("closeP").hidden=(S.tab==="ring"&&!S.sel);
  const tg=$("cmpToggle"); tg.hidden=!(mob&&S.tab==="ring"&&!S.sel);
  tg.textContent=S.cmpOpen?"Hide comparison":"Show comparison"; tg.setAttribute("aria-expanded",!!S.cmpOpen);
}
$("cmpToggle").addEventListener("click",()=>{S.cmpOpen=!S.cmpOpen;updatePanelVis();fit();renderLabels();});
function select(z){
  S.sel=z||null; S.cmp=(S.tab==="ring"&&!S.sel);
  $("zipSel").value=S.sel||"";
  updatePanelVis();renderMap();renderPanel();fit();renderLabels();
  document.querySelectorAll("#tbl tbody tr").forEach(tr=>tr.classList.toggle("sel",tr.dataset.z===S.sel));
}
$("closeP").addEventListener("click",()=>select(null));
/* ---------- tabs: each tab is its own map with its own layer, period and selection ---------- */
function setTab(t){
  if(!TABS[t]) return;
  TS[S.tab]={layer:S.layer,period:S.period,sel:S.sel};
  S.tab=t; S.cmpOpen=false; Object.assign(S,TS[t]); S.view=TABS[t].view; S.cmp=(t==="ring"&&!S.sel);
  document.querySelectorAll(".tabs [role=tab]").forEach(b=>{const on=b.dataset.tab===t;b.setAttribute("aria-selected",on);b.tabIndex=on?0:-1;});
  $("mapwrap").setAttribute("aria-labelledby","tab-"+t);
  $("tabNote").textContent=TABS[t].note;
  svg.classList.toggle("ringtab",t==="ring");
  buildLayerPills(); syncPeriod(); $("zipSel").value=S.sel||""; hideTip();
  try{ history.replaceState(null,"","#"+t); }catch(e){}
  updatePanelVis(); renderAll();
  document.querySelectorAll("#tbl tbody tr").forEach(tr=>tr.classList.toggle("sel",tr.dataset.z===S.sel));
}
document.querySelectorAll(".tabs [role=tab]").forEach(b=>{
  b.addEventListener("click",()=>setTab(b.dataset.tab));
  b.addEventListener("keydown",e=>{
    const ids=Object.keys(TABS), i=ids.indexOf(b.dataset.tab); let n=null;
    if(e.key==="ArrowRight") n=ids[(i+1)%ids.length]; else if(e.key==="ArrowLeft") n=ids[(i+ids.length-1)%ids.length];
    else if(e.key==="Home") n=ids[0]; else if(e.key==="End") n=ids[ids.length-1];
    if(n){e.preventDefault();setTab(n);$("tab-"+n).focus();}
  });
});
window.addEventListener("hashchange",()=>{const h=location.hash.replace("#","");if(TABS[h]&&h!==S.tab) setTab(h);});
''')
# ring-tab tags on the map
t=rep(t,'let curVB=[0,0,1,1]','''const RB=(()=>{const g=D.geo_ring.features[0].geometry,polys=g.type==="Polygon"?[g.coordinates]:g.coordinates;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;polys.forEach(p=>p[0].forEach(q=>{const x=X(q[0]),y=Y(q[1]);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}));return {x0,x1,y0,y1,cx:(x0+x1)/2};})();
let curVB=[0,0,1,1]''')
t=rep(t,'  if(S.labels) countyLabels(fs);','''  if(S.labels) countyLabels(fs);
  if(S.tab==="ring"){
    [["Outside the 3-mile ring",RB.y0-fs*1.6],["Inside the 3-mile ring",RB.y0+fs*3.4]].forEach(([txt,y])=>{
      const tg=document.createElementNS(NS,"text");tg.setAttribute("x",RB.cx.toFixed(1));tg.setAttribute("y",y.toFixed(1));
      tg.setAttribute("class","maptag");tg.setAttribute("style",`font-size:${fs*1.1}px;text-anchor:middle`);tg.textContent=txt;gL.appendChild(tg);
    });
  }''')
# init
t=rep(t,'setView("rich");\nrenderAll();renderTable();','''{ const h0=location.hash.replace("#",""); if(TABS[h0]&&h0!=="rich") setTab(h0); else { $("tabNote").textContent=TABS.rich.note; updatePanelVis(); renderAll(); } }
renderTable();''')
t=rep(t,'window.__app={S,select,setView,renderAll,L,D};','window.__app={S,select,setView,setTab,renderAll,L,D};')
t=rep(t,'window.addEventListener("resize",()=>{fit();renderLabels();});','window.addEventListener("resize",()=>{updatePanelVis();fit();renderLabels();});')
open('page_template_tabs.html','w',encoding='utf-8').write(t); print('ok',len(t))
