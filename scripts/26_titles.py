"""Period box title -> "Child Asthma Emergency Dept. Visit Rate by Period"; map 2 title -> "Explore Contra Costa County". v19 -> v20 (sandbox numbering)."""
import pathlib
d=pathlib.Path("output/map_build_countywide"); s=(d/"index_refineries_v19.html").read_text(encoding="utf8")
for a,b in [("Child Asthma Visit Rate by Period","Child Asthma Emergency Dept. Visit Rate by Period"),("Child asthma visit rate by period","Child asthma emergency dept. visit rate by period"),("Explore the Map","Explore Contra Costa County")]:
    n=s.count(a); print(a,n); assert n>=1; s=s.replace(a,b)
a=".bbar[hidden]{display:none}"; assert s.count(a)==1; s=s.replace(a,a+"\n#periodBox legend{line-height:1.4}")
(d/"index_refineries_v20.html").write_text(s,encoding="utf8")
