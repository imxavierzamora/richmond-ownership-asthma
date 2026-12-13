# 04b_owner_types_countywide.py -- Stage 3c-county (countywide version of 04_owner_types.py; outside group = all other Contra Costa parcels): classify owner types (approved rules in settings.json) and summarize by group.
# Run from the project folder:  python3 scripts/04_owner_types.py
# Inputs : raw/2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt
#          raw/CC_parcel_attributes_within11km_Chevron_Richmond_20261208.csv   (use codes; parcels within 11 km of the Chevron envelope)
#          output/ring_membership_miles_main.csv                               (3-mile / 5-mile ring flags, main boundary)
# Outputs: output/owner_type_summary_3mi_countywide.csv (aggregates only; no names or addresses), output/owner_type_review_names_countywide.csv (organization names for manual review)
import pandas as pd, re, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
ROLL = next(p for p in ("2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt", "raw/2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt") if os.path.exists(p))
roll = pd.read_csv(ROLL, sep="\t", dtype=str, encoding="latin-1", keep_default_na=False)
for c in roll.columns: roll[c] = roll[c].str.strip()
roll["APN9"] = roll["APN"].str.replace(r"\D", "", regex=True).str[:9]
att = pd.read_csv(glob.glob("raw/CC_parcel_attributes_countywide_20261213.csv")[0], dtype=str, keep_default_na=False)
att["APN9"] = att["parcel_dashes"].str.replace(r"\D", "", regex=True).str[:9]
dup_keys = att["APN9"].duplicated(keep=False)
n_dup = int(att.loc[dup_keys, "APN9"].nunique())
att = att[~dup_keys]                                    # drop ambiguous duplicate keys (logged)
ring = pd.read_csv("output/ring_membership_miles_main.csv", dtype={"APN9": str})
df = att.merge(roll, on="APN9", how="inner").merge(ring[["APN9", "centroid_in_3mi", "centroid_in_5mi"]], on="APN9", how="left")
df[["centroid_in_3mi", "centroid_in_5mi"]] = df[["centroid_in_3mi", "centroid_in_5mi"]].fillna(0).astype(int)
df["group"] = df["centroid_in_3mi"].map({1: "ring_3mi", 0: "outside_3mi_countywide"})
df["use"] = pd.to_numeric(df["USE_CODE"], errors="coerce")
USE = {**{u: "single_family_townhouse" for u in (11, 12, 13, 14, 16, 19)}, **{u: "small_multi_2_4" for u in (21, 22, 23, 24)},
       **{u: "apartments_5plus" for u in (25, 26, 27, 28)}, 88: "manufactured_home", 29: "condominium_29"}
df["use_group"] = df["use"].map(USE)
tot_extract = len(df)
df = df[df["use_group"].notna() & (df["Tax Code"] == "")]
nm = df["Prime Owner Name"].str.upper()
chev = nm.str.contains("CHEVRON|STANDARD OIL")
df = df[~chev].copy(); nm = df["Prime Owner Name"].str.upper()
ENT = r"\b(?:LLC|INC|CORP|LP|LLP|LTD|COMPANY|PARTNERS|HOLDINGS|PROPERTIES|INVESTMENTS)\b"
df["is_entity"] = nm.str.contains(ENT, regex=True)
df["is_trust"] = nm.str.contains(r"\bTRE\b|\bTRUST\b", regex=True)
df["entity_trust_overlap"] = df["is_entity"] & df["is_trust"]
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", "", s.upper())).strip()
sit = (df["Situs Street NBR"] + " " + df["Situs Street Name"] + " " + df["Situs Street Suffix"]).map(norm)
mail = (df["Notif Street NBR"] + " " + df["Notif Street Name"] + " " + df["Notif Street Suffix"]).map(norm)
df["addr_match"] = (sit == mail) & (sit != "") & (df["Situs ZIP"].str[:5] == df["Notif ZIP"].str[:5])
df["po_box"] = (df["Notif Street Name"].str.upper().str.contains(r"PO BOX|P O BOX|POST OFFICE BOX", regex=True) |
                df["Notif Street NBR"].str.upper().str.contains("BOX"))
df["ho"] = (df["Exemption Code 1"] == "HO") | (df["Exemption Code 2"] == "HO")
def cat(r):
    if r.is_entity: return "entity"
    if r.is_trust: return "trust_owner_occupied_looking" if (r.ho or r.addr_match) else "trust_not_owner_occupied_looking"
    if r.ho: return "individual_owner_occupant_HO"
    if r.po_box: return "individual_po_box"
    return "individual_unclear_no_HO_address_matches" if r.addr_match else "individual_absentee"
df["owner_cat"] = df.apply(cat, axis=1)
# mailing locale
st = df["Notif City State"].str.upper().str.extract(r"\s([A-Z]{2})\s*$")[0]
mcity = df["Notif City State"].str.upper().str.replace(r"\s+[A-Z]{2}\s*$", "", regex=True).map(norm)
scity = df["s_city"].str.upper().map(norm)
cc_zips = set(roll["Situs ZIP"].str[:5])
df["locale"] = "out_of_state"
df.loc[st == "CA", "locale"] = "elsewhere_in_California"
df.loc[(st == "CA") & df["Notif ZIP"].str[:5].isin(cc_zips), "locale"] = "elsewhere_in_Contra_Costa"
df.loc[(st == "CA") & (mcity == scity), "locale"] = "same_city"
df["same_zip"] = df["Situs ZIP"].str[:5] == df["Notif ZIP"].str[:5]
df["assessed"] = pd.to_numeric(df["Land Value"], errors="coerce").fillna(0) + pd.to_numeric(df["Improvement Value"], errors="coerce").fillna(0)
os.makedirs("output", exist_ok=True)
rows = []
for (g, u), sub in df.groupby(["group", "use_group"]):
    n = len(sub); v = sub["assessed"].sum()
    for c, s2 in sub.groupby("owner_cat"):
        rows.append([g, u, c, len(s2), round(100 * len(s2) / n, 1), int(s2["assessed"].sum()), round(100 * s2["assessed"].sum() / v, 1) if v else None, n])
out = pd.DataFrame(rows, columns=["group", "use_group", "owner_category", "parcels", "pct_of_group_parcels", "assessed_value_usd", "pct_of_group_assessed_value", "group_total_parcels"])
out.loc[out.parcels < 10, ["parcels", "pct_of_group_parcels", "assessed_value_usd", "pct_of_group_assessed_value"]] = None  # suppress small cells
out.to_csv("output/owner_type_summary_3mi_countywide.csv", index=False)
pd.set_option("display.width", 220)
print("extract rows (after dup-key drop):", tot_extract, "| dup keys dropped:", n_dup, "| classified residential-main+condo parcels:", len(df))
print("entity/trust overlap parcels:", int(df.entity_trust_overlap.sum()))
main = df[df.use_group != "condominium_29"]
def table(d, by="group"):
    t = pd.crosstab([d[by], d["use_group"]], d["owner_cat"], margins=False)
    p = (100 * t.div(t.sum(axis=1), axis=0)).round(1)
    p["N"] = t.sum(axis=1); return p
print("\nSHARES OF PARCELS (%), main universe (condos excluded)"); print(table(main).to_string())
print("\nCONDOMINIUMS (own line), % of parcels"); print(table(df[df.use_group == "condominium_29"]).to_string())
print("\nASSESSED-VALUE SHARE (%) of single_family_townhouse by group")
sf = main[main.use_group == "single_family_townhouse"]
t = sf.pivot_table(index="group", columns="owner_cat", values="assessed", aggfunc="sum"); print((100 * t.div(t.sum(axis=1), axis=0)).round(1).to_string())
print("\nMAILING LOCALE (% within group) for non-owner-occupant individuals+entities, main universe")
no = main[main.owner_cat.isin(["individual_absentee", "entity", "trust_not_owner_occupied_looking"])]
t = pd.crosstab(no["group"], no["locale"]); print((100 * t.div(t.sum(axis=1), axis=0)).round(1).assign(N=t.sum(axis=1)).to_string())
# manual-review lists. PRIVACY: only organization-type names are written out. Individuals' and trustees' names are never saved.
ORGW = r"HOUSING|DEVELOP|FUND|ASSOC|AUTHORITY|CHURCH|FOUNDATION|MORTGAGE|REALTY|REAL ESTATE|HOMES|RENTALS|CAPITAL|VENTURES|GROUP|ENTERPRISE|MANAGEMENT|EQUITY|COMMUNITY|NEIGHBORHOOD|DEVELOPERS"
nmu = df["Prime Owner Name"].str.upper()
df["org_candidate"] = nmu.str.contains(ORGW, regex=True) & ~df["is_entity"] & ~df["is_trust"]
rev = (df[df["is_entity"] | df["org_candidate"]].assign(name=df["Prime Owner Name"])
       .groupby("name").agg(parcels=("APN9", "size"), keyword_entity=("is_entity", "max"), org_word_candidate=("org_candidate", "max"))
       .query("parcels >= 3").sort_values("parcels", ascending=False))
rev.to_csv("output/owner_type_review_names_countywide.csv")
print("\nORGANIZATION NAMES FILE written:", len(rev), "names with >= 3 parcels (keyword entities:", int(rev.keyword_entity.sum()), "; org-word candidates not caught by keyword list:", int(rev.org_word_candidate.sum()), ")")
print("largest keyword-entity owner holds", int(rev[rev.keyword_entity].parcels.max()), "parcels in the extract; names with >= 20 parcels:", int((rev.parcels >= 20).sum()))
# HO share (any owner type) and entity/absentee/trust-not-owner-occupied combined, main universe
main = df[df.use_group != "condominium_29"]
g = main.groupby(["group", "use_group"]).agg(N=("APN9", "size"), HO_pct=("ho", lambda x: round(100 * x.mean(), 1)))
print("\nHOMEOWNERS' EXEMPTION SHARE (all owner types)"); print(g.to_string())
main = main.assign(nonocc=main.owner_cat.isin(["entity", "individual_absentee", "trust_not_owner_occupied_looking"]))
print("\nENTITY + ABSENTEE + TRUST-NOT-OWNER-OCCUPIED-LOOKING, % of parcels"); print(main.groupby(["group", "use_group"]).nonocc.mean().mul(100).round(1).to_string())
