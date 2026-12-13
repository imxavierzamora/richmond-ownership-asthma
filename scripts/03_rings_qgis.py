# 03_rings_qgis.py  -- run inside the QGIS Python console (PyQGIS 3.44)
# Purpose: build the refinery boundary and 5 km / 10 km rings, and flag which parcels fall in each ring.
# Inputs : Chevron_Richmond_owned_parcels.geojson (69 parcels), raw/Parcels_Public_November2026/Parcels_Public.shp
# Outputs: output/rings_3310.gpkg (boundary, ring5km, ring10km), output/ring_membership_main.csv, output/ring_membership_check.csv
# CRS    : rings built in EPSG:3310 (NAD83 / California Albers, meters). Parcel shapefile is EPSG:2227 (US survey feet).
# Rules  : MAIN boundary = Chevron parcels with USE_CODE 54 (heavy industrial). CHECK boundary = all file parcels except APN 561-090-003 (state-owned).
#          Parcel position = centroid of parcel (all polygons sharing an APN are unioned first). "any overlap" flag also recorded.
import os, csv, time
from qgis.core import (QgsVectorLayer, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject,
                       QgsGeometry, QgsFeature, QgsFields, QgsField, QgsVectorFileWriter, QgsWkbTypes, QgsRectangle)
from qgis.PyQt.QtCore import QVariant

import os
try:
    # project folder = the folder above scripts/
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    # QGIS Python console has no __file__: run from the project folder, or set ROOT here
    ROOT = os.getcwd()
GEOJSON = os.path.join(ROOT, "Chevron_Richmond_owned_parcels.geojson")
SHP = os.path.join(ROOT, "raw/Parcels_Public_November2026/Parcels_Public.shp")
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
crs3310 = QgsCoordinateReferenceSystem("EPSG:3310")
crs4326 = QgsCoordinateReferenceSystem("EPSG:4326")
crs2227 = QgsCoordinateReferenceSystem("EPSG:2227")
ctx = QgsProject.instance().transformContext()
to3310_from4326 = QgsCoordinateTransform(crs4326, crs3310, ctx)
to3310_from2227 = QgsCoordinateTransform(crs2227, crs3310, ctx)
to2227_from3310 = QgsCoordinateTransform(crs3310, crs2227, ctx)

chev = QgsVectorLayer(GEOJSON, "chevron_parcels", "ogr")
assert chev.isValid(), "geojson did not load"
main_geoms, check_geoms, n_main, n_check = [], [], 0, 0
for f in chev.getFeatures():
    g = QgsGeometry(f.geometry()); g.transform(to3310_from4326)
    g = g.makeValid()
    apn = f["parcel_dashes"]; use = int(f["USE_CODE"]) if f["USE_CODE"] is not None else None
    if use == 54: main_geoms.append(g); n_main += 1
    if apn != "561-090-003": check_geoms.append(g); n_check += 1

def build(geoms):
    u = QgsGeometry.unaryUnion(geoms)
    return u, u.buffer(5000, 36), u.buffer(10000, 36)

res = {}
res["main"] = build(main_geoms); res["check"] = build(check_geoms)
print("boundary parcels: main", n_main, "check", n_check, "| %.1fs" % (time.time() - t0))

# write rings gpkg (main + check)
gpkg = os.path.join(OUT, "rings_3310.gpkg")
if os.path.exists(gpkg): os.remove(gpkg)
first = True
for scen in ("main", "check"):
    b, r5, r10 = res[scen]
    for name, geom in (("boundary", b), ("ring5km", r5), ("ring10km", r10)):
        lyr = "%s_%s" % (scen, name)
        mem = QgsVectorLayer("MultiPolygon?crs=EPSG:3310&field=scenario:string&field=name:string", lyr, "memory")
        feat = QgsFeature(mem.fields()); feat.setGeometry(geom); feat.setAttributes([scen, name])
        mem.dataProvider().addFeatures([feat])
        opts = QgsVectorFileWriter.SaveVectorOptions(); opts.driverName = "GPKG"; opts.layerName = lyr
        opts.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile if first else QgsVectorFileWriter.CreateOrOverwriteLayer
        err = QgsVectorFileWriter.writeAsVectorFormatV3(mem, gpkg, ctx, opts); first = False
        assert err[0] == QgsVectorFileWriter.NoError, err

# parcels: only read the 11 km bounding box (in 2227) to keep memory small
bbox3310 = res["check"][2].boundingBox(); bbox3310.grow(1500)
bbox2227 = to2227_from3310.transformBoundingBox(bbox3310)
shp = QgsVectorLayer(SHP, "parcels", "ogr"); assert shp.isValid(), "shapefile did not load"
from qgis.core import QgsFeatureRequest
req = QgsFeatureRequest().setFilterRect(bbox2227)
by_apn = {}
n_read = 0
for f in shp.getFeatures(req):
    n_read += 1
    apn = (f["APN"] or "").strip()
    g = QgsGeometry(f.geometry()); g.transform(to3310_from2227)
    by_apn.setdefault(apn, []).append(g)
print("polygons read in bbox:", n_read, "| unique APNs:", len(by_apn), "| %.1fs" % (time.time() - t0))

prep = {}
for scen in ("main", "check"):
    b, r5, r10 = res[scen]
    prep[scen] = (b, r5, r10)
for scen, fname in (("main", "ring_membership_main.csv"), ("check", "ring_membership_check.csv")):
    b, r5, r10 = prep[scen]
    rows = []
    for apn, geoms in by_apn.items():
        g = QgsGeometry.unaryUnion(geoms) if len(geoms) > 1 else geoms[0]
        if g.isNull(): continue
        if not g.isGeosValid(): g = g.makeValid()
        c = g.centroid()
        # centroid can fall outside odd shapes; use point on surface for the in/out test as a second flag
        c_in5 = r5.contains(c); c_in10 = r10.contains(c)
        any5 = r5.intersects(g); any10 = r10.intersects(g)
        if not (any10): continue
        dist = b.distance(c)
        rows.append([apn, round(dist, 1), int(c_in5), int(c_in10), int(any5), int(any10), len(geoms), round(g.area(), 1)])
    with open(os.path.join(OUT, fname), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["APN9", "dist_centroid_to_boundary_m", "centroid_in_5km", "centroid_in_10km", "any_overlap_5km", "any_overlap_10km", "n_polygons", "area_m2"])
        w.writerows(rows)
    print(scen, "rows:", len(rows), "centroid in 5km:", sum(r[2] for r in rows), "in 10km:", sum(r[3] for r in rows),
          "any5:", sum(r[4] for r in rows), "any10:", sum(r[5] for r in rows), "| %.1fs" % (time.time() - t0))

# add rings to the open QGIS project for viewing
proj = QgsProject.instance()
for scen in ("main",):
    for name in ("boundary", "ring5km", "ring10km"):
        lyr = QgsVectorLayer("%s|layername=%s_%s" % (gpkg, scen, name), "%s_%s" % (scen, name), "ogr")
        if lyr.isValid(): proj.addMapLayer(lyr)
print("done in %.1fs" % (time.time() - t0))
