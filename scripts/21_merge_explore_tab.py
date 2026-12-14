"""PROTOTYPE: merge the Richmond and county tabs into one zoomable "Explore the Map" tab.
Start view between the old two; +/- buttons, scroll-wheel zoom toward the pointer, drag to move, pinch on touch;
ZIP labels are size- and collision-checked and avoid refinery and county-name labels.
Reads index_refineries_v14.html, writes index_refineries_v15.html."""
import pathlib, re
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v14.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

# tabs
s, n = re.subn(r'    <button type="button" role="tab" id="tab-rich".*?</button>\n    <button type="button" role="tab" id="tab-county".*?</button>\n',
  '    <button type="button" role="tab" id="tab-explore" data-tab="explore" aria-selected="false" aria-controls="mapwrap" tabindex="-1"><span class="num" aria-hidden="true">2</span><span class="tl">Explore the Map</span></button>\n', s, flags=re.S)
assert n == 1
rep('aria-labelledby="tab-rich"', 'aria-labelledby="tab-ring"')
s, n = re.subn(r'  rich:\{kick[^\n]*\n  county:\{kick[^\n]*\n',
  '  explore:{kick:"Map 2 of 2",title:"Explore the Map",color:"#cf112c",view:"mid",layers:null,note:"Zoom with the + and − buttons, the scroll wheel or a pinch. Drag to move the map. Double-click empty map to reset the view. Click a ZIP area for its full profile."}\n', s)
assert n == 1
rep('rich:{layer:"asthma",period:"2013-2015",sel:null},county:{layer:"asthma",period:"2013-2015",sel:null}', 'explore:{layer:"asthma",period:"2013-2015",sel:null}')
rep('ring:{kick:"Map 1 of 3"', 'ring:{kick:"Map 1 of 2"')
rep('setTab(TABS[h0]?h0:"ring");', 'setTab(TABS[h0]?h0:((h0==="rich"||h0==="county")?"explore":"ring"));')

# views
rep('const VIEWS={\n  rich:', 'const VIEWS={\n  mid:{lon:[-122.47,-122.05],lat:[37.84,38.09]},\n  rich:')

# zoom state, label sizes
rep('let pan=[0,0],panLim=null,panFree=[0,0],panLbl=0;',
 '''let pan=[0,0],panLim=null,panFree=[0,0],panLbl=0;
let zm=1, zc=null, curBase=1, curFC=[0,0];
const fsPx=()=>S.tab==="explore"?9+Math.min(2,Math.max(0,zm-1)):(S.view==="rich"?11:9);
const zfsPx=()=>S.tab==="explore"?Math.max(10.5,Math.min(13,11+(zm-1)*1.2)):(S.view==="rich"?13:10.5);
function clampZc(){ const lim=[X(-122.62),X(-121.38),Y(38.2),Y(37.6)]; zc[0]=Math.min(Math.max(zc[0],lim[0]),lim[1]); zc[1]=Math.min(Math.max(zc[1],lim[2]),lim[3]); }
let lblRAF=0; function schedLabels(){ if(lblRAF) return; lblRAF=requestAnimationFrame(()=>{lblRAF=0;renderLabels();}); }
function syncZoomBtns(){ $("zIn").disabled=zm>=16-1e-6; $("zOut").disabled=zm<=0.7+1e-6; }
function zoomAt(f,px,py){
  if(S.tab!=="explore") return;
  const mx=curVB[0]+px/curScale, my=curVB[1]+py/curScale;
  zm=Math.min(16,Math.max(0.7,zm*f)); const s2=curBase*zm;
  zc=[mx-(px-curFC[0])/s2, my-(py-curFC[1])/s2]; clampZc(); fit(); hideTip(); hideHL(); schedLabels(); syncZoomBtns();
}''')

# fit(): free zoom on the explore tab
rep('  { const cb=vbOf("county"), canPan=!mob&&S.view!=="county";',
 '''  curBase=s; curFC=[(padL+W-padR)/2,(padT+H-padB)/2];
  if(S.tab==="explore"){
    const bcx=x0+bw/2, bcy=y0+bh/2; if(!zc) zc=[bcx,bcy];
    const s2=s*zm, vx2=zc[0]-curFC[0]/s2, vy2=zc[1]-curFC[1]/s2;
    pan=[0,0]; panLim=null; panFree=[padL,W-padR];
    curVB=[vx2,vy2,W/s2,H/s2]; curScale=s2; curFree=[vx2+padL/s2,vy2+padT/s2,vx2+(W-padR)/s2,vy2+(H-padB)/s2];
    svg.setAttribute("viewBox",curVB.join(" "));
    if(mob) $("zoomCtl").style.top=($("legend").getBoundingClientRect().bottom+8)+"px"; else $("zoomCtl").style.top="";
    return;
  }
  { const cb=vbOf("county"), canPan=!mob&&S.view!=="county";''')

# wheel, double-click, drag, pinch
rep('svg.addEventListener("wheel",e=>{\n  if(!panLim||e.ctrlKey) return;',
 'svg.addEventListener("wheel",e=>{\n  if(S.tab==="explore"){ e.preventDefault(); const dy=e.deltaMode===1?e.deltaY*32:e.deltaY; zoomAt(Math.exp(-dy*(e.ctrlKey?0.01:0.0016)),e.clientX,e.clientY); return; }\n  if(!panLim||e.ctrlKey) return;')
rep('if(e.target.closest&&e.target.closest(".zip")) return; pan=[0,0]; fit(); renderLabels(); });',
 '''if(e.target.closest&&e.target.closest(".zip")) return; pan=[0,0]; zm=1; zc=null; fit(); renderLabels(); if(S.tab==="explore") syncZoomBtns(); });
const ptrs=new Map(); let dragged=false, dragStart=null;
svg.addEventListener("pointerdown",e=>{ if(S.tab!=="explore"||(e.pointerType==="mouse"&&e.button!==0)) return; ptrs.set(e.pointerId,[e.clientX,e.clientY]); dragged=false; dragStart=[e.clientX,e.clientY]; });
window.addEventListener("pointermove",e=>{
  if(!ptrs.has(e.pointerId)||S.tab!=="explore") return;
  const prev=ptrs.get(e.pointerId), cur=[e.clientX,e.clientY];
  if(ptrs.size===1){
    if(!dragged&&Math.hypot(cur[0]-dragStart[0],cur[1]-dragStart[1])<5) return;
    dragged=true; zc[0]-=(cur[0]-prev[0])/curScale; zc[1]-=(cur[1]-prev[1])/curScale; ptrs.set(e.pointerId,cur);
    clampZc(); fit(); hideTip(); hideHL(); schedLabels(); svg.classList.add("grabbing");
  } else if(ptrs.size===2){
    const other=[...ptrs.entries()].find(([id])=>id!==e.pointerId)[1];
    const d0=Math.hypot(prev[0]-other[0],prev[1]-other[1]), d1=Math.hypot(cur[0]-other[0],cur[1]-other[1]);
    const m0=[(prev[0]+other[0])/2,(prev[1]+other[1])/2], m1=[(cur[0]+other[0])/2,(cur[1]+other[1])/2];
    dragged=true; ptrs.set(e.pointerId,cur);
    zc[0]-=(m1[0]-m0[0])/curScale; zc[1]-=(m1[1]-m0[1])/curScale;
    if(d0>0) zoomAt(d1/d0,m1[0],m1[1]); else { clampZc(); fit(); schedLabels(); }
  }
});
const endP=e=>{ ptrs.delete(e.pointerId); if(!ptrs.size) svg.classList.remove("grabbing"); };
window.addEventListener("pointerup",endP); window.addEventListener("pointercancel",endP);
svg.addEventListener("click",e=>{ if(dragged){ e.stopPropagation(); e.preventDefault(); dragged=false; } },true);''')

# zoom buttons
rep('<section id="legend" class="card float legend" aria-label="Legend"></section>',
 '<section id="legend" class="card float legend" aria-label="Legend"></section>\n\n<div id="zoomCtl" class="card float zoomctl" role="group" aria-label="Zoom the map" hidden><button type="button" id="zIn" aria-label="Zoom in">+</button><button type="button" id="zOut" aria-label="Zoom out">−</button></div>')
rep('.bbar[hidden]{display:none}',
 '''.bbar[hidden]{display:none}
.zoomctl{right:14px;top:calc(var(--bar,62px) + 14px);display:flex;flex-direction:column;padding:0;overflow:hidden}
.zoomctl[hidden]{display:none}
.zoomctl button{width:40px;height:40px;border:0;background:var(--card);color:var(--ink);font:600 22px/1 var(--sans);cursor:pointer}
.zoomctl button+button{border-top:1px solid var(--rule)}
.zoomctl button:hover:not(:disabled){background:#e8eef2}
.zoomctl button:disabled{opacity:.35;cursor:default}
.zoomctl button:focus-visible{outline:3px solid var(--focus);outline-offset:-3px}
svg#map.explore{touch-action:none;cursor:grab}
svg#map.explore.grabbing,svg#map.explore.grabbing .zip{cursor:grabbing}
@media (max-width:820px){.zoomctl{right:8px}}''')
rep('  svg.classList.toggle("ringtab",t==="ring");',
    '  svg.classList.toggle("ringtab",t==="ring"); svg.classList.toggle("explore",t==="explore"); $("zoomCtl").hidden=(t!=="explore"); if(t==="explore") syncZoomBtns();')
rep('$("closeP").addEventListener("click",()=>select(null));',
    '$("closeP").addEventListener("click",()=>select(null));\n$("zIn").addEventListener("click",()=>zoomAt(1.5,curFC[0],curFC[1]));\n$("zOut").addEventListener("click",()=>zoomAt(1/1.5,curFC[0],curFC[1]));')

# selecting a ZIP outside the view (data table) brings it into view
rep('  S.sel=z||null; S.cmp=(S.tab==="ring"&&!S.sel);',
    '  S.sel=z||null; S.cmp=(S.tab==="ring"&&!S.sel);\n  if(S.tab==="explore"&&z&&cent[z]){ const c=cent[z], fr=curFree; if(c[0]<fr[0]||c[0]>fr[2]||c[1]<fr[1]||c[1]>fr[3]){ zc=[c[0],c[1]]; clampZc(); } }')

# label sizes and collision-checked ZIP labels
rep('const fs=(S.view==="rich"?11:9)/curScale, zfs=(S.view==="rich"?13:10.5)/curScale;', 'const fs=fsPx()/curScale, zfs=zfsPx()/curScale;')
rep('const vb=curVB, fs=(S.view==="rich"?11:9)/curScale;', 'const vb=curVB, fs=fsPx()/curScale;')
old = '''  ZIPS.forEach(z=>{
    const c=cent[z]; if(!c) return;
    if(c[0]<vb[0]||c[0]>vb[0]+vb[2]||c[1]<vb[1]||c[1]>vb[1]+vb[3]) return;
    if(!S.labels&&z!==S.sel) return;
    const t=document.createElementNS(NS,"text");
    t.setAttribute("x",c[0].toFixed(1));t.setAttribute("y",c[1].toFixed(1));t.setAttribute("class","lbl");
    t.setAttribute("style",`font-size:${zfs}px`);t.textContent=z;gL.appendChild(t);
  });'''
rep(old, '  if(S.tab==="explore") exploreZipLabels(vb); else '+old.lstrip())
rep('  if(typeof renderRefs==="function") renderRefs();\n}', '  if(S.tab!=="explore"&&typeof renderRefs==="function") renderRefs();\n}')
rep('function renderLabels(){', '''function exploreZipLabels(vb){
  const px=zfsPx(), placed=[], cand=[];
  renderRefs();
  [...gF.querySelectorAll(".reflbl"),...gL.querySelectorAll(".ctylbl")].forEach(el=>{ const r=el.getBoundingClientRect(); if(r.width) placed.push([r.left-3,r.top-3,r.right+3,r.bottom+3]); });
  window.__zb=window.__zb||{};
  D.geo_zcta.features.forEach(f=>{ if(window.__zb[f.properties.GEOID]) return; let x0=1e18,x1=-1e18,y0=1e18,y1=-1e18;
    const polys=f.geometry.type==="Polygon"?[f.geometry.coordinates]:f.geometry.coordinates;
    polys.forEach(p=>p[0].forEach(q=>{const x=X(q[0]),y=Y(q[1]);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}));
    window.__zb[f.properties.GEOID]=[x0,y0,x1,y1]; });
  ZIPS.forEach(z=>{ const c=cent[z]; if(!c) return;
    if(c[0]<curFree[0]||c[0]>curFree[2]||c[1]<curFree[1]||c[1]>curFree[3]) return;
    if(!S.labels&&z!==S.sel) return;
    const b=window.__zb[z], w=(b[2]-b[0])*curScale, h=(b[3]-b[1])*curScale;
    cand.push({z,c,w,h,area:w*h,sel:z===S.sel}); });
  cand.sort((p,q)=>(q.sel-p.sel)||(q.area-p.area));
  cand.forEach(k=>{
    const tw=k.z.length*px*0.62+8, th=px+5, sx=(k.c[0]-vb[0])*curScale, sy=(k.c[1]-vb[1])*curScale;
    if(!k.sel&&(k.w<tw*0.85||k.h<th*1.1)) return;
    const r=[sx-tw/2,sy-th/2,sx+tw/2,sy+th/2];
    if(!k.sel&&placed.some(o=>r[0]<o[2]&&r[2]>o[0]&&r[1]<o[3]&&r[3]>o[1])) return;
    placed.push(r);
    const t=document.createElementNS(NS,"text");
    t.setAttribute("x",k.c[0].toFixed(1));t.setAttribute("y",k.c[1].toFixed(1));t.setAttribute("class","lbl");
    t.setAttribute("style",`font-size:${px/curScale}px`);t.textContent=k.z;gL.appendChild(t);
  });
}
function renderLabels(){''')
rep('window.__app={', 'window.__app={VIEWS,zoomAt,')
(d/"index_refineries_v15.html").write_text(s, encoding="utf8")
print("ok", len(s))
