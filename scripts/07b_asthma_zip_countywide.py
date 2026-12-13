# 07b_asthma_zip_countywide.py -- Stage 4d (countywide version of 07_asthma_zip.py; same rules, countywide parcel attributes): join CDPH child asthma ED rates (by ZIP) to ring exposure and owner-type results (by situs ZIP).
# Run: python3 scripts/07_asthma_zip.py     Outputs: output/asthma_zip_table_countywide.csv (asthma_zip_by_year.csv is unchanged) (aggregates only)
# ZIP assignment uses each parcel's SITUS ZIP (county layer / roll), which is the postal ZIP the CDPH data is based on; no ZCTA crosswalk is needed here.
import pandas as pd, re, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ROLL = next(p for p in ("2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt", "raw/2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt") if os.path.exists(p))
roll = pd.read_csv(ROLL, sep="\t", dtype=str, encoding="latin-1", keep_default_na=False)
for c in roll.columns: roll[c] = roll[c].str.strip()
roll["APN9"] = roll["APN"].str.replace(r"\D", "", regex=True).str[:9]
att = pd.read_csv(glob.glob("raw/CC_parcel_attributes_countywide_20261213.csv")[0], dtype=str, keep_default_na=False)
att["APN9"] = att["parcel_dashes"].str.replace(r"\D", "", regex=True).str[:9]
att = att[~att["APN9"].duplicated(keep=False)]
rm = pd.read_csv("output/ring_membership_miles_main.csv", dtype={"APN9": str})[["APN9", "centroid_in_3mi"]]
df = att.merge(roll, on="APN9", how="inner").merge(rm, on="APN9", how="left")
df["centroid_in_3mi"] = df["centroid_in_3mi"].fillna(0).astype(int)
df["use"] = pd.to_numeric(df["USE_CODE"], errors="coerce")
USE = {**{u: "single_family_townhouse" for u in (11, 12, 13, 14, 16, 19)}, **{u: "small_multi_2_4" for u in (21, 22, 23, 24)}, **{u: "apartments_5plus" for u in (25, 26, 27, 28)}, 88: "manufactured_home"}
df["use_group"] = df["use"].map(USE)
df = df[df["use_group"].notna() & (df["Tax Code"] == "")]
nm = df["Prime Owner Name"].str.upper(); df = df[~nm.str.contains("CHEVRON|STANDARD OIL")].copy(); nm = df["Prime Owner Name"].str.upper()
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", "", s.upper())).strip()
sit = (df["Situs Street NBR"] + " " + df["Situs Street Name"] + " " + df["Situs Street Suffix"]).map(norm)
mail = (df["Notif Street NBR"] + " " + df["Notif Street Name"] + " " + df["Notif Street Suffix"]).map(norm)
df["addr_match"] = (sit == mail) & (sit != "") & (df["Situs ZIP"].str[:5] == df["Notif ZIP"].str[:5])
df["po_box"] = (df["Notif Street Name"].str.upper().str.contains(r"PO BOX|P O BOX|POST OFFICE BOX", regex=True) | df["Notif Street NBR"].str.upper().str.contains("BOX"))
df["ho"] = (df["Exemption Code 1"] == "HO") | (df["Exemption Code 2"] == "HO")
ENT = r"\b(?:LLC|INC|CORP|LP|LLP|LTD|COMPANY|PARTNERS|HOLDINGS|PROPERTIES|INVESTMENTS)\b"
ent = nm.str.contains(ENT, regex=True); trust = ~ent & nm.str.contains(r"\bTRE\b|\bTRUST\b", regex=True); ind = ~ent & ~trust
df["nonocc"] = ent | (trust & ~(df.ho | df.addr_match)) | (ind & ~df.ho & ~df.po_box & ~df.addr_match)
df["zip"] = df["Situs ZIP"].str[:5]
# ZIP-level parcel summary
g = df.groupby("zip")
z = pd.DataFrame({"res_parcels": g.size(), "res_parcels_in_3mi": g["centroid_in_3mi"].sum()})
z["pct_res_parcels_in_3mi"] = (100 * z.res_parcels_in_3mi / z.res_parcels).round(1)
sf = df[df.use_group == "single_family_townhouse"].groupby("zip")
z["sf_parcels"] = sf.size(); z["sf_nonocc_looking_pct"] = (100 * sf["nonocc"].mean()).round(1); z["sf_homeowner_exemption_pct"] = (100 * sf["ho"].mean()).round(1)
# CDPH child asthma ED rates
ax = [p for p in glob.glob("asthma-ed-visit-rates*") + glob.glob("raw/asthma-ed-visit-rates*")][0]
a = pd.read_excel(ax, dtype=str, engine="xlrd")
a.columns = ["Year", "Zip", "visits", "rate", "age_group", "county"]
a = a[(a.age_group == "Child") & (a.county == "Contra Costa") & a.Year.astype(int).between(2013, 2022)].copy()
a["Year"] = a.Year.astype(int); a["visits"] = pd.to_numeric(a.visits); a["rate"] = pd.to_numeric(a.rate)
def period(y): return "2013-2015" if y <= 2015 else ("2016-2019" if y <= 2019 else "2020-2022")
a["period"] = a.Year.map(period)
pm = a.pivot_table(index="Zip", columns="period", values="rate", aggfunc="mean").round(1)
pn = a.pivot_table(index="Zip", columns="period", values="rate", aggfunc="count")
pm.columns = ["rate_mean_" + c for c in pm.columns]
for c in pn.columns: pm["n_years_" + c] = pn[c]
out = z.join(pm, how="left")
out = out[out.res_parcels >= 200]                      # drop ZIPs with only a sliver of the extract
out = out.sort_values("pct_res_parcels_in_3mi", ascending=False)
out.to_csv("output/asthma_zip_table_countywide.csv")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(out.to_string())
# simple rank correlations across ZIPs with rates (descriptive; small n)
from itertools import combinations
def spearman(x, y):
    d = pd.concat([x, y], axis=1).dropna(); return (round(d.corr(method="spearman").iloc[0, 1], 2), len(d)) if len(d) > 2 else (None, len(d))
for col in ("rate_mean_2013-2015", "rate_mean_2016-2019", "rate_mean_2020-2022"):
    if col in out:
        print(col, "| Spearman vs pct parcels in ring:", spearman(out.pct_res_parcels_in_3mi, out[col]), "| vs SF non-occ share:", spearman(out.sf_nonocc_looking_pct, out[col]))
print("ZIPs in the Contra Costa child file but absent from the parcel extract (>=200 res parcels):", sorted(set(a.Zip) - set(out.index)))
