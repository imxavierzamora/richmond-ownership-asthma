"""Rebuild the two boundary files the map reads, and compare them with the saved files.

Input  : output/rings_miles_3310.gpkg (layers main_ring3mi, main_boundary; EPSG:3310), made by 03b
Output : output/rebuilt_boundaries/*.geojson (longitude/latitude, 5 decimals)
Needs  : pyproj, shapely.  Run from the project folder.
Note   : added Dec. 14, 2026. The saved files the map uses, output/ring3mi_wgs84.geojson and
         output/chevron_main_boundary_wgs84.geojson, were exported by hand from QGIS (see
         analysis_log.md). This script does not overwrite them. Its copies can differ by
         0.00001 degree (about 1 meter) at points that fall on a rounding boundary.
"""
import json, os, sqlite3
from pyproj import Transformer
from shapely import wkb
from shapely.geometry import mapping

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.makedirs("output/rebuilt_boundaries", exist_ok=True)
to_wgs84 = Transformer.from_crs(3310, 4326, always_xy=True)

def geometry(blob):
    # GeoPackage geometry: 8-byte header, optional envelope, then standard WKB
    env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
    return wkb.loads(bytes(blob[8 + env:]))

def rnd(c):
    if isinstance(c[0], (int, float)):
        lon, lat = to_wgs84.transform(c[0], c[1])
        return [round(lon, 5), round(lat, 5)]
    return [rnd(i) for i in c]

def points(c):
    return [c] if isinstance(c[0], (int, float)) else [p for i in c for p in points(i)]

db = sqlite3.connect("output/rings_miles_3310.gpkg")
for layer, name in (("main_ring3mi", "ring3mi_wgs84"), ("main_boundary", "chevron_main_boundary_wgs84")):
    cur = db.execute("select * from %s" % layer)
    cols = [d[0] for d in cur.description]
    features = []
    for row in cur:
        rec = dict(zip(cols, row))
        g = mapping(geometry(rec.pop("geom")))
        features.append({"type": "Feature", "properties": rec,
                         "geometry": {"type": g["type"], "coordinates": rnd(g["coordinates"])}})
    with open("output/rebuilt_boundaries/%s.geojson" % name, "w") as fh:
        json.dump({"type": "FeatureCollection", "name": name, "features": features}, fh)
    with open("output/%s.geojson" % name) as fh:
        saved = json.load(fh)["features"]
    a = [p for f in features for p in points(f["geometry"]["coordinates"])]
    b = [p for f in saved for p in points(f["geometry"]["coordinates"])]
    diff = [max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(a, b) if x != y]
    print("%s: %d points, saved file %d, %d differ, largest %.5f degree"
          % (name, len(a), len(b), len(diff), max(diff, default=0)))
db.close()
