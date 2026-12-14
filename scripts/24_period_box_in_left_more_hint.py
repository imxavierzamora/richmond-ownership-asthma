"""Explore tab: remove the Asthma ER visits layer pill; the three period buttons take its place (titled "Asthma ER visits") and
choosing one selects the asthma layer; the whole control box moves under the intro box in the left column (desktop);
the ZIP box sits below it with the same 10 px gap; a down chevron shows when the ZIP box has more to scroll to;
the "series break?" label is removed from the asthma charts. v17 -> v18 (sandbox numbering)."""
import pathlib, re
d=pathlib.Path("output/map_build_countywide"); s=(d/"index_refineries_v17.html").read_text(encoding="utf8")
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
# move the control box into the left column, between the intro box and the ZIP box
m=re.search(r'<section id="bottombar".*?</section>\n\n',s,re.S); blk=m.group(0); s=s.replace(blk,"")
rep('  <aside id="panelCard" class="card panel" hidden aria-label="Details">', '  '+blk.strip()+'\n  <aside id="panelCard" class="card panel" hidden aria-label="Details">')
rep('<div id="panel" aria-live="polite"></div>','<div id="panel" aria-live="polite"></div>\n    <div class="morehint" id="moreHint" hidden aria-hidden="true"><span><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 9l7 7 7-7"/></svg></span></div>')
rep('@media (min-width:821px){#left{max-height:calc(100vh - var(--bar,62px) - var(--bb,110px) - 40px)}}',
    '@media (min-width:821px){#left{max-height:calc(100vh - var(--bar,62px) - 26px)}\n  #left .bbar{position:static;width:auto;max-width:none}}')
rep('.bbar[hidden]{display:none}','''.bbar[hidden]{display:none}
.morehint{position:sticky;bottom:0;height:0;pointer-events:none}
.morehint[hidden]{display:none}
.morehint span{position:absolute;left:-16px;right:-16px;bottom:-16px;height:46px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:4px;color:var(--ink);background:linear-gradient(rgba(255,255,255,0),var(--card) 70%)}
.morehint svg{animation:nudge 1.6s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:translateY(0)}50%{transform:translateY(3px)}}
@media (prefers-reduced-motion:reduce){.morehint svg{animation:none}}''')
# fit(): the box no longer sits at the bottom on desktop
rep('const bbh=_bb.offsetHeight, lgh=mob?0:_lg.offsetHeight;','const bbh=_bb.offsetHeight, lgh=mob?0:_lg.offsetHeight, bbl=mob?bbh:0;')
rep('setProperty("--bb",bbh+"px")','setProperty("--bb",bbl+"px")')
rep('(H-(tb.bottom+12)-bbh-40)','(H-(tb.bottom+12)-14)')
rep('avail-tc-(S.tab==="ring"&&!mob?10:12)','avail-tc-(!mob&&S.tab!=="ring"?bbh+10:0)-(S.tab==="ring"&&!mob?10:12)')
rep('Math.max(bbh,lgh)+30','Math.max(bbl,lgh)+30')
# pills: no asthma pill; period buttons select the asthma layer
rep('LAYERS.filter(l=>ORD.includes(l.id)&&(!allowed','LAYERS.filter(l=>l.id!=="asthma"&&ORD.includes(l.id)&&(!allowed')
rep('function syncPeriod(){ document.querySelectorAll(\'input[name=period]\').forEach(r=>{r.checked=(r.value===S.period);}); }',
    'function syncPeriod(){ document.querySelectorAll(\'input[name=period]\').forEach(r=>{r.checked=(S.layer==="asthma"&&r.value===S.period);}); document.querySelectorAll(\'input[name=layer]\').forEach(r=>{r.checked=(r.value===S.layer);}); }')
rep('if(e.target.name==="period"){S.period=e.target.value;renderAll();}','if(e.target.name==="period"){S.period=e.target.value;S.layer="asthma";renderAll();}')
rep('if(e.target.name==="layer"){S.layer=e.target.value;renderAll();}','if(e.target.name==="layer"){S.layer=e.target.value;renderAll();}')
rep('''  if(box.parentNode!==host) host.appendChild(box);
  box.classList.toggle("inintro",ring);''','''  if(ring){ if(box.parentNode!==host) host.appendChild(box); } else if(box.parentNode!==host||host.firstChild!==box) host.insertBefore(box,host.firstChild);
  box.querySelector("legend").textContent=ring?"Asthma period":"Asthma ER visits";
  box.classList.toggle("inintro",ring);''')
rep('$("periodBox").hidden = S.layer!=="asthma";','$("periodBox").hidden = false; syncPeriod();')
# chart label
rep('<text x="${xs(2015.5)+3}" y="${pt+7}" font-size="8.5" fill="#cf112c">series break?</text>','')
# scroll hint
rep('{ const h0=location.hash.replace("#","");','''let moreRAF=0;
function updateMore(){ moreRAF=0; const pc=$("panelCard"), m=$("moreHint"); m.hidden=pc.hidden||!(pc.scrollHeight>pc.clientHeight+4&&pc.scrollTop+pc.clientHeight<pc.scrollHeight-6); }
function schedMore(){ if(!moreRAF) moreRAF=requestAnimationFrame(updateMore); }
$("panelCard").addEventListener("scroll",schedMore); window.addEventListener("resize",schedMore);
{ const _rp=renderPanel, _fit=fit, _upv=updatePanelVis;
  renderPanel=function(){ const r=_rp.apply(this,arguments); schedMore(); return r; };
  fit=function(){ const r=_fit.apply(this,arguments); schedMore(); return r; };
  updatePanelVis=function(){ const r=_upv.apply(this,arguments); schedMore(); return r; }; }
{ const h0=location.hash.replace("#","");''')
(d/"index_refineries_v18.html").write_text(s,encoding="utf8"); print("ok")
