"""Adds the purple other-refinery-owner parcels (Rodeo, two Martinez sites) to the detailed map.
Inputs : output/map_build_countywide/index_refineries_v3.html (from 09_map_make_refineries.py),
         output/other_refinery_parcels_contra_costa.geojson (from 10_other_refinery_parcels.py)
Output : output/map_build_countywide/index_refineries_v4.html
Display only: the parcels are drawn for location; the ring and every comparison are unchanged.
Run    : python3 -I scripts/10_map_add_other_parcels.py   (from the project folder)"""
import os,json
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D="output/map_build_countywide/"
s=open(D+"index_refineries_v3.html",encoding="utf8").read()
def rep(a,b):
    global s
    assert s.count(a)==1,("anchor",a[:60],s.count(a))
    s=s.replace(a,b,1)
g=json.load(open("output/other_refinery_parcels_contra_costa.geojson"))
polys=[]
for f in g["features"]:
    if not f["properties"].get("heavy_industrial"): continue   # use code 54 only
    gm=f["geometry"]
    polys+= [gm["coordinates"]] if gm["type"]=="Polygon" else gm["coordinates"]
arr="["+",".join(json.dumps(p,separators=(",",":")) for p in polys)+"]"
rep('.sw i.sitekey{background:#cf112c}','.sw i.sitekey{background:#cf112c}\n.site.other{fill:#6a2c91}\n.sw i.otherkey{background:#6a2c91}')
rep('mk("ringhalo",rd);mk("ring",rd);mk("site",sd);','mk("ringhalo",rd);mk("ring",rd);mk("site",sd);\n  '+arr+'.forEach(c=>mk("site other",geomD({type:"Polygon",coordinates:c})));')
rep('<span class="sw"><i class="sitekey"></i>Refinery parcels</span></div>`;','<span class="sw"><i class="sitekey"></i>Refinery parcels</span><span class="sw"><i class="otherkey"></i>Other refinery-owner industrial parcels (not used)</span></div>`;')
LI='''<li>Purple areas near Rodeo and Martinez are heavy-industrial parcels (use code 54) that the 2026 secured roll lists under Phillips 66 or related names, Martinez Refining Co. and Tesoro. They are shown for location only and are not part of the ring or any comparison. A colored parcel does not mean the site refines crude oil today. Valero Benicia parcels are not shown.</li>'''
rep('        <li>Chevron parcels in Assessor parcel books 405 and 408','        '+LI+'\n        <li>Chevron parcels in Assessor parcel books 405 and 408')
open(D+"index_refineries_v4.html","w",encoding="utf8").write(s)
print("ok",len(s),len(polys),"polygons")
