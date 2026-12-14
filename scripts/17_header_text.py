"""Header and sub-header text. Reads index_refineries_v9.html, writes index_refineries_v10.html."""
import pathlib
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v9.html").read_text(encoding="utf8")
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
rep('<h1>Child asthma ED visit rates, income, housing and ownership by ZIP area, Contra Costa County</h1>',
    '<h1>What your ZIP says about income, housing and asthma</h1>')
rep('<p class="deck">Compare residents who rent vs own their home within 3 miles from the Chevron Richmond refinery with child asthma ED visit rates.</p>',
    "<p class=\"deck\">See who lives around Chevron's Richmond refinery, including income, housing and children's health.</p>")
(d/"index_refineries_v10.html").write_text(s, encoding="utf8")
print("ok", len(s))
