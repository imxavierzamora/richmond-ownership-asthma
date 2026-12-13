"""Parcels held by other Contra Costa refinery owners (Rodeo and two Martinez sites).
Inputs : 2026 secured roll; county GIS parcel layer (MapServer/0, queried live)
Output : output/other_refinery_parcels_contra_costa.geojson
Run    : python3 -I scripts/10_other_refinery_parcels.py   (from the project folder; needs internet)"""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import csv,re,json,collections,urllib.request,urllib.parse
roll="2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt"
G={"phillips66_rodeo":r"^(PHILLIPS ?66|CONOCO ?PHILLIPS|TOSCO)","martinez_refining":r"^(MARTINEZ REF|EQUILON|SHELL (OIL|CHEM))","tesoro_golden_eagle":r"^TESORO (REFINING|LOGISTICS)"}
rows=[]
for r in csv.DictReader(open(roll,encoding="latin-1"),delimiter="\t"):
    for k,p in G.items():
        if re.search(p,r["Prime Owner Name"]):
            d=r["APN"].replace("-","")[:9]
            rows.append(dict(ref=k,apn=d,owner=r["Prime Owner Name"],mail=" ".join((r["Notif Street NBR"].strip(),r["Notif Street Name"],r["Notif City State"])),tax=r["Tax Code"],city=r["Situs City Name"]))
B="https://gis.cccounty.us/arcgis/rest/services/CCMAP/Assessment_Parcels_ArcPro/MapServer/0/query"
def q(where):
    data=urllib.parse.urlencode(dict(where=where,outFields="APN,parcel_dashes,S_STR_NM,s_city,ACREAGE,USE_CODE,Description",outSR=4326,f="geojson",maxAllowableOffset=0.00003,geometryPrecision=6)).encode()
    return json.load(urllib.request.urlopen(B,data,timeout=90))["features"]
ap=sorted({r["apn"] for r in rows});F=[]
for i in range(0,len(ap),50): F+=q("APN IN (%s)"%",".join("'%s'"%a for a in ap[i:i+50]))
rows={r["apn"]:r for r in rows}
keep={"phillips66_rodeo":("Phillips 66 Rodeo",{"355","357","358"}),"martinez_refining":("Martinez Refining Co.",{"374","378","380"}),"tesoro_golden_eagle":("Tesoro/Marathon Martinez",{"159"})}
out=[];ex=[]
for f in F:
    p=f["properties"];r=rows[p["APN"]];k=r["ref"]
    if p["APN"][:3] not in keep[k][1] or r["owner"].startswith("MARTINEZ REFUG") or (k=="tesoro_golden_eagle" and "LOGISTICS" in r["owner"]):
        ex.append((k,p["parcel_dashes"],r["owner"],p["ACREAGE"]));continue
    p.update(refinery=keep[k][0],roll_owner=r["owner"],heavy_industrial=p["USE_CODE"]==54);out.append(f)
json.dump({"type":"FeatureCollection","features":out},open("output/other_refinery_parcels_contra_costa.geojson","w"))
for k,(n,_) in keep.items():
    g=[f["properties"] for f in out if f["properties"]["refinery"]==n]
    print(n,len(g),round(sum(x["ACREAGE"] or 0 for x in g)),"| use54",sum(x["heavy_industrial"] for x in g),round(sum(x["ACREAGE"] or 0 for x in g if x["heavy_industrial"])))
print("excluded",len(ex));[print(" ",e) for e in ex]
