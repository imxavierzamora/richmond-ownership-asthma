"""Layout and wording changes (Dec. 13, 2026, second round): range key from the simple map, new description, metric buttons in a bottom bar
with short names, ZIP box moved to the left column with inside/outside-the-ring numbers, ring tab without the tax-break option and checkboxes.
Inputs : output/map_build_countywide/page_template_countywide_v2.html      Output: output/map_build_countywide/page_template_countywide_v3.html
Run    : python3 -I scripts/09_map_apply_layout_changes.py   (from the project folder)"""
import os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = "output/map_build_countywide"
t = open(B + "/page_template_countywide_v2.html", encoding="utf-8").read()
def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:90]); t = t.replace(old, new)
def sub(pat, new, flags=re.S):
    global t
    t, k = re.subn(pat, lambda m: new, t, count=1, flags=flags); assert k == 1, pat[:80]

# ---- 2. description and byline
sub(r'<p class="deck">.*?</p>', '<p class="deck">Compare residents who rent vs own their home within 3 miles from the Chevron Richmond refinery with child asthma ED visit rates.</p>')
sub(r'<p class="byline">.*?</p>', '<p class="byline"><b>By Xavier Zamora</b> · Dec. 9, 2026</p>')

# ---- structure: left column = title card + ZIP box; bottom bar = metric buttons
sub(r'  <section class="card controls" aria-label="Choose what the map shows">.*?</section>\n</aside>',
    '''  <aside id="panelCard" class="card panel" hidden aria-label="Details">
    <div class="phead"><button class="btn" type="button" id="closeP">Close</button></div>
    <div id="panel" aria-live="polite"></div>
  </aside>
</aside>''')
rep('<aside id="left" class="float" aria-label="Map controls">', '<aside id="left" class="float" aria-label="About the map and ZIP area details">')
sub(r'<aside id="panelCard" class="card float panel" hidden aria-label="Details">.*?</aside>\n',
    '''<section id="bottombar" class="card float bbar" aria-label="Choose what the map shows">
  <div class="bbrow">
    <div class="groups" id="layerGroups" role="group" aria-label="Choose what the map shows"></div>
    <fieldset id="periodBox" hidden>
      <legend>Asthma period</legend>
      <div class="pills" id="periodPills" role="radiogroup" aria-label="Asthma period"></div>
    </fieldset>
    <div class="togs" id="togs">
      <label class="chk"><input type="checkbox" id="lblChk" checked> Labels</label>
    </div>
  </div>
  <p class="layerdesc" id="layerDesc" aria-live="polite"></p>
  <p class="hintline">Double-click empty map to recenter.</p>
</section>
''')
rep('  $("tabKick").textContent=TABS[t].kick; $("tabTitle").textContent=TABS[t].title; $("tabNote").textContent=TABS[t].note;\n', '')

# ---- css
css = '''
/* second-round layout */
#left .panel{position:static;width:auto;right:auto;top:auto;padding:14px 16px 16px;overflow:auto;max-height:var(--pmax,60vh)}
#left .panel[hidden]{display:none}
.bbar{left:14px;right:calc(var(--lgw,380px) + 28px);bottom:14px;padding:9px 14px 8px;display:grid;gap:5px}
.bbrow{display:flex;flex-wrap:wrap;gap:6px 22px;align-items:flex-end}
.bbar .groups{display:flex;flex-wrap:wrap;gap:6px 20px}
.bbar legend{margin:0 0 4px;font-size:10px}
.bbar .togs{display:flex;gap:14px;margin-left:auto;align-self:center}
.bbar .togs[hidden]{display:none}
.bbar .layerdesc{font-size:12px;line-height:1.35;margin:0}
.hintline{font-size:11.5px;color:var(--ink3);margin:0}
.legend{left:auto;right:14px;bottom:14px;width:var(--lgw,380px);max-width:none;min-width:0;padding:10px 14px 9px}
.legend .swatches{display:flex;flex-wrap:wrap;gap:3px 14px;font-size:12px}
.legend .swatches .sw{white-space:nowrap}
.legbar{display:flex;height:14px;border:1px solid rgba(0,0,0,.35);margin:2px 0 0}
.legbar i{flex:1}
.legends{display:flex;justify-content:space-between;margin:0 0 2px}
.legends span{display:grid;line-height:1.2}
.legends span:last-child{text-align:right}
.legends b{font-size:15px;font-variant-numeric:tabular-nums}
.legends small{font-size:11.5px;color:var(--ink3)}
.zcmp{font-size:12.5px;margin:4px 0 6px}
.zcmp th,.zcmp td{padding:6px 4px}
.zcmp thead th{font-size:11px}
.zcmp tr.active td{background:rgba(207,17,44,.09)}
.zcmp td .moe{display:block;font-size:11px}
@media (min-width:821px){#left{max-height:calc(100vh - var(--bar,62px) - var(--bb,110px) - 40px)}}
@media (max-width:820px){
  .bbar{left:0;right:0;bottom:0;border-radius:12px 12px 0 0;max-height:34vh;overflow:auto}
  #left{bottom:calc(var(--bb,110px) + 4px);top:auto;max-height:34vh}
  .legend{left:8px;right:8px;top:8px;bottom:auto;width:auto;max-width:none}
}
</style>
</head>'''
rep('</style>\n</head>', css)
# bottom-bar pills: group captions inline
# ---- layers: short names, ring tab without the tax-break option
rep('const L = Object.fromEntries(LAYERS.map(l=>[l.id,l]));',
    'const SHORT={asthma:"Asthma ER visits",income:"Income",poverty:"Poverty",renter:"Renters",pre1960:"Built before 1960",uninsured:"Uninsured",nonocc:"May not be owner-occupied",ho:"Homeowner tax break",inring:"Parcels in ring"};\nLAYERS.forEach(l=>{l.short=SHORT[l.id];});\nconst L = Object.fromEntries(LAYERS.map(l=>[l.id,l]));')
rep('layers:["income","poverty","renter","pre1960","uninsured","nonocc","ho"]', 'layers:["income","poverty","renter","pre1960","uninsured","nonocc"]')
rep('<span>${l.label}</span>`;\n      box.appendChild(lab);', '<span>${l.short}</span>`;\n      box.appendChild(lab);')
# ---- ring tab: no Labels/Refineries checkboxes; labels and refineries always on there
rep('  applyTabText(t);\n', '''  applyTabText(t);
  $("togs").hidden=(t==="ring");
  if(t==="ring"){ S.labels=true; $("lblChk").checked=true; const rc=$("refChk"); if(rc&&!rc.checked){ rc.checked=true; rc.dispatchEvent(new Event("change")); } }
''')
# ---- fit(): left column + bottom bar
rep('  const pc=$("panelCard");\n  const padL=mob?8:($("left").offsetWidth+28);\n  const padR=mob?8:(pc.hidden?(S.tab==="rich"?(W<=1100?330:372)+28:20):pc.offsetWidth+28);\n',
    '  const pc=$("panelCard"); const _bb=$("bottombar"), _lg=$("legend"); const bbh=_bb.offsetHeight, lgh=mob?0:_lg.offsetHeight;\n  document.documentElement.style.setProperty("--bb",bbh+"px");\n  const padL=mob?8:($("left").offsetWidth+28);\n  const padR=mob?8:20;\n')
rep('  pc.style.top=(tb.bottom+(mob?8:10))+"px"; pc.style.maxHeight=mob?"":("calc(100vh - "+(tb.bottom+24)+"px)");\n',
    '  { const avail=(mob?Math.round(H*0.34):(H-(tb.bottom+12)-bbh-40)); const tc=$("left").firstElementChild.offsetHeight; document.documentElement.style.setProperty("--pmax",Math.max(160,avail-tc-12)+"px"); }\n')
rep('  const padB=mob?Math.round(H*0.40)+16:($("legend").offsetHeight+30);', '  const padB=mob?Math.round(H*0.34)+bbh+16:(Math.max(bbh,lgh)+30);')
# ---- legend (range key from the simple map)
sub(r'function renderLegend\(\)\{.*?\n\}\n', '''function renderLegend(){
  const l=L[S.layer], c=classesFor(l);
  const per=S.layer==="asthma"?` · ${PERIODS.find(x=>x[0]===S.period)[1]}`:"";
  const f=l.id==="income"?(v=>fInc(v)):(l.id==="asthma"?(v=>v.toFixed(1)):(v=>v.toFixed(1)+"%"));
  let h=`<p class="legtitle">${l.short}${per}</p><p class="legsub">${l.unit}</p>`;
  h+=`<div class="legbar" role="img" aria-label="Color scale from lowest to highest, in ${c.k} classes">`+c.pal.map(p=>`<i style="background:${p}"></i>`).join("")+`</div>`;
  h+=`<div class="legends"><span><b>${f(c.edges[0])}</b><small>lowest</small></span><span><b>${f(c.edges[c.k])}</b><small>highest</small></span></div>`;
  h+=`<div class="swatches" style="margin-top:2px"><span class="sw"><i class="nodata"></i>No data</span><span class="sw"><i class="ringkey"></i>3-mile circle</span><span class="sw"><i class="sitekey"></i>Refinery parcels</span></div>`;
  $("legend").innerHTML=h;
}
''')
# ---- ZIP box: this ZIP vs inside vs outside the ring, no disclaimer
sub(r'  h\+=`<h3>Who lives here \(survey estimates, 2020–2024\)</h3>.*?  return h;\n\}\n\nfunction cmpRow',
r'''  const c=D.ring_cmp;
  const zr=(name,id,zv,io)=>`<tr class="${S.layer===id?"active":""}"><td>${name}</td><td>${zv}</td><td>${io[0]}</td><td>${io[1]}</td></tr>`;
  const P=v=>v.toFixed(1)+"%", I=v=>"$"+n0(v);
  h+=`<h3>Who lives here (survey, 2020–2024)</h3><table class="cmp zcmp"><thead><tr><th scope="col">Measure</th><th scope="col">This ZIP area</th><th scope="col">Inside ring</th><th scope="col">Outside ring</th></tr></thead><tbody>`+
    zr("Median household income","income",est(d.income,fInc,mInc),[I(c.income[0]),I(c.income[1])])+
    zr("People below poverty level","poverty",est(d.poverty,fPct,mPct),[P(c.poverty[0]),P(c.poverty[1])])+
    zr("Homes that are rented","renter",est(d.renter,fPct,mPct),[P(c.renter[0]),P(c.renter[1])])+
    zr("Homes built before 1960","pre1960",est(d.pre1960,fPct,mPct),[P(c.pre1960[0]),P(c.pre1960[1])])+
    zr("People without health insurance","uninsured",est(d.uninsured,fPct,mPct),[P(c.uninsured[0]),P(c.uninsured[1])])+`</tbody></table>`;
  h+=`<h3>Who owns (2026 Assessor roll)</h3>`;
  if(d.parcel){
    h+=`<table class="cmp zcmp"><thead><tr><th scope="col">Single-family and townhouse parcels</th><th scope="col">This ZIP area</th><th scope="col">Inside ring</th><th scope="col">Outside ring</th></tr></thead><tbody>`+
      zr("May not be owner-occupied","nonocc",P(d.parcel.sf_nonocc_pct),[P(c.sf_nonocc[0]),P(c.sf_nonocc[1])])+
      zr("Claim homeowner tax break","ho",P(d.parcel.sf_ho_pct),[P(c.sf_ho[0]),P(c.sf_ho[1])])+`</tbody></table>`;
    h+=`<dl class="kv">`+
      row("Single-family and townhouse parcels in this ZIP area",n0(d.parcel.sf_parcels),"__")+
      row("Residential parcels inside the ring",d.parcel.pct_in_ring.toFixed(1)+"%","inring")+`</dl>`;
  } else h+=`<p class="na">Not computed for this ZIP area. Ownership results cover ZIP areas with at least 200 residential parcels.</p>`;
  h+=`<p class="small">Survey figures: "inside" is the 25 Census tracts with at least half their housing units inside the ring; "outside" is the 214 tracts with under 10% inside. Ownership figures: parcels inside the ring versus all other residential parcels in Contra Costa County. Asthma rates are not compared between inside and outside, because averaging ZIP rates would ignore population size.</p>`;
  return h;
}

function cmpRow''')
rep('  } else if(["nonocc","ho","inring"].includes(id)){', '  } else if(["nonocc","ho","inring"].includes(id)){')
open(B + "/page_template_countywide_v3.html", "w", encoding="utf-8").write(t)
print("ok", len(t))
