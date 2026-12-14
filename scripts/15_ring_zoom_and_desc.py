"""Map 1: zoom in ~15% toward the circle and shift it left; move the asthma description and
hint under the period buttons in the intro box (bottom bar hidden on this tab).
Reads index_refineries_v7.html, writes index_refineries_v8.html."""
import pathlib, sys
ZF = float(sys.argv[1]) if len(sys.argv) > 1 else 0.87   # view span factor (1/0.87 = +15% zoom)
DX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.012  # degrees of longitude to move the view east (map moves left)
d = pathlib.Path("output/map_build_countywide")
s = (d/"index_refineries_v7.html").read_text(encoding="utf8")
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

# zoom/shift for the ring tab only
rep('  const bb=VIEWS[S.view];',
 '  const bb=S.tab==="ring"?ringBB():VIEWS[S.view];')
rep('function setView(v){',
 'function ringBB(){\n  const r=VIEWS.rich, cx=(r.lon[0]+r.lon[1])/2+%r, cy=(r.lat[0]+r.lat[1])/2, hx=(r.lon[1]-r.lon[0])/2*%r, hy=(r.lat[1]-r.lat[0])/2*%r;\n  return {lon:[cx-hx,cx+hx],lat:[cy-hy,cy+hy]};\n}\nfunction setView(v){' % (DX, ZF, ZF))

# description + hint go under the period buttons on the ring tab
rep('function movePeriod(){\n  const box=$("periodBox"), host=S.tab==="ring"?document.querySelector(".titlecard"):document.querySelector("#bottombar .bbrow");\n  if(box.parentNode!==host) host.appendChild(box);\n  box.classList.toggle("inintro",S.tab==="ring");\n}',
'''function movePeriod(){
  const ring=S.tab==="ring", box=$("periodBox"), desc=$("layerDesc"), hint=document.querySelector("#bottombar .hintline,.titlecard .hintline");
  const host=ring?document.querySelector(".titlecard"):document.querySelector("#bottombar .bbrow");
  if(box.parentNode!==host) host.appendChild(box);
  box.classList.toggle("inintro",ring);
  const bar=$("bottombar");
  if(ring){ [desc,hint].forEach(e=>{ if(e.parentNode!==document.querySelector(".titlecard")) document.querySelector(".titlecard").appendChild(e); }); desc.classList.add("inintro2"); }
  else { [desc,hint].forEach(e=>{ if(e.parentNode!==bar) bar.appendChild(e); }); desc.classList.remove("inintro2"); }
  bar.hidden=ring;
}''')
rep('  $("layerDesc").innerHTML=l.desc;',
 '  $("layerDesc").innerHTML=(S.tab==="ring"&&S.layer==="asthma")?l.desc.replace(/, as published by the California Department of Public Health\\. Color classes are shared across the three periods, so the same color means the same rate in every period\\./,"."):l.desc;')
rep('.hintline{', '#left .inintro2{margin-top:8px}\n#left .hintline{margin-top:4px}\n.bbar[hidden]{display:none}\n.hintline{')
(d/"index_refineries_v8.html").write_text(s, encoding="utf8")
print("ok", len(s), ZF, DX)
