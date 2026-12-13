# 03b_rings_miles_qgis.py -- run in the QGIS Python console (PyQGIS 3.44)
# Purpose: same method as 03_rings_qgis.py but with 3-mile and 5-mile rings (1 mile = 1,609.344 m exactly).
# Outputs: output/rings_miles_3310.gpkg, output/ring_membership_miles_main.csv, output/ring_membership_miles_check.csv,
#          output/ring_county_coverage.csv (share of each ring's area inside the Contra Costa polygon of counties.geojson; approximate)
import os, csv, time
from qgis.core import (QgsVectorLayer, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject,
                       QgsGeometry, QgsFeature, QgsVectorFileWriter, QgsFeatureRequest)
import os
try:
    # project folder = the folder above scripts/
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    # QGIS Python console has no __file__: run from the project folder, or set ROOT here
    ROOT = os.getcwd()
GEOJSON = os.path.join(ROOT, "Chevron_Richmond_owned_parcels.geojson")
SHP = os.path.join(ROOT, "raw/Parcels_Public_November2026/Parcels_Public.shp")
COUNTIES = os.path.join(ROOT, "raw/reference/counties_CA_cb2020_500k_simplified.geojson")
OUT = os.path.join(ROOT, "output")
MILE = 1609.344
RINGS = {"3mi": 3 * MILE, "5mi": 5 * MILE}
t0 = time.time()
c3310 = QgsCoordinateReferenceSystem("EPSG:3310"); c4326 = QgsCoordinateReferenceSystem("EPSG:4326"); c2227 = QgsCoordinateReferenceSystem("EPSG:2227")
ctx = QgsProject.instance().transformContext()
t_4326 = QgsCoordinateTransform(c4326, c3310, ctx); t_2227 = QgsCoordinateTransform(c2227, c3310, ctx); t_back = QgsCoordinateTransform(c3310, c2227, ctx)
chev = QgsVectorLayer(GEOJSON, "chev", "ogr"); assert chev.isValid()
geoms = {"main": [], "check": []}
for f in chev.getFeatures():
    g = QgsGeometry(f.geometry()); g.transform(t_4326); g = g.makeValid()
    use = int(f["USE_CODE"]) if f["USE_CODE"] is not None else None
    if use == 54: geoms["main"].append(g)
    if f["parcel_dashes"] != "561-090-003": geoms["check"].append(g)
B = {s: QgsGeometry.unaryUnion(v) for s, v in geoms.items()}
R = {s: {k: B[s].buffer(d, 36) for k, d in RINGS.items()} for s in B}

gpkg = os.path.join(OUT, "rings_miles_3310.gpkg")
if os.path.exists(gpkg): os.remove(gpkg)
first = True
for s in B:
    for name, geom in [("boundary", B[s])] + [("ring" + k, R[s][k]) for k in RINGS]:
        mem = QgsVectorLayer("MultiPolygon?crs=EPSG:3310&field=scenario:string&field=name:string", "m", "memory")
        ft = QgsFeature(mem.fields()); ft.setGeometry(geom); ft.setAttributes([s, name]); mem.dataProvider().addFeatures([ft])
        o = QgsVectorFileWriter.SaveVectorOptions(); o.driverName = "GPKG"; o.layerName = "%s_%s" % (s, name)
        o.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile if first else QgsVectorFileWriter.CreateOrOverwriteLayer
        e = QgsVectorFileWriter.writeAsVectorFormatV3(mem, gpkg, ctx, o); first = False; assert e[0] == 0, e

bb = R["check"]["5mi"].boundingBox(); bb.grow(1500)
shp = QgsVectorLayer(SHP, "p", "ogr"); assert shp.isValid()
by = {}
for f in shp.getFeatures(QgsFeatureRequest().setFilterRect(t_back.transformBoundingBox(bb))):
    g = QgsGeometry(f.geometry()); g.transform(t_2227); by.setdefault((f["APN"] or "").strip(), []).append(g)
print("unique APNs read:", len(by), "| %.1fs" % (time.time() - t0))
for s in ("main", "check"):
    rows = []
    for apn, gl in by.items():
        g = QgsGeometry.unaryUnion(gl) if len(gl) > 1 else gl[0]
        if g.isNull(): continue
        if not g.isGeosValid(): g = g.makeValid()
        c = g.centroid()
        flags = []
        for k in RINGS: flags += [int(R[s][k].contains(c)), int(R[s][k].intersects(g))]
        if not flags[3]: continue   # outside the larger ring entirely
        rows.append([apn, round(B[s].distance(c), 1)] + flags + [len(gl), round(g.area(), 1)])
    with open(os.path.join(OUT, "ring_membership_miles_%s.csv" % s), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["APN9", "dist_centroid_to_boundary_m", "centroid_in_3mi", "any_overlap_3mi", "centroid_in_5mi", "any_overlap_5mi", "n_polygons", "area_m2"])
        w.writerows(rows)
    print(s, "rows", len(rows), "centroid in 3mi", sum(r[2] for r in rows), "in 5mi", sum(r[4] for r in rows), "| %.1fs" % (time.time() - t0))

# approximate county coverage of each ring (area share inside the Contra Costa polygon of counties.geojson)
cty = QgsVectorLayer(COUNTIES, "cty", "ogr"); assert cty.isValid()
print("counties fields:", [f.name() for f in cty.fields()])
cc = None
for f in cty.getFeatures():
    vals = [str(f[n]) for n in [x.name() for x in cty.fields()]]
    if any("contra costa" in v.lower() for v in vals):
        g = QgsGeometry(f.geometry()); g.transform(QgsCoordinateTransform(cty.crs() if cty.crs().isValid() else c4326, c3310, ctx)); cc = g; break
rows = []
if cc is not None:
    allr = {"3mi": R["main"]["3mi"], "5mi": R["main"]["5mi"]}
    # 5 km and 10 km rings from the earlier script for comparison
    for k, d in (("5km", 5000.0), ("10km", 10000.0)): allr[k] = B["main"].buffer(d, 36)
    for k, g in allr.items():
        inside = g.intersection(cc).area(); rows.append([k, round(g.area() / 1e6, 2), round(inside / 1e6, 2), round(100 * inside / g.area(), 1)])
    with open(os.path.join(OUT, "ring_county_coverage.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["ring", "ring_area_km2", "area_inside_contra_costa_polygon_km2", "pct_inside"]); w.writerows(rows)
    for r in rows: print(r)
else:
    print("Contra Costa polygon not found in counties.geojson")
print("done %.1fs" % (time.time() - t0))
