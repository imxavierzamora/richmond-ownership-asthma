"""Drop '(closed)' from on-map refinery labels and the 'Not listed by EIA' Jan. 1, 2022 tooltip entry. v15 -> v16."""
import pathlib
d=pathlib.Path("output/map_build_countywide"); s=(d/"index_refineries_v15.html").read_text(encoding="utf8")
def rep(a,b):
    global s; assert s.count(a)==1,a[:60]; s=s.replace(a,b)
rep('t.textContent=r.short+(gone?" (closed)":"");','t.textContent=r.short;')
rep('''  h+=`<div class="tr"><span>Jan. 1, 2022</span><span></span></div><div style="margin:0 0 4px">${r.y2022?refRow(r.y2022):"Not listed by EIA (last listed Jan. 1, "+r.last+")"}</div>`;''',
    '''  if(r.y2022) h+=`<div class="tr"><span>Jan. 1, 2022</span><span></span></div><div style="margin:0 0 4px">${refRow(r.y2022)}</div>`;''')
(d/"index_refineries_v16.html").write_text(s,encoding="utf8"); print("ok")
