"""Map 1 follow-ups: drop the 'All 36 ZIP areas' column, bold the section headings, reword the
survey note and the asthma note, and move/zoom the ring-tab view.
Reads index_refineries_v8.html, writes index_refineries_v9.html.
Usage: 16_ring_text_and_view.py ZF DX DY   (ZF = span factor, DX/DY = degrees east/north to move the view)"""
import pathlib, re, sys
ZF = float(sys.argv[1]); DX = float(sys.argv[2]); DY = float(sys.argv[3])
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v8.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

# view: zoom, move left (view east) and down (view north)
s, n = re.subn(r'function ringBB\(\)\{.*?\n\}\n',
 'function ringBB(){\n  const r=VIEWS.rich, cx=(r.lon[0]+r.lon[1])/2+%r, cy=(r.lat[0]+r.lat[1])/2+%r, hx=(r.lon[1]-r.lon[0])/2*%r, hy=(r.lat[1]-r.lat[0])/2*%r;\n  return {lon:[cx-hx,cx+hx],lat:[cy-hy,cy+hy]};\n}\n' % (DX, DY, ZF, ZF), s, flags=re.S)
assert n == 1

# side-by-side box
rep('<th scope="col">Outside ring (32 ZIP areas)</th><th scope="col">All 36 ZIP areas</th></tr></thead><tbody>`+\n    cmpRow("Homes that are rented",c.renter,v=>P(v),c.renter_moe)+',
    '<th scope="col">Outside ring (32 ZIP areas)</th></tr></thead><tbody>`+\n    cmpRow("Homes that are rented",c.renter,v=>P(v),c.renter_moe)+')
# cmpRow prints every value; for the ring overview only the first two
rep('function ringOverview(){\n  const c=D.ring_cmp, P=v=>v.toFixed(1)+"%";',
    'function ringOverview(){\n  const c0=D.ring_cmp, P=v=>v.toFixed(1)+"%";\n  const tw=a=>a.slice(0,2), c=Object.assign({},c0,{renter:tw(c0.renter),income:tw(c0.income),poverty:tw(c0.poverty),pre1960:tw(c0.pre1960),uninsured:tw(c0.uninsured),renter_moe:tw(c0.renter_moe),poverty_moe:tw(c0.poverty_moe),pre1960_moe:tw(c0.pre1960_moe),uninsured_moe:tw(c0.uninsured_moe)});')
rep('Outside ring: the other 32 ZIP areas in the asthma file. ± is the 90% margin of error. Income figures are weighted medians of ZIP-area medians, so they are approximate and have no margin of error.</p>`;\n  h+=`<h3>Child',
    'Outside ring: the other county ZIP areas. ± is the 90% margin of error. Income figures are weighted medians of ZIP-area medians, so they are approximate and have no margin of error.</p>`;\n  h+=`<h3>Child')
rep(' Rates are not compared between ring and outside here, because averaging ZIP rates would ignore population size and this map does not adjust for other differences between areas. Click a ZIP area to see its rates by period and a year-by-year line.</p>`;', '</p>`;')
# bold headings in the overview
i0=s.index('function ringOverview()'); i1=s.index('function panelDefault()')
seg=s[i0:i1]
for t in ('Who owns (2026 Assessor roll)','Who lives here (survey, 2020–2024)','Child asthma ED visits'):
    assert seg.count('<h3>'+t+'</h3>')==1, t
    seg=seg.replace('<h3>'+t+'</h3>', '<h3 class="bold">'+t+'</h3>')
s=s[:i0]+seg+s[i1:]
rep('#left .hintline{margin-top:4px}', '.panel h3.bold{font-weight:800;color:var(--ink);font-size:12.5px}\n#left .hintline{margin-top:4px}')
(d/"index_refineries_v9.html").write_text(s, encoding="utf8")
print("ok", len(s), ZF, DX, DY)
