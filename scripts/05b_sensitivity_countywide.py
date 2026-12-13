# 05b_sensitivity_countywide.py -- Stage 3c-county (countywide version of 05_sensitivity.py; outside = all other Contra Costa parcels): sensitivity checks on the owner-type comparison (3-mile ring vs. outside, within the extract).
# Run:  python3 scripts/05_sensitivity.py      Output: output/sensitivity_3mi.csv (aggregates only)
#       CITY=RICHMOND python3 scripts/05_sensitivity.py   -> output/sensitivity_3mi_richmond.csv (one situs city only)
# Headline metric = "non-owner-occupied-looking" share = (entity + individual absentee + trust not owner-occupied-looking) / classified parcels.
import pandas as pd, re, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ROLL = next(p for p in ("2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt", "raw/2026 Contra Costa Secured Roll free/2026 Secured Roll_601_Public.txt") if os.path.exists(p))
roll = pd.read_csv(ROLL, sep="\t", dtype=str, encoding="latin-1", keep_default_na=False)
for c in roll.columns: roll[c] = roll[c].str.strip()
roll["APN9"] = roll["APN"].str.replace(r"\D", "", regex=True).str[:9]
att = pd.read_csv(glob.glob("raw/CC_parcel_attributes_countywide_20261213.csv")[0], dtype=str, keep_default_na=False)
att["APN9"] = att["parcel_dashes"].str.replace(r"\D", "", regex=True).str[:9]
att = att[~att["APN9"].duplicated(keep=False)]
rm = pd.read_csv("output/ring_membership_miles_main.csv", dtype={"APN9": str})[["APN9", "centroid_in_3mi"]].rename(columns={"centroid_in_3mi": "ring_main"})
rc = pd.read_csv("output/ring_membership_miles_check.csv", dtype={"APN9": str})[["APN9", "centroid_in_3mi"]].rename(columns={"centroid_in_3mi": "ring_check"})
df = att.merge(roll, on="APN9", how="inner").merge(rm, on="APN9", how="left").merge(rc, on="APN9", how="left")
df[["ring_main", "ring_check"]] = df[["ring_main", "ring_check"]].fillna(0).astype(int)
df["use"] = pd.to_numeric(df["USE_CODE"], errors="coerce")
USE = {**{u: "single_family_townhouse" for u in (11, 12, 13, 14, 16, 19)}, **{u: "small_multi_2_4" for u in (21, 22, 23, 24)},
       **{u: "apartments_5plus" for u in (25, 26, 27, 28)}, 88: "manufactured_home", 29: "condominium_29"}
df["use_group"] = df["use"].map(USE)
CITY = os.environ.get("CITY", "").upper()      # optional: CITY=RICHMOND python3 scripts/05_sensitivity.py  (restricts to one situs city)
df = df[df["use_group"].notna() & (df["Tax Code"] == "")]
if CITY: df = df[df["s_city"].str.upper() == CITY]
nm = df["Prime Owner Name"].str.upper()
df = df[~nm.str.contains("CHEVRON|STANDARD OIL")].copy(); nm = df["Prime Owner Name"].str.upper()
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", "", s.upper())).strip()
sit = (df["Situs Street NBR"] + " " + df["Situs Street Name"] + " " + df["Situs Street Suffix"]).map(norm)
mail = (df["Notif Street NBR"] + " " + df["Notif Street Name"] + " " + df["Notif Street Suffix"]).map(norm)
df["addr_match"] = (sit == mail) & (sit != "") & (df["Situs ZIP"].str[:5] == df["Notif ZIP"].str[:5])
df["po_box"] = (df["Notif Street Name"].str.upper().str.contains(r"PO BOX|P O BOX|POST OFFICE BOX", regex=True) | df["Notif Street NBR"].str.upper().str.contains("BOX"))
df["ho"] = (df["Exemption Code 1"] == "HO") | (df["Exemption Code 2"] == "HO")
df["is_trust"] = nm.str.contains(r"\bTRE\b|\bTRUST\b", regex=True)
MAIN = ["LLC", "INC", "CORP", "LP", "LLP", "LTD", "COMPANY", "PARTNERS", "HOLDINGS", "PROPERTIES", "INVESTMENTS"]
NARROW = ["LLC", "INC", "CORP", "LP", "LLP", "LTD"]
WIDE = MAIN + ["ASSOCIATES", "ENTERPRISES", "FUND", "REALTY", "HOMES", "RENTALS", "CAPITAL", "VENTURES", "GROUP", "MANAGEMENT", "DEVELOPMENT", "DEVELOPERS", "HOUSING", "EQUITY", "REIT", "FOUNDATION", "BANK", "MORTGAGE"]
def rx(words): return r"\b(?:" + "|".join(words) + r")\b"
def metric(d, ring_col, words=MAIN, trusts="rule", unclear="rule", groups=("single_family_townhouse",), condos=False):
    d = d[d.use_group.isin(list(groups) + (["condominium_29"] if condos else []))]
    ent = nm.loc[d.index].str.contains(rx(words), regex=True)
    trust = ~ent & d.is_trust; ind = ~ent & ~d.is_trust
    occ_look = d.ho | d.addr_match
    t_not = trust & ~occ_look
    po = ind & ~d.ho & d.po_box
    unc = ind & ~d.ho & ~d.po_box & d.addr_match
    abs_ = ind & ~d.ho & ~d.po_box & ~d.addr_match
    keep = pd.Series(True, index=d.index)
    num = ent | abs_ | t_not
    if trusts == "all_owner_occupied": num = ent | abs_                    # trusts never counted as non-occupant
    if trusts == "excluded": keep &= ~trust; num = ent | abs_              # trusts removed from numerator and denominator
    if unclear == "non_owner_occupied": num = num | unc                    # upper bound: unclear counted as non-occupant
    if unclear == "excluded": keep &= ~unc                                 # unclear removed from denominator
    out = {}
    for lab, mask in (("ring", d[ring_col] == 1), ("outside", d[ring_col] == 0)):
        k = keep & mask; out[lab] = (100 * num[k].mean() if k.sum() else float("nan"), int(k.sum()))
    return out
variants = [
 ("V0 main (rules as approved)", dict(ring_col="ring_main")),
 ("V1 condominiums (29) added to universe", dict(ring_col="ring_main", condos=True)),
 ("V2 trusts all counted as owner-occupied", dict(ring_col="ring_main", trusts="all_owner_occupied")),
 ("V3 trusts excluded", dict(ring_col="ring_main", trusts="excluded")),
 ("V4 'unclear' counted as non-owner-occupied (upper bound)", dict(ring_col="ring_main", unclear="non_owner_occupied")),
 ("V5 'unclear' excluded from denominator", dict(ring_col="ring_main", unclear="excluded")),
 ("V6 narrower entity list (legal forms only)", dict(ring_col="ring_main", words=NARROW)),
 ("V7 wider entity list", dict(ring_col="ring_main", words=WIDE)),
 ("V8 ring from all-Chevron-parcels boundary", dict(ring_col="ring_check")),
]
rows = []
for grp_label, groups in (("single_family_townhouse", ("single_family_townhouse",)), ("small_multi_2_4", ("small_multi_2_4",)),
                          ("all_residential_main (SF, 2-4, 5+, manufactured)", ("single_family_townhouse", "small_multi_2_4", "apartments_5plus", "manufactured_home"))):
    for v, kw in variants:
        if kw.get("condos") and grp_label == "small_multi_2_4": continue   # V1 adds condos to the universe; not meaningful for a single-use-group universe
        m = metric(df, groups=groups, **kw)
        rows.append([grp_label, v, round(m["ring"][0], 1), round(m["outside"][0], 1), round(m["ring"][0] - m["outside"][0], 1), m["ring"][1], m["outside"][1]])
res = pd.DataFrame(rows, columns=["universe", "variant", "ring_pct", "outside_pct", "diff_points", "n_ring", "n_outside"])
OUTF = "output/sensitivity_3mi_countywide%s.csv" % (("_" + CITY.lower()) if CITY else "")
res.to_csv(OUTF, index=False)
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 60)
for u, s in res.groupby("universe", sort=False):
    print("\n==", u); print(s.drop(columns="universe").to_string(index=False))
