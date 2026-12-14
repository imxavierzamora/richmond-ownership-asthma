"""Round-3 display edits to the detailed map. Input: index_refineries_v4.html. Output: index_refineries_v5.html.
(1) Refinery circles and their legend keys removed (refineries are shown by their parcels; names stay as labels, hover for capacity).
(2) Legend keys renamed: red = "Chevron Richmond", purple = "Other Refineries".
(3) Labels and Refineries check boxes removed; both are always on.
(4) San Francisco and Marin county names shown whenever any part is in view.
Display only: no data, ring or comparison changed.
Run: python3 -I scripts/11_map_round3_edits.py   (from the project folder)"""
import os,re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D="output/map_build_countywide/"
s=open(D+"index_refineries_v4.html",encoding="utf8").read()
def rep(a,b):
    global s
    assert s.count(a)==1,("anchor",a[:70],s.count(a)); s=s.replace(a,b,1)
# (2) legend names, (1) drop EIA keys
rep('<i class="sitekey"></i>Refinery parcels</span>','<i class="sitekey"></i>Chevron Richmond</span>')
rep('<i class="otherkey"></i>Other refinery-owner industrial parcels (not used)</span>','<i class="otherkey"></i>Other Refineries</span>')
s,n=re.subn(r'\n  if\(showRefs\) h\+=`<div class="swatches"[^\n]*\n','\n',s); assert n==1
# (3) check boxes
s,n=re.subn(r'\n    <div class="togs" id="togs">.*?</div>','',s,flags=re.S); assert n==1
rep('  $("lblChk").addEventListener("change",e=>{S.labels=e.target.checked;renderLabels();});\n','')
s,n=re.subn(r'\n  \$\("togs"\)\.hidden=\(t==="ring"\);\n  if\(t==="ring"\)\{ S\.labels=true;[^\n]*\n','\n  S.labels=true;\n',s); assert n==1
rep('$("refChk").addEventListener("change",e=>{showRefs=e.target.checked;renderRefs();renderLegend();});\n','')
# (1) circles: label only, hover on the label, leader line to the site point
a=s.index("    const cap=(r.y2022"); b=s.index("    const off=(r.id===")
s=s[:a]+'    const gone=!r.y2022, rad=0;\n'+s[b:]
rep('    gF.appendChild(c);\n','')
rep('t.setAttribute("class","reflbl");','t.setAttribute("class","reflbl hov");t.setAttribute("tabindex","0");t.addEventListener("mousemove",e=>refTipAt(e.clientX,e.clientY,r));t.addEventListener("mouseleave",hideTip);t.addEventListener("focus",()=>{const q=t.getBoundingClientRect();refTipAt(q.left+q.width/2,q.top+q.height/2,r);});t.addEventListener("blur",hideTip);')
rep('.refld{stroke:#17212b','.reflbl.hov{pointer-events:auto;cursor:help}\n.refld{stroke:#17212b')
rep(',valero_benicia:[34,-26]}','}')   # Valero has no parcels on the map, so its label goes beside the site point with no leader line
# (4) county names
rep('if(!best||best.share<0.04) return;','if(!best||best.share<(name==="San Francisco"||name==="Marin"?0.002:0.04)) return;')
# (5) button groups: "Who Lives Here" holds owner-occupied, renters, income, poverty, built before 1960, uninsured; tax-break and parcels-in-ring buttons removed
rep('LAYERS.filter(l=>!allowed||allowed.includes(l.id)).forEach(l=>{(groups[l.grp]=groups[l.grp]||[]).push(l);});',
    'const ORD=["asthma","nonocc","renter","income","poverty","pre1960","uninsured"];\n  LAYERS.filter(l=>ORD.includes(l.id)&&(!allowed||allowed.includes(l.id))).sort((a,b)=>ORD.indexOf(a.id)-ORD.indexOf(b.id)).forEach(l=>{const g=l.id==="asthma"?"Health":"Who Lives Here";(groups[g]=groups[g]||[]).push(l);});')
# (6) red-bar disclaimer in the ring-tab side box removed (the Notes window still carries the caveats)
s,n=re.subn(r'\n  h\+=`<p class="callout">The ring area also differs[^\n]*\n','\n',s); assert n==1
# (7) ring tab is a general inside-vs-outside view: ZIP areas cannot be selected there (other tabs unchanged)
rep('function select(z){\n  S.sel=z||null;','function select(z){\n  if(z&&S.tab==="ring") return;\n  S.sel=z||null;')
rep('<p class="sub">Click a ZIP area on the map for its full profile.</p>','')
rep('.zip{stroke:#fff;','svg.ringtab .zip{cursor:default}\n.zip{stroke:#fff;')
# (8) Chevron label always swings west over the bay water, on every tab (it used to sit over 94804 on the county tab)
rep('const off=(r.id==="chevron_richmond"&&S.tab==="county")?[14,58]:REFOFF[r.id];','const off=REFOFF[r.id];')
rep('chevron_richmond:[-78,34]','chevron_richmond:[-84,30]')
open(D+"index_refineries_v5.html","w",encoding="utf8").write(s); print("ok",len(s))
