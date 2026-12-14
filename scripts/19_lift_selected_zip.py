"""Drop the dark Contra Costa outline (it left broken dark and white shoreline edges once hidden over water),
and lift the selected ZIP area: redrawn on top, grown 3% about the middle of its bounding box, with a shadow and a white border.
Reads index_refineries_v11.html, writes index_refineries_v13.html."""
import pathlib
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v11.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)
rep('path.cty.cc{stroke:#243746;stroke-width:1.4px}', 'path.cty.cc{stroke:none}')
rep('function renderMap(){\n  const l=L[S.layer];\n  drawSel();', 'function renderMap(){\n  const l=L[S.layer];')
rep('  if(S.sel&&zEl[S.sel]) gZ.appendChild(zEl[S.sel]);\n}', '  if(S.sel&&zEl[S.sel]) gZ.appendChild(zEl[S.sel]);\n  drawSel();\n}')
rep('selEl.style.stroke="#fff";selEl.style.strokeWidth="4.5px";selEl.style.display="";}',
    'selEl.setAttribute("fill-rule","evenodd");selEl.style.fill=zEl[S.sel].getAttribute("fill");selEl.style.stroke="#fff";selEl.style.strokeWidth="5px";selEl.style.display="";\n    const calm=matchMedia("(prefers-reduced-motion: reduce)").matches;\n    selEl.style.transformBox="fill-box";selEl.style.transformOrigin="50% 50%";selEl.style.filter="drop-shadow(0 4px 6px rgba(0,0,0,.5))";\n    selEl.style.transition="none";selEl.style.transform="scale(1)";void selEl.getBoundingClientRect();\n    selEl.style.transition=calm?"none":"transform .16s ease-out";selEl.style.transform="scale(1.03)";}')
(d/"index_refineries_v13.html").write_text(s, encoding="utf8")
print("ok", len(s))
