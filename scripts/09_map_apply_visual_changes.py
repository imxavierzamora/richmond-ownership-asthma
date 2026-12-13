"""Visual changes from the Dec. 13, 2026 change list (water, readable labels, no ZIP picker, plainer ownership wording),
applied to the countywide page template.
Inputs : output/map_build_countywide/page_template_countywide.html, output/map_build_countywide/water.json
Output : output/map_build_countywide/page_template_countywide_v2.html
Run    : python3 -I scripts/09_map_apply_visual_changes.py   (from the project folder)"""
import os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = "output/map_build_countywide"
t = open(B + "/page_template_countywide.html", encoding="utf-8").read()
water = open(B + "/water.json").read().strip().replace("</", "<\\/")
def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80]); t = t.replace(old, new)
# 1 water
rep('<g id="gLand"></g><g id="gZips"></g>', '<g id="gLand"></g><g id="gWater"></g><g id="gZips"></g>')
rep('.lbl{', 'path.water{fill:var(--water);stroke:var(--water);stroke-width:.6px;vector-effect:non-scaling-stroke;pointer-events:none}\n.lbl{')
rep('const cent={};', 'const WATER=' + water + ';\n{const p=document.createElementNS(NS,"path");p.setAttribute("d",geomD(WATER));p.setAttribute("fill-rule","evenodd");p.setAttribute("class","water");p.setAttribute("aria-hidden","true");$("gWater").appendChild(p);}\nconst cent={};')
rep('    <li>Land and county lines:', '    <li>Water areas: U.S. Census Bureau, 2024 TIGER/Line Shapefiles, Area Water, for Contra Costa, Solano, Sacramento and San Joaquin counties. Retrieved Dec. 13, 2026. Used for map display only; smaller water bodies are omitted and shorelines simplified.</li>\n    <li>Land and county lines:')
# 2 labels
t, k = re.subn(r'\.lbl\{[^}]*\}', '.lbl{font:800 var(--lfs,5px)/1 var(--sans);fill:#111c26;text-anchor:middle;dominant-baseline:central;paint-order:stroke;stroke:#fff;stroke-width:4.5px;stroke-linejoin:round;pointer-events:none;vector-effect:non-scaling-stroke}', t, count=1); assert k == 1
rep('.maptag{font:600 var(--lfs,5px)/1 var(--sans);fill:#243746;paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-opacity:.9;pointer-events:none}',
    '.maptag{font:600 var(--lfs,5px)/1 var(--sans);fill:#243746;paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-opacity:.9;pointer-events:none;vector-effect:non-scaling-stroke}')
rep('const fs=(S.view==="rich"?11:9)/curScale;', 'const fs=(S.view==="rich"?11:9)/curScale, zfs=(S.view==="rich"?13:10.5)/curScale;')
rep('t.setAttribute("style",`font-size:${fs}px`);t.textContent=z;', 't.setAttribute("style",`font-size:${zfs}px`);t.textContent=z;')
# 3 picker
rep('      <label for="zipSel">ZIP area</label>\n      <select id="zipSel"></select>\n      <button class="btn" type="button" id="clearBtn">Clear</button>\n', '')
rep('<label class="chk" style="margin-left:auto"><input type="checkbox" id="lblChk"', '<label class="chk"><input type="checkbox" id="lblChk"')
rep('  const sel=$("zipSel");\n  sel.innerHTML=\'<option value="">Choose a ZIP area</option>\'+ZIPS.map(z=>`<option value="${z}">${z}</option>`).join("");\n  sel.addEventListener("change",e=>select(e.target.value||null));\n  $("clearBtn").addEventListener("click",()=>select(null));\n', '')
rep('  $("zipSel").value=S.sel||"";\n', '')
rep(' $("zipSel").value=S.sel||"";', '')
rep('Select a ZIP area on the map or in the list for its full profile.', 'Click a ZIP area on the map for its full profile.')
rep('Choose a ZIP area to see', 'Click a ZIP area to see')
# 4 wording
rep('label:"Non-owner-occupied-looking homes"', 'label:"May not be owner-occupied"')
rep("label:\"Homeowners' exemption share\"", 'label:"Homeowner tax break"')
rep('add("nonocc","Look non-owner-occupied"', 'add("nonocc","May not be owner-occupied"')
rep('add("ho","Homeowners\' exemption"', 'add("ho","Homeowner tax break"')
rep('row("Look non-owner-occupied"', 'row("May not be owner-occupied"')
rep('row("Claim homeowners\' exemption"', 'row("Claim homeowner tax break"')
rep('<td>Look non-owner-occupied</td>', '<td>May not be owner-occupied</td>')
rep("<td>Claim homeowners' exemption</td>", '<td>Claim homeowner tax break</td>')
rep('h:"Look non-owner-occupied"', 'h:"May not be owner-occupied"')
rep('h:"Homeowners\' exemption"', 'h:"Homeowner tax break"')
t, k = re.subn(r'desc:"<b>Share of single-family and townhouse parcels that look non-owner-occupied</b>[^"]*"', 'desc:"<b>Homes whose records suggest the owner may not live there.</b> Darker means more."', t); assert k == 1
t, k = re.subn(r'desc:"<b>Share of single-family and townhouse parcels claiming the homeowners\' exemption</b>[^"]*"', 'desc:"<b>Homes claiming a property tax break for owners who live there.</b> Darker means more."', t); assert k == 1
rep('      <h3>How ownership is classified</h3>\n      <ul>\n', '      <h3>How ownership is classified</h3>\n      <ul>\n        <li>"May not be owner-occupied" on the map is the screen called "non-owner-occupied-looking" below. It is not a count of rentals.</li>\n        <li>"Homeowner tax break" on the map is the share of parcels claiming the California homeowners\' exemption. A lower share suggests fewer owner-occupants, but not every owner-occupant files for it.</li>\n')
# 5 nudge the Solano County name east (screen px) so the Valero Benicia marker does not sit on it
rep('t.setAttribute("x",best.x.toFixed(1));t.setAttribute("y",best.y.toFixed(1));t.setAttribute("class","ctylbl");',
    'const nx=name==="Solano"?80/curScale:0, ny=name==="Solano"?16/curScale:0;t.setAttribute("x",(best.x+nx).toFixed(1));t.setAttribute("y",(best.y+ny).toFixed(1));t.setAttribute("class","ctylbl");')
open(B + "/page_template_countywide_v2.html", "w", encoding="utf-8").write(t)
print("ok", len(t))
