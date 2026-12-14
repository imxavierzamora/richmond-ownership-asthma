"""Map 1 (ring tab): rename tab, color the map by asthma rate only, move the three
period buttons into the intro box, list every metric in the side-by-side box.
Reads index_refineries_v6.html, writes index_refineries_v7.html."""
import re, pathlib
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v6.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

# 1. tab name
rep('<span class="tl">Inside vs. outside the ring</span>', '<span class="tl">Inside vs. Outside: An Overview</span>')
rep('title:"Inside vs. outside the ring"', 'title:"Inside vs. Outside: An Overview"')

# 2. ring tab colors by asthma only; no metric buttons
rep('const S={layer:"renter",', 'const S={layer:"asthma",')
rep('ring:{layer:"renter",period:"2013-2015",sel:null}', 'ring:{layer:"asthma",period:"2013-2015",sel:null}')
s, n = re.subn(r'layers:\["income","poverty","renter","pre1960","uninsured","nonocc"\],note:"[^"]*"',
  'layers:[],note:"The map shows child asthma ED visit rates. Pick a period to change the colors. The box on the left lists every measure for the area inside the 3-mile ring and the area outside it. Click a ZIP area for its own numbers; Close returns to the comparison."', s)
assert n == 1
rep('.hintline{', '#layerGroups:empty{display:none}\n#left .inintro{margin-top:10px;padding-top:9px;border-top:1px solid var(--rule)}\n.hintline{')

# 3. move the period box into the intro card on the ring tab
rep('function renderAll(){',
 'function movePeriod(){\n  const box=$("periodBox"), host=S.tab==="ring"?document.querySelector(".titlecard"):document.querySelector("#bottombar .bbrow");\n  if(box.parentNode!==host) host.appendChild(box);\n  box.classList.toggle("inintro",S.tab==="ring");\n}\nfunction renderAll(){\n  movePeriod();')

# 4. side-by-side box lists every metric on the ring tab
rep('function panelDefault(){\n  const c=D.ring_cmp, id=S.layer;',
'''function ringOverview(){
  const c=D.ring_cmp, P=v=>v.toFixed(1)+"%";
  let h=`<h2>Inside and outside the ring, side by side</h2>`;
  h+=`<h3>Who owns (2026 Assessor roll)</h3><table class="cmp zcmp"><thead><tr><th scope="col">Single-family and townhouse parcels</th><th scope="col">Inside 3-mile ring</th><th scope="col">Outside ring*</th></tr></thead><tbody>`+
    `<tr><td>May not be owner-occupied</td><td>${P(c.sf_nonocc[0])}</td><td>${P(c.sf_nonocc[1])}</td></tr>`+
    `<tr><td>Claim homeowner tax break</td><td>${P(c.sf_ho[0])}</td><td>${P(c.sf_ho[1])}</td></tr>`+
    `<tr><td>Parcels counted</td><td>${n0(c.sf_nonocc_n[0])}</td><td>${n0(c.sf_nonocc_n[1])}</td></tr></tbody></table>`+
    `<p class="small">*Outside means all other residential parcels in Contra Costa County beyond the 3-mile ring. The gap between the groups ranged from 6.0 to 11.8 percentage points depending on how "unclear" and trust-held parcels were treated.</p>`;
  h+=`<h3>Who lives here (survey, 2020–2024)</h3><table class="cmp zcmp"><thead><tr><th scope="col">Measure</th><th scope="col">Inside ring (4 ZIP areas)</th><th scope="col">Outside ring (32 ZIP areas)</th><th scope="col">All 36 ZIP areas</th></tr></thead><tbody>`+
    cmpRow("Homes that are rented",c.renter,v=>P(v),c.renter_moe)+
    cmpRow("Median household income",c.income,v=>"$"+n0(v))+
    cmpRow("People below poverty level",c.poverty,v=>P(v),c.poverty_moe)+
    cmpRow("Homes built before 1960",c.pre1960,v=>P(v),c.pre1960_moe)+
    cmpRow("People without health insurance",c.uninsured,v=>P(v),c.uninsured_moe)+`</tbody></table>`+
    `<p class="small">Inside ring: 4 ZIP areas (94801, 94804, 94805, 94806), where most residential parcels are inside the 3-mile ring. Outside ring: the other 32 ZIP areas in the asthma file. ± is the 90% margin of error. Income figures are weighted medians of ZIP-area medians, so they are approximate and have no margin of error.</p>`;
  h+=`<h3>Child asthma ED visits</h3><p class="small" style="margin:0">The map colors show the rate for each ZIP area. Rates are not compared between ring and outside here, because averaging ZIP rates would ignore population size and this map does not adjust for other differences between areas. Click a ZIP area to see its rates by period and a year-by-year line.</p>`;
  return h;
}
function panelDefault(){
  if(S.tab==="ring") return ringOverview();
  const c=D.ring_cmp, id=S.layer;''')

(d/"index_refineries_v7.html").write_text(s, encoding="utf8")
print("ok", len(s))
