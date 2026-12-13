"""Build the embedded data blob for the interactive map page.

Inputs: aggregated CSV/GeoJSON files from the Own vs Rent output folder (no owner names, no addresses).
Output: data.json (read by build_page.py).
Run: python3 -I prep_data.py <input_dir> <out_json>
"""
import json, math, sys
import numpy as np
import pandas as pd

src, out = sys.argv[1], sys.argv[2]  # argv[3] = simplified California counties GeoJSON (land context only)


def rd(name, **kw):
    return pd.read_csv(f"{src}/{name}", **kw)


def clean(v, nd=3):
    if v is None:
        return None
    try:
        if isinstance(v, float) and math.isnan(v):
            return None
    except Exception:
        pass
    if isinstance(v, (int,)) or (hasattr(v, "item") and not isinstance(v, float)):
        return v.item() if hasattr(v, "item") else v
    return round(float(v), nd)


def prop_moe(a, ma, b, mb):
    """Census ACS proportion MOE (90%): sqrt(ma^2 - p^2 mb^2)/b, ratio formula if radicand < 0. Returns percentage points."""
    if any(pd.isna(x) for x in (a, ma, b, mb)) or b == 0:
        return None
    p = a / b
    rad = ma ** 2 - (p ** 2) * mb ** 2
    if rad < 0:
        rad = ma ** 2 + (p ** 2) * mb ** 2
    return 100 * math.sqrt(rad) / b


# ---- ACS by ZCTA
acs = rd("acs_context_zcta_2024.csv")
acs["GEOID"] = acs["GEOID"].astype(str)
zips = {}
for _, r in acs.iterrows():
    z = r["GEOID"]
    d = {}
    inc = r["med_incomeE"]
    d["income"] = {"est": clean(inc, 0), "moe": clean(r["med_incomeM"], 0), "topcoded": bool(inc == 250001)}
    num_pre = r["yb_1950sE"] + r["yb_1940sE"] + r["yb_1939E"]
    m_pre = math.sqrt(r["yb_1950sM"] ** 2 + r["yb_1940sM"] ** 2 + r["yb_1939M"] ** 2)
    specs = {
        "poverty": (r["pov_belowE"], r["pov_belowM"], r["pov_totalE"], r["pov_totalM"], r["poverty_pct"]),
        "renter": (r["ten_renterE"], r["ten_renterM"], r["ten_totalE"], r["ten_totalM"], r["renter_pct"]),
        "pre1960": (num_pre, m_pre, r["yb_totalE"], r["yb_totalM"], r["pre1960_pct"]),
        "uninsured": (r["unins_nE"], r["unins_nM"], r["unins_totalE"], r["unins_totalM"], r["uninsured_pct"]),
    }
    for k, (a, ma, b, mb, pct) in specs.items():
        calc = 100 * a / b if b else None
        # consistency check against the R script's own percentage
        assert calc is None or abs(calc - pct) < 0.01, (z, k, calc, pct)
        d[k] = {"est": clean(pct, 5), "moe": clean(prop_moe(a, ma, b, mb), 4)}
    zips[z] = d

# ---- asthma
by = rd("asthma_zip_by_year.csv")
by["Zip"] = by["Zip"].astype(int).astype(str)
tab = rd("asthma_zip_table_countywide.csv")
tab["zip"] = tab["zip"].astype(int).astype(str)
periods = ["2013-2015", "2016-2019", "2020-2022"]
for z, g in by.groupby("Zip"):
    if z not in zips:
        raise SystemExit(f"asthma ZIP {z} has no ZCTA shape")
    ann = [{"y": int(r.Year), "rate": clean(r.rate, 1), "visits": int(r.visits)} for r in g.sort_values("Year").itertuples()]
    zips[z]["asthma_annual"] = ann
    # period means recomputed from annual rows (cross-check with the table from script 07)
    pm = {}
    for p in periods:
        y0, y1 = map(int, p.split("-"))
        rows = g[(g.Year >= y0) & (g.Year <= y1)]
        pm[p] = {"rate": clean(float(np.round(rows.rate.mean(), 1)), 1) if len(rows) else None, "n": int(len(rows))}
    zips[z]["asthma"] = pm
    t = tab[tab.zip == z]
    if len(t):
        for p in periods:
            tv = t.iloc[0][f"rate_mean_{p}"]
            mv = pm[p]["rate"]
            assert (pd.isna(tv) and mv is None) or abs(tv - mv) < 0.001, (z, p, tv, mv)

# ---- parcel-based (ZIP of the property address)
parcel_zips_without_shape = []
for _, r in tab.iterrows():
    z = r["zip"]
    if z not in zips:
        parcel_zips_without_shape.append(z)
        continue
    zips[z]["parcel"] = {
        "res_parcels": int(r["res_parcels"]),
        "pct_in_ring": clean(r["pct_res_parcels_in_3mi"], 1),
        "sf_parcels": int(r["sf_parcels"]),
        "sf_nonocc_pct": clean(r["sf_nonocc_looking_pct"], 1),
        "sf_ho_pct": clean(r["sf_homeowner_exemption_pct"], 1),
    }

# ---- ring comparison values
ctx = rd("acs_context_ring_summary.csv")
ten = rd("acs_tenure_ring_summary.csv")
own = rd("owner_type_summary_3mi_countywide.csv")


def nonocc(group):
    g = own[(own.group == group) & (own.use_group == "single_family_townhouse")]
    n = g.group_total_parcels.iloc[0]
    k = g[g.owner_category.isin(["entity", "individual_absentee", "trust_not_owner_occupied_looking"])].parcels.sum()
    return round(100 * k / n, 1), int(n)


ring_nonocc, ring_n = nonocc("ring_3mi")
out_nonocc, out_n = nonocc("outside_3mi_countywide")
c = ctx.set_index("group")
rk = "tracts with 50%+ of housing units in 3-mile ring"
ok = "tracts with under 10% of housing units in ring"
ak = "all Contra Costa tracts"
tt = ten.set_index("group")
ring_cmp = {
    "income": [round(c.loc[k, "median_income_weighted_median_of_tracts"]) for k in (rk, ok, ak)],
    "poverty": [round(c.loc[k, "poverty_pct"], 1) for k in (rk, ok, ak)],
    "pre1960": [round(c.loc[k, "pre1960_pct"], 1) for k in (rk, ok, ak)],
    "uninsured": [round(c.loc[k, "uninsured_pct"], 1) for k in (rk, ok, ak)],
    "renter": [round(100 * tt.loc[k, "renter_share"], 1) for k in tt.index if k[0] in "CDE"],
    "renter_moe": [2.0, 0.6, 0.6],  # from analysis_log.md Stage 5 (computed in script 06)
    "sf_nonocc": [ring_nonocc, out_nonocc],
    "sf_nonocc_n": [ring_n, out_n],
    "sf_ho": [41.9, 49.4],  # countywide run (script 04b): HO share, all owner types, single-family/townhouse, ring vs. rest of county
}

# ---- geometry
def rnd(obj, nd=4):
    if isinstance(obj, list):
        return [rnd(x, nd) for x in obj]
    return round(obj, nd)


def slim(path, keep=None):
    gj = json.load(open(path))
    feats = []
    for f in gj["features"]:
        props = {k: f["properties"][k] for k in (keep or [])}
        feats.append({"type": "Feature", "properties": props,
                      "geometry": {"type": f["geometry"]["type"], "coordinates": rnd(f["geometry"]["coordinates"])}})
    return {"type": "FeatureCollection", "features": feats}


def land(path):
    gj = json.load(open(path))
    B = (-123.3, -120.9, 37.2, 38.7)
    feats = []
    for f in gj["features"]:
        polys = f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]]
        xs = [p[0] for poly in polys for r in poly for p in r]
        ys = [p[1] for poly in polys for r in poly for p in r]
        if max(xs) >= B[0] and min(xs) <= B[1] and max(ys) >= B[2] and min(ys) <= B[3]:
            feats.append({"type": "Feature", "properties": {"name": f["properties"]["name"]},
                          "geometry": {"type": f["geometry"]["type"], "coordinates": rnd(f["geometry"]["coordinates"], 4)}})
    return {"type": "FeatureCollection", "features": feats}


data = {
    "zips": zips,
    "ring_cmp": ring_cmp,
    "geo_zcta": slim(f"{src}/zcta_cc_2020.geojson", ["GEOID"]),
    "geo_ring": slim(f"{src}/ring3mi_wgs84.geojson"),
    "geo_site": slim(f"{src}/chevron_main_boundary_wgs84.geojson"),
    "parcel_zips_without_shape": parcel_zips_without_shape,
    "geo_land": land(sys.argv[3]),
}
json.dump(data, open(out, "w"), separators=(",", ":"))
print("zips", len(zips), "asthma", sum("asthma" in v for v in zips.values()), "parcel", sum("parcel" in v for v in zips.values()))
print("no shape:", parcel_zips_without_shape)
print("ring_cmp", ring_cmp)
