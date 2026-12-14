"""Phone layout (820 px wide and under): opening pop-up and Home button; ZIP Overview, Legend and Layers as tabs on the left;
ring centred on screen. Display only; no data or analysis changed. Run from the repository root."""
import pathlib

CSS = """
/* phone layout: home pop-up and left-edge tabs */
.homebtn,#dHome,.ptab,.legx{display:none}
@media (max-width:820px){
  #dHome[open]{display:block}
  #dHome{width:min(400px,92vw);overflow:auto;background:var(--card);border-radius:12px;padding:0;transform-origin:0 0}
  #dHome .hin{padding:20px 18px 18px}
  #dHome h2{font:700 24px/1.2 var(--serif);margin:0 0 8px}
  #dHome .deck{display:block;font-size:15px;margin:0 0 8px}
  #dHome button{display:block;width:100%;min-height:48px;border:1.5px solid var(--ink);border-radius:8px;background:var(--card);color:var(--ink);font:700 15px var(--sans);cursor:pointer;margin-top:10px}
  #dHome #goBtn{background:var(--ink);color:#fff;margin-top:16px}
  #dHome .more{font-size:12px;color:var(--ink3);text-align:center;margin:10px 0 20px}
  #dHome.shrink{animation:tohome .32s ease-in forwards}
  @keyframes tohome{to{transform:translate(var(--hx),var(--hy)) scale(.08);opacity:0}}

  #topbar.topbar{flex-direction:row;align-items:flex-end;gap:5px;padding:6px 8px 0}
  #topbar .tools,.titlecard{display:none}
  #topbar .tabs{flex:1;width:auto;min-width:0}
  .homebtn{display:grid;place-items:center;flex:none;width:44px;height:40px;margin-bottom:4px;border:1.5px solid rgba(255,255,255,.55);border-radius:8px;background:rgba(255,255,255,.1);color:#fff;cursor:pointer}

  .ptab{display:flex;align-items:center;gap:6px;position:fixed;left:0;z-index:35;min-height:44px;padding:0 14px;border:1.5px solid var(--ink);border-left:0;border-radius:0 8px 8px 0;background:var(--card);color:var(--ink);font:700 13px var(--sans);box-shadow:0 2px 8px rgba(30,24,12,.25);cursor:pointer;transition:top .22s ease-out}
  .ptab[hidden]{display:none}
  .ptab[aria-expanded=true]{background:var(--ink);color:#fff}
  .laytab svg{transition:transform .2s}
  .laytab[aria-expanded=true] svg{transform:rotate(180deg)}
  .legtab{display:none}
  .legtab.on{display:flex}

  .legend{left:8px;right:8px;width:auto;touch-action:pan-y;transition:transform .25s ease-out,visibility .25s}
  .legend.away{transform:translateX(calc(-100% - 16px));visibility:hidden}
  .legend .legtitle{padding-right:36px}
  .legx{display:block;position:absolute;top:0;right:0;width:44px;height:44px;border:0;background:transparent;color:var(--ink);font:400 22px/1 var(--sans);cursor:pointer}

  .bbar{left:8px;right:8px;bottom:auto;width:auto;border-radius:12px;overflow:auto;z-index:31;transform:translateX(calc(-100% - 16px));visibility:hidden;transition:transform .25s ease-out,visibility .25s}
  .bbar.open{transform:none;visibility:visible}
  #left{left:0;bottom:8px;padding:0 8px;background:transparent;box-shadow:none;max-height:40vh}
}
@media (max-width:820px) and (max-height:500px){
  #left{left:150px;max-height:calc(100vh - var(--bar,56px) - 12px)}
  .bbar{left:158px}
}
"""

JS = """
/* ---------- phone: home pop-up and left-edge tabs (ZIP Overview, Legend, Layers) ---------- */
{ const mob=()=>innerWidth<=820, short=()=>innerHeight<=500;
  const tc=document.querySelector(".titlecard"), top=$("topbar"), lg=$("legend"), bar=$("bottombar"), cmp=$("cmpToggle"), pc=$("panelCard");
  let userHid=false, layers=false;

  const home=document.createElement("button"); home.type="button"; home.className="homebtn"; home.setAttribute("aria-label","Home: about this map, notes and data");
  home.innerHTML='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/></svg>';
  top.prepend(home);
  const d=document.createElement("dialog"); d.id="dHome"; d.setAttribute("aria-label","About this map");
  d.innerHTML='<div class="hin"><p class="kicker">'+tc.querySelector(".kicker").innerHTML+'</p><h2>'+tc.querySelector("h1").innerHTML+'</h2><p class="deck">'+tc.querySelector(".deck").innerHTML+'</p><p class="byline">'+tc.querySelector(".byline").innerHTML+'</p><button type="button" id="goBtn" autofocus>Explore</button><p class="more" aria-hidden="true">Scroll for notes and data \\u2304</p><button type="button" id="homeNotes">Notes and sources</button><button type="button" id="homeTbl">Data table</button></div>';
  document.body.appendChild(d);
  const openHome=()=>{ d.classList.remove("shrink"); d.showModal(); const m=d.querySelector(".more");
    d.style.maxHeight=Math.min(m.offsetTop+m.offsetHeight+10,innerHeight-24)+"px"; d.scrollTop=0; };
  const closeHome=()=>{ if(!d.open) return; if(matchMedia("(prefers-reduced-motion: reduce)").matches){ d.close(); return; }
    const a=d.getBoundingClientRect(), b=home.getBoundingClientRect();
    d.style.setProperty("--hx",(b.left-a.left)+"px"); d.style.setProperty("--hy",(b.top-a.top)+"px"); d.classList.add("shrink");
    setTimeout(()=>{ d.close(); d.classList.remove("shrink"); },330); };
  home.addEventListener("click",openHome);
  $("goBtn").addEventListener("click",closeHome);
  d.addEventListener("cancel",e=>{ e.preventDefault(); closeHome(); });
  $("homeNotes").addEventListener("click",()=>$("dNotes").showModal());
  $("homeTbl").addEventListener("click",()=>$("dTable").showModal());
  /* on a phone, a table row opens that ZIP area on map 2 (map 1 does not take ZIP selections) */
  $("tbl").addEventListener("click",e=>{ const tr=e.target.closest("tr[data-z]"); if(!tr||!mob()) return;
    if(d.open) d.close(); if(S.tab!=="explore") setTab("explore"); select(tr.dataset.z); });

  cmp.className="ptab"; document.body.appendChild(cmp);
  const legTab=document.createElement("button"); legTab.type="button"; legTab.className="ptab legtab"; legTab.textContent="Legend"; legTab.setAttribute("aria-expanded","false");
  const layTab=document.createElement("button"); layTab.type="button"; layTab.className="ptab laytab"; layTab.setAttribute("aria-expanded","false"); layTab.setAttribute("aria-controls","bottombar");
  layTab.innerHTML='Layers <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg>';
  document.body.append(legTab,layTab);

  const overview=()=>S.tab==="ring"&&S.cmpOpen&&!pc.hidden;
  const barBottom=()=>top.getBoundingClientRect().bottom;
  const legTop=()=>barBottom()+8+(S.tab==="ring"?52:0);
  /* the legend slides out to the left, where its tab is; it is also tucked while an open panel needs the room */
  const sync=()=>{ if(!mob()){ lg.classList.remove("away"); return; }
    if(overview()) layers=false;
    bar.classList.toggle("open",layers); layTab.setAttribute("aria-expanded",layers);
    const crowded=layers&&(short()||legTop()+lg.offsetHeight+60+bar.offsetHeight>innerHeight-8);
    const away=userHid||overview()||crowded||(short()&&!pc.hidden);
    lg.classList.toggle("away",away); legTab.classList.toggle("on",away); };
  const place=()=>{ if(!mob()) return; sync();
    let y=barBottom()+8;
    if(S.tab==="ring"){ cmp.style.top=y+"px"; y+=52; }
    lg.style.top=legTab.style.top=y+"px";
    const away=lg.classList.contains("away"); y+=away?52:lg.offsetHeight+8;
    layTab.style.top=y+"px";
    const by=short()?barBottom()+8:y+52;
    bar.style.top=by+"px"; bar.style.maxHeight=(innerHeight-by-8)+"px";
    $("zoomCtl").style.top=(away?barBottom()+8:legTop()+lg.offsetHeight+8)+"px";
    /* landscape: keep the zoom buttons from covering the open card */
    $("zoomCtl").style.visibility=(short()&&!pc.hidden)?"hidden":""; };

  /* centre the 3-mile ring in the clear part of the screen */
  window.__ringView=()=>{ const r=gR.querySelector("path.ring"); if(!r) return null; const b=r.getBBox();
    const t=(short()||overview())?barBottom():legTop()+lg.offsetHeight, bt=(overview()&&!short())?pc.getBoundingClientRect().top:innerHeight;
    return {x:b.x+b.width/2, y:b.y+b.height/2, size:b.width, ty:(t+bt)/2, px:Math.max(120,Math.min(innerWidth*0.78,bt-t-24))}; };

  layTab.addEventListener("click",()=>{ layers=!layers; if(layers){ if(S.tab==="ring"&&S.cmpOpen){ S.cmpOpen=false; updatePanelVis(); fit(); renderLabels(); } else if(S.sel){ select(null); layers=true; } } place(); });
  legTab.addEventListener("click",()=>{ userHid=false; layers=false; if(S.tab==="ring"&&S.cmpOpen){ S.cmpOpen=false; updatePanelVis(); fit(); renderLabels(); } else if(S.sel&&short()) select(null); place(); });
  const hideLegend=()=>{ userHid=true; place(); };
  lg.addEventListener("click",e=>{ if(e.target.closest(".legx")) hideLegend(); });
  let start=null;
  lg.addEventListener("pointerdown",e=>{ if(mob()&&!e.target.closest(".legx")){ start=[e.clientX,e.clientY]; lg.setPointerCapture(e.pointerId); } });
  lg.addEventListener("pointerup",e=>{ if(!start) return; const dx=e.clientX-start[0], dy=e.clientY-start[1]; start=null;
    if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.5) hideLegend(); });
  lg.addEventListener("pointercancel",()=>{ start=null; });

  /* map 2: no small ZIP pop-up on phones; the bottom card carries all of that ZIP area's figures */
  const _tip=tipAt; tipAt=function(x,y,z){ if(mob()&&S.tab==="explore"){ hideTip(); return; } _tip(x,y,z); };
  const _rl=renderLegend;
  renderLegend=function(){ _rl(); lg.insertAdjacentHTML("beforeend",'<button type="button" class="legx" aria-label="Hide legend">\\u00d7</button>'); };
  const _upv=updatePanelVis;
  updatePanelVis=function(){ _upv(); cmp.textContent="ZIP Overview"; sync(); };
  const _f=fit; fit=function(){ sync(); _f(); place(); };
  const _sel=select; select=function(z){ if(z) layers=false; _sel(z);
    if(!mob()||!z||S.tab!=="explore"||!cent[z]||pc.hidden||short()) return;
    const y=(cent[z][1]-curVB[1])*curScale, pt=pc.getBoundingClientRect().top;
    if(y>pt-30){ zc[1]+=(y-(barBottom()+pt)/2)/curScale; clampZc(); fit(); renderLabels(); } };
  const _st=setTab; setTab=function(t){ layers=false; _st(t); place(); };
  addEventListener("resize",()=>{ if(!mob()){ if(d.open) d.close(); layers=false; bar.classList.remove("open"); lg.classList.remove("away"); bar.style.top=bar.style.maxHeight=""; $("zoomCtl").style.visibility=""; } });
  setTimeout(()=>{ if(mob()) openHome(); },0);
}
"""

def sub(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)

for name in ("index.html", "maps/richmond_map_detailed_3_tabs.html"):
    p = pathlib.Path(name)
    s = p.read_text(encoding="utf-8")
    assert "homebtn" not in s, "already applied"
    s = sub(s, "</style>\n</head>", CSS + "</style>\n</head>")
    # phones: nothing is docked along the bottom any more
    s = sub(s, "bbl=mob?bbh:0;", "bbl=0;")
    s = sub(s, "const avail=(mob?Math.round(H*0.34)", "const avail=(mob?(H<=500?H-tb.bottom-4:Math.round(H*0.40))")
    s = sub(s, "Math.round(H*0.34)+bbh+16", "60")
    # map 2 opens (and resets) with the ring centred
    s = sub(s, "if(!zc) zc=[bcx,bcy];", "if(!zc){ const rv=mob&&window.__ringView&&window.__ringView(); zc=rv?[rv.x,rv.y-(rv.ty-curFC[1])/(s*zm)]:[bcx,bcy]; }")
    # map 1 keeps the ring centred and sized to the clear area
    s = sub(s, "  { const cb=vbOf(\"county\"), canPan", "  { const rv=mob&&window.__ringView&&window.__ringView(); if(rv){ const rs=rv.px/rv.size, rx=rv.x-W/2/rs, ry=rv.y-rv.ty/rs;\n      pan=[0,0]; panLim=null; panFree=[padL,W-padR]; curVB=[rx,ry,W/rs,H/rs]; curScale=rs; curFree=[rx+padL/rs,ry+padT/rs,rx+(W-padR)/rs,ry+(H-padB)/rs];\n      svg.setAttribute(\"viewBox\",curVB.join(\" \")); return; } }\n  { const cb=vbOf(\"county\"), canPan")
    # phones: map 1 opens with the ZIP Overview showing (desktop already shows it)
    s = sub(s, "S.cmpOpen=false; Object.assign(S,TS[t]);", 'S.cmpOpen=(t==="ring"); Object.assign(S,TS[t]);')
    a = '{ const h0=location.hash.replace("#",""); setTab('
    s = sub(s, a, JS.lstrip("\n") + a)
    p.write_text(s, encoding="utf-8")
    print("patched", name)
