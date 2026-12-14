"""Map 1 tab name and box title; remove the asthma note; extend the side box to the 14 px margin;
white borders for hovered/selected ZIP areas; hide the county outlines over water.
Reads index_refineries_v10.html, writes index_refineries_v11.html."""
import pathlib
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v10.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

# names
rep('<span class="tl">Inside vs. Outside: An Overview</span>', '<span class="tl">Living Near the Refinery</span>')
rep('title:"Inside vs. Outside: An Overview"', 'title:"Living Near the Refinery"')
rep('<h2>Inside and outside the ring, side by side</h2>', '<h2>Inside vs. Outside: An Overview</h2>')
rep('  h+=`<h3 class="bold">Child asthma ED visits</h3><p class="small" style="margin:0">The map colors show the rate for each ZIP area.</p>`;\n', '')

# bottom margin of the left column on map 1 = 14 px, like the left and top margins
rep('(H-(tb.bottom+12)-bbh-40)); const tc=$("left").firstElementChild.offsetHeight; document.documentElement.style.setProperty("--pmax",Math.max(160,avail-tc-12)+"px");',
    '(S.tab==="ring"?(H-(tb.bottom+12)-14):(H-(tb.bottom+12)-bbh-40))); const tc=$("left").firstElementChild.offsetHeight; document.documentElement.style.setProperty("--pmax",Math.max(160,avail-tc-(S.tab==="ring"&&!mob?10:12))+"px");')
rep('  svg.classList.toggle("ringtab",t==="ring");', '  svg.classList.toggle("ringtab",t==="ring"); document.body.classList.toggle("ringtab",t==="ring");')
rep('.bbar[hidden]{display:none}', '.bbar[hidden]{display:none}\n@media (min-width:821px){body.ringtab #left{max-height:calc(100vh - var(--bar,62px) - 26px)}}')

# white borders for hover and selection
rep('hlEl.style.stroke=kb?"var(--focus)":"#243746"; hlEl.style.strokeWidth=kb?"3.5px":"2px"; hlEl.style.display="";',
    'hlEl.style.stroke=kb?"var(--focus)":"#fff"; hlEl.style.strokeWidth="3.5px"; hlEl.style.display="";')
rep('function hideHL(){ if(hlEl) hlEl.style.display="none"; }',
    'function hideHL(){ if(hlEl) hlEl.style.display="none"; }\nlet selEl=null;\nfunction drawSel(){\n  if(!selEl){selEl=document.createElementNS("http://www.w3.org/2000/svg","path");selEl.setAttribute("class","hl");gZ.parentNode.insertBefore(selEl,gZ.nextSibling);}\n  if(S.sel&&zEl[S.sel]){selEl.setAttribute("d",zEl[S.sel].getAttribute("d"));selEl.style.stroke="#fff";selEl.style.strokeWidth="4.5px";selEl.style.display="";}\n  else selEl.style.display="none";\n}')
rep('.zip.sel{stroke:#243746;stroke-width:3px}', '.zip.sel{stroke:#fff;stroke-width:1px}')
rep('function renderMap(){\n  const l=L[S.layer];', 'function renderMap(){\n  const l=L[S.layer];\n  drawSel();')

# county outlines are hidden where they run over water
rep('$("gWater").appendChild(p);}',
    '$("gWater").appendChild(p);\n  const m=document.createElementNS(NS,"mask");m.setAttribute("id","noWater");m.setAttribute("maskUnits","userSpaceOnUse");["x","y"].forEach(a=>m.setAttribute(a,"-200000"));["width","height"].forEach(a=>m.setAttribute(a,"400000"));\n  const rc=document.createElementNS(NS,"rect");["x","y"].forEach(a=>rc.setAttribute(a,"-200000"));["width","height"].forEach(a=>rc.setAttribute(a,"400000"));rc.setAttribute("fill","#fff");m.appendChild(rc);\n  const wp=document.createElementNS(NS,"path");wp.setAttribute("d",geomD(WATER));wp.setAttribute("fill-rule","evenodd");wp.setAttribute("fill","#000");m.appendChild(wp);\n  document.querySelector("#map defs").appendChild(m);$("gCty").setAttribute("mask","url(#noWater)");}')
(d/"index_refineries_v11.html").write_text(s, encoding="utf8")
print("ok", len(s))
