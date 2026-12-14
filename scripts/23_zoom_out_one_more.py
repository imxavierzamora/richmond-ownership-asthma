"""Explore tab: allow one more zoom-out step (minimum zoom 0.7 -> 0.45, i.e. two 1.5x button steps from the start view). v16 -> v17."""
import pathlib
d=pathlib.Path("output/map_build_countywide"); s=(d/"index_refineries_v16.html").read_text(encoding="utf8")
for a,b,n in [("zm=Math.min(16,Math.max(0.7,zm*f))","zm=Math.min(16,Math.max(0.45,zm*f))",1),("$(\"zOut\").disabled=zm<=0.7+1e-6","$(\"zOut\").disabled=zm<=0.45+1e-6",1)]:
    assert s.count(a)==n,a; s=s.replace(a,b)
(d/"index_refineries_v17.html").write_text(s,encoding="utf8"); print("ok")
