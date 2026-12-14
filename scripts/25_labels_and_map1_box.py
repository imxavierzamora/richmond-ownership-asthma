"""Period box title "Child Asthma Visit Rate by Period"; asthma description removed; parcel-share line and the
"Asthma rates are not compared..." sentence removed from the ZIP area box; map 1 uses the same control box under the intro box as map 2. v18 -> v19 (sandbox numbering)."""
import pathlib,re
d=pathlib.Path("output/map_build_countywide"); s=(d/"index_refineries_v18.html").read_text(encoding="utf8")
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep('box.querySelector("legend").textContent=ring?"Asthma period":"Asthma ER visits";','box.querySelector("legend").textContent="Child Asthma Visit Rate by Period";')
rep('<legend>Asthma period</legend>','<legend>Child Asthma Visit Rate by Period</legend>')
rep('aria-label="Asthma period"','aria-label="Child asthma visit rate by period"')
s,n=re.subn(r'desc:"<b>Child asthma emergency department visit rate\.</b>[^"]*"\}','desc:""}',s); assert n==1
rep('#layerGroups:empty{display:none}','#layerGroups:empty{display:none}\n#layerDesc:empty{display:none}')
rep('''  if(d.parcel) h+=`<p class="sub">${d.parcel.pct_in_ring.toFixed(1)}% of its ${n0(d.parcel.res_parcels)} residential parcels are inside the 3-mile ring.</p>`;\n''','')
rep('''  else h+=`<p class="sub">Parcel ownership was not summarized for this ZIP area.</p>`;\n''','')
rep(' Asthma rates are not compared between inside and outside, because averaging ZIP rates would ignore population size.</p>`;','</p>`;')
# map 1 uses the same box as map 2
a=s.index('function movePeriod(){'); b=s.index('function renderAll(){')
s=s[:a]+'''function movePeriod(){
  const ring=S.tab==="ring", box=$("periodBox"), desc=$("layerDesc"), hint=document.querySelector("#bottombar .hintline");
  const host=document.querySelector("#bottombar .bbrow"), bar=$("bottombar");
  if(box.parentNode!==host||host.firstChild!==box) host.insertBefore(box,host.firstChild);
  box.classList.remove("inintro"); desc.classList.remove("inintro2");
  hint.hidden=ring; bar.hidden=false;
}
'''+s[b:]
rep('(!mob&&S.tab!=="ring"?bbh+10:0)','(!mob?bbh+10:0)')
rep('const bbl=mob?bbh:0;','const bbl=mob?bbh:0;') if False else None
rep('S.tab=t; resetPan(); S.cmpOpen=false; Object.assign(S,TS[t]);','const keepP=S.period; S.tab=t; resetPan(); S.cmpOpen=false; Object.assign(S,TS[t]); S.period=keepP;')
(d/"index_refineries_v19.html").write_text(s,encoding="utf8"); print("ok")
