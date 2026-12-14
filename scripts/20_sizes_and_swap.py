"""Page header 28 px (desktop), box title 22 px, and the survey section first in the map 1 box.
Reads index_refineries_v13.html, writes index_refineries_v14.html."""
import pathlib
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v13.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)
rep('h1{font:700 18px/1.18 var(--serif);margin:0 0 6px;letter-spacing:-.005em}',
    'h1{font:700 18px/1.18 var(--serif);margin:0 0 6px;letter-spacing:-.005em}\n@media (min-width:821px){.titlecard h1{font-size:28px;line-height:33px}}\n.panel h2.ovt{font-size:22px;line-height:25.3px}')
rep('<h2>Inside vs. Outside: An Overview</h2>', '<h2 class="ovt">Inside vs. Outside: An Overview</h2>')
i0 = s.index('function ringOverview()'); i1 = s.index('function panelDefault()')
seg = s[i0:i1]
a = seg.index('  h+=`<h3 class="bold">Who owns')
b = seg.index('  h+=`<h3 class="bold">Who lives here')
c = seg.index('  return h;')
seg = seg[:a] + seg[b:c] + seg[a:b] + seg[c:]
s = s[:i0] + seg + s[i1:]
(d/"index_refineries_v14.html").write_text(s, encoding="utf8")
print("ok", len(s))
