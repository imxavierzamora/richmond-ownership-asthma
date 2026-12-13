"""Add the five Bay Area refineries from the earlier refinery project to the countywide detailed map.
Inputs : output/map_build_countywide/page_template_countywide_v2.html, output/map_build_countywide/data.json,
         raw/Original Asthma Refinery Map Project/asthma-refinery-map/refineries.json (EIA Table 3 capacity by Jan. 1 year, EPA FRS locations)
Output : output/map_build_countywide/index_refineries_v2.html
Run    : python3 -I scripts/09_map_make_refineries.py   (from the project folder)"""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = "output/map_build_countywide"
IDS = ["chevron_richmond", "p66_rodeo", "martinez_shell", "tesoro_martinez", "valero_benicia"]
SHORT = {"chevron_richmond": ("Chevron Richmond", 1), "p66_rodeo": ("Phillips 66 Rodeo", 1), "martinez_shell": ("Martinez (PBF)", -1),
         "tesoro_martinez": ("Martinez (Tesoro)", 1), "valero_benicia": ("Valero Benicia", 1)}
src = json.load(open("raw/Original Asthma Refinery Map Project/asthma-refinery-map/refineries.json"))
refs = []
for x in src:
    if x["id"] not in IDS: continue
    y = x["years"]
    refs.append({"id": x["id"], "name": x["name"], "short": SHORT[x["id"]][0], "side": SHORT[x["id"]][1], "lat": x["lat"], "lon": x["lon"], "addr": x["addr"],
                 "src": x["src"], "cnote": x["cnote"], "focus": x["focus"],
                 "y2013": y.get("2013"), "y2022": y.get("2022"),
                 "notes": sorted({v["note"] for v in y.values() if v.get("note")}),
                 "last": max((int(k) for k, v in y.items() if v and v.get("cap")), default=None)})
assert len(refs) == 5
data = json.load(open(B + "/data.json")); data["refineries"] = refs
t = open(B + "/page_template_countywide_v2.html", encoding="utf-8").read()
def rep(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)
# 1. group + css
rep('<g id="gRing"></g><g id="gLabels"></g>', '<g id="gRing"></g><g id="gLabels"></g><g id="gRefs"></g>')
css = '''.refm{fill:#17212b;fill-opacity:.88;stroke:#fff;stroke-width:1.6px;vector-effect:non-scaling-stroke;cursor:pointer}
.refm.gone{fill:#fff;fill-opacity:.75;stroke:#17212b;stroke-width:1.6px;stroke-dasharray:3 2}
.refld{stroke:#17212b;stroke-width:1.2px;vector-effect:non-scaling-stroke;pointer-events:none}
.refm:focus{outline:none;stroke:#0b5fff;stroke-width:3px}
.reflbl{font:700 var(--lfs,5px)/1 var(--sans);fill:#17212b;dominant-baseline:central;paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-opacity:.9;stroke-linejoin:round;pointer-events:none}
.sw i.refkey{border-radius:50%;background:#17212b;border:1.5px solid #fff;box-shadow:0 0 0 1px #17212b;width:12px;height:12px}
.sw i.refgone{border-radius:50%;background:#fff;border:1.5px dashed #17212b;width:12px;height:12px}
table.refs{border-collapse:collapse;width:100%;font-size:13px;min-width:860px}
table.refs th,table.refs td{padding:6px 9px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
table.refs td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.refs thead th{background:var(--card);box-shadow:0 1px 0 var(--ink);font-size:12px}
</style>'''
i = t.rindex('</style>'); t = t[:i] + css + t[i + len('</style>'):]
# 2. toggle
rep('<label class="chk"><input type="checkbox" id="lblChk" checked> Labels</label>',
    '<label class="chk"><input type="checkbox" id="lblChk" checked> Labels</label>\n      <label class="chk"><input type="checkbox" id="refChk" checked> Refineries</label>')
# 3. JS
js = r'''
/* ---------- refineries (EIA Table 3 capacity, Jan. 1 snapshots; EPA FRS locations) ---------- */
const gF=$("gRefs"); let showRefs=true;
const fmtN=n=>n==null?"":Math.round(n).toLocaleString("en-US");
function refRow(y){ return y?`${y.op}: ${fmtN(y.cap)} barrels per calendar day (${y.st})`:"Not listed"; }
function refTipHTML(r){
  let h=`<div style="white-space:normal"><div class="tt"><b>${r.name}</b></div>`;
  h+=`<div class="tr"><span>Jan. 1, 2022</span><span></span></div><div style="margin:0 0 4px">${r.y2022?refRow(r.y2022):"Not listed by EIA (last listed Jan. 1, "+r.last+")"}</div>`;
  h+=`<div class="tr"><span>Jan. 1, 2013</span><span></span></div><div style="margin:0 0 4px">${refRow(r.y2013)}</div>`;
  if(r.notes.length) h+=`<div style="font-size:12px;opacity:.85">${r.notes.join("; ")}.</div>`;
  h+=`<div style="font-size:12px;opacity:.85;margin-top:4px">Capacity is crude distillation size, not emissions. Location: ${r.src}.</div></div>`;
  return h;
}
function refTipAt(x,y,r){
  tip.innerHTML=refTipHTML(r); tip.classList.add("on");
  const w=tip.offsetWidth,h=tip.offsetHeight; let l=x+16,t=y+16;
  if(l+w>innerWidth-8) l=x-w-16; if(t+h>innerHeight-8) t=y-h-16;
  tip.style.left=Math.max(8,l)+"px";tip.style.top=Math.max(8,t)+"px";
}
/* labels that would sit on ZIP numbers are moved toward open water (offset in screen pixels) and tied to the marker with a line */
const REFOFF={chevron_richmond:[-78,34],p66_rodeo:[-46,-40],valero_benicia:[34,-26]};
function renderRefs(){
  gF.innerHTML=""; if(!showRefs) return;
  const vb=curVB, fs=(S.view==="rich"?11:9)/curScale;
  D.refineries.forEach(r=>{
    const x=X(r.lon),y=Y(r.lat); if(x<vb[0]||x>vb[0]+vb[2]||y<vb[1]||y>vb[1]+vb[3]) return;
    const cap=(r.y2022&&r.y2022.cap)||(r.y2013&&r.y2013.cap)||0, gone=!r.y2022;
    const rad=(4.5+7*Math.sqrt(cap/245271))/curScale;
    const c=document.createElementNS(NS,"circle");
    c.setAttribute("cx",x.toFixed(2));c.setAttribute("cy",y.toFixed(2));c.setAttribute("r",rad.toFixed(2));
    c.setAttribute("class","refm"+(gone?" gone":""));c.setAttribute("tabindex","0");c.setAttribute("role","img");
    c.setAttribute("aria-label",`Refinery: ${r.name}. ${r.y2022?refRow(r.y2022)+" on Jan. 1, 2022":"Not listed by EIA after Jan. 1, "+r.last}.`);
    c.addEventListener("mousemove",e=>refTipAt(e.clientX,e.clientY,r));c.addEventListener("mouseleave",hideTip);
    c.addEventListener("focus",()=>{const b=c.getBoundingClientRect();refTipAt(b.left+b.width/2,b.top+b.height/2,r);});c.addEventListener("blur",hideTip);
    const off=(r.id==="chevron_richmond"&&S.tab==="county")?[14,58]:REFOFF[r.id];
    if(S.labels&&off){
      const ln=document.createElementNS(NS,"line");ln.setAttribute("x1",x.toFixed(2));ln.setAttribute("y1",y.toFixed(2));
      ln.setAttribute("x2",(x+off[0]/curScale).toFixed(2));ln.setAttribute("y2",(y+off[1]/curScale).toFixed(2));ln.setAttribute("class","refld");gF.appendChild(ln);
    }
    gF.appendChild(c);
    if(S.labels){
      const t=document.createElementNS(NS,"text");
      if(off){ t.setAttribute("x",(x+off[0]/curScale+(off[0]<0?-3:3)/curScale).toFixed(2));t.setAttribute("y",(y+off[1]/curScale).toFixed(2)); }
      else { t.setAttribute("x",(x+r.side*(rad+3/curScale)).toFixed(2));t.setAttribute("y",y.toFixed(2)); }
      const anc=off?(off[0]<0?"end":"start"):(r.side>0?"start":"end");
      t.setAttribute("class","reflbl");t.setAttribute("style",`font-size:${fs*0.95}px;text-anchor:${anc}`);t.textContent=r.short+(gone?" (closed)":"");gF.appendChild(t);
    }
  });
}
$("refChk").addEventListener("change",e=>{showRefs=e.target.checked;renderRefs();renderLegend();});
(function buildRefTable(){
  const host=$("refTbl"); if(!host) return;
  let h=`<table class="refs"><thead><tr><th>Refinery</th><th>Operator, Jan. 1, 2022 (or last listed)</th><th>Capacity, 2013</th><th>Capacity, 2022</th><th>Status and notes</th><th>Location source</th></tr></thead><tbody>`;
  D.refineries.forEach(r=>{
    const last=r.y2022||D.refineries.length&&null;
    const opN=r.y2022?r.y2022.op:(r.y2013?r.y2013.op+" (last listed "+r.last+")":"");
    const st=(r.y2022?r.y2022.st:"not listed after "+r.last)+(r.notes.length?". "+r.notes.join("; ")+".":"");
    h+=`<tr><td><b>${r.name}</b><br><span class="small">${r.addr}</span></td><td>${opN}</td><td class="n">${r.y2013?fmtN(r.y2013.cap)+(r.y2013.st!=="operating"?" ("+r.y2013.st+")":""):"-"}</td><td class="n">${r.y2022?fmtN(r.y2022.cap):"-"}</td><td>${st}</td><td>${r.src}${r.cnote?". "+r.cnote:""}</td></tr>`;
  });
  host.innerHTML=h+`</tbody></table>`;
})();
'''
INIT='{ const h0=location.hash.replace("#",""); setTab(TABS[h0]?h0:"ring"); }'
rep(INIT, js + INIT)
# render markers whenever labels re-render (labels are redrawn on every fit/zoom/tab change)
rep('  // map tags\n  const site=D.geo_site.features[0].geometry; const sc=centroidOf(site);\n}', '  // map tags\n  const site=D.geo_site.features[0].geometry; const sc=centroidOf(site);\n  if(typeof renderRefs==="function") renderRefs();\n}')
# legend
rep('<span class="sw"><i class="sitekey"></i>Refinery parcels used for the ring</span></div>`;',
    '<span class="sw"><i class="sitekey"></i>Refinery parcels used for the ring</span></div>`;\n  if(showRefs) h+=`<div class="swatches" style="margin-top:2px"><span class="sw"><i class="refkey"></i>Refinery listed by EIA (circle area grows with capacity)</span><span class="sw"><i class="refgone"></i>Not listed after 2020</span></div>`;')
# notes
rep('''      <h3>Asthma rates</h3>''', '''      <h3>Other refineries on the map</h3>
      <ul>
        <li>Five refineries are shown: Chevron Richmond, Phillips 66 Rodeo, two in Martinez, and Valero Benicia. Capacity is crude oil distillation capacity in barrels per calendar day on Jan. 1 of the year, from the U.S. Energy Information Administration (EIA) Refinery Capacity Report, Table 3. It measures size. It does not measure emissions, output or exposure.</li>
        <li>Some years were read from industry reproductions of the EIA tables, not from EIA directly. The totals matched EIA's California totals when they were checked. The table below uses only the 2013 and 2022 snapshots. Notes about owners, idling and closures (for example California Energy Commission listings) come from the earlier project and have not been re-checked against the original documents.</li>
        <li>Locations are U.S. Environmental Protection Agency Facility Registry Service points. They were checked against Census Geocoder address matches, not against a third source, except Chevron Richmond. EPA's stated accuracy for the Chevron Richmond point is coarse, and the refinery covers about 2,900 acres, so a marker is approximate.</li>
        <li>The ring and the ownership comparison are drawn around Chevron Richmond only. The "outside" groups include ZIP areas near the other refineries, which may differ in ways this map does not measure.</li>
      </ul>
      <div class="tblwrap" id="refTbl" style="max-height:none;margin:8px 0"></div>
      <h3>Asthma rates</h3>''')
rep('    <li>Contra Costa County Assessor, 2026 secured roll (free version)', '    <li>U.S. Energy Information Administration, Refinery Capacity Report, Table 3 (Jan. 1 snapshots, 2013 and 2022 shown); U.S. EPA, Facility Registry Service and ECHO facility points; U.S. Census Bureau Geocoder (location cross-check).</li>\n    <li>Contra Costa County Assessor, 2026 secured roll (free version)')
dj = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
assert t.count('/*DATA*/null') == 1
open(B + "/index_refineries_v2.html", "w", encoding="utf-8").write(t.replace('/*DATA*/null', dj))
print("ok", len(t) + len(dj))
