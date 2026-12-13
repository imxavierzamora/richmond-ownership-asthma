"""Build output/map_build_countywide/water.json (water areas for map display) from U.S. Census Bureau 2024 TIGER/Line Area Water.
Inputs : raw/water/tl_2024_<county>_areawater.zip for 06013, 06095, 06067, 06077
         (https://www2.census.gov/geo/tiger/TIGER2024/AREAWATER/tl_2024_<county>_areawater.zip, retrieved Dec. 13, 2026)
Needs  : pyshp, shapely.   Run: python3 -I scripts/09_map_build_water.py   (from the project folder)"""
import os, glob, json
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shapefile
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
parts = [shape(x.shape.__geo_interface__).buffer(0)
         for z in sorted(glob.glob("raw/water/*.zip"))
         for x in shapefile.Reader(z).iterShapeRecords()
         if x.record["MTFCC"] in ("H2051", "H2053", "H3010") and x.record["AWATER"] >= 4e5]
w = unary_union(parts).buffer(0.00008).buffer(-0.00008).simplify(0.00015)
w = unary_union([p for p in getattr(w, "geoms", [w]) if p.area > 2e-6])
g = mapping(w)
rnd = lambda c: [rnd(i) for i in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 4), round(c[1], 4)]
open("output/map_build_countywide/water.json", "w").write(json.dumps({"type": g["type"], "coordinates": rnd(g["coordinates"])}, separators=(",", ":")))
