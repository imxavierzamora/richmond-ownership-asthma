"""Text corrections to the finished page, Dec. 14, 2026. No data or analysis changed.

Run from the project folder, after 27_mobile_layout.py. Edits index.html and its copy in maps/ in place.
1. Removes the "Still being verified" box. The asthma rate unit and the 2015 comparison warning are
   documented in the presentation guide; refinery acreage is not used.
2. Replaces the note that Chevron parcels in books 405 and 408 had not been reviewed.
3. Adds that the 3-mile ring extends into Marin County.
4. Removes the unsourced "about 2,900 acres" wording (two places).
5. Cites the 2026 secured roll for ownership of the 16 boundary parcels.
6. Cites EIA Table 3 for the 2013 and 2022 capacity figures.
7. Refinery popup on the map: shows the last listed capacity, operator history and footnotes instead of
   the 2013 and 2022 entries. Reads raw/.../refineries.json.
8. Adds that Phillips 66 Rodeo stopped processing crude oil in 2024, in the popup and the notes table
   (Oil & Gas Journal, April 2, 2024).
"""
import os, re, json, pathlib
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def sub(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)

# last listed capacity, operator history and footnotes for the popup, from the refinery file
popup = {}
for r in json.load(open("raw/Original Asthma Refinery Map Project/asthma-refinery-map/refineries.json", encoding="utf-8")):
    years = [v for k, v in sorted(r["years"].items()) if v and v.get("cap")]
    if not years or r["id"] not in ("chevron_richmond", "p66_rodeo", "martinez_shell", "tesoro_martinez", "valero_benicia"):
        continue
    ops, notes = [], []
    for v in years:
        if v["op"] not in ops:
            ops.append(v["op"])
        note = v.get("note")
        if not note or note.startswith("Listed as idle (0 operating) on Jan 1 2013"):
            continue  # describes one old snapshot, not the current figure
        if note.startswith("Plus 6,000 b/cd idle"):
            note = "EIA listed 114,200 operating + 6,000 idle on the same line"
        if note not in notes:
            notes.append(note)
    if r["id"] == "tesoro_martinez":
        ops[-1] += " (later Marathon)"  # EIA, Today in Energy, id=48636
    if r["id"] == "p66_rodeo":
        notes.insert(0, "Stopped processing crude oil in 2024 (Oil & Gas Journal, April 2, 2024)")
    popup[r["id"]] = {"cap": years[-1]["cap"], "ops": ops, "notes": notes}

NEW_POPUP = """const POPUP=%s;
function refTipHTML(r){
  const p=POPUP[r.id];
  let h=`<div style="white-space:normal"><div class="tt"><b>${r.name}</b></div>`;
  h+=`<div style="margin:0 0 4px">Last listed capacity: <b>${fmtN(p.cap)}</b> barrels per calendar day</div>`;
  h+=`<div style="margin:0 0 4px">${p.ops.length>1?"Operator history":"Operator"}: ${p.ops.join(", then ")}</div>`;
  if(p.notes.length) h+=`<div style="font-size:12px;opacity:.85">${p.notes.join("; ")}.</div>`;
  h+=`<div style="font-size:12px;opacity:.85;margin-top:4px">Capacity is crude distillation size, not emissions. Location: ${r.src}.</div></div>`;
  return h;
}
""" % json.dumps(popup)

for name in ("index.html", "maps/richmond_map_detailed_3_tabs.html"):
    p = pathlib.Path(name)
    s = p.read_text(encoding="utf-8")
    s, n = re.subn(r'[ \t]*<div class="verify" role="note">.*?</div>\n', "", s, flags=re.S)
    assert n == 1, ("verify box", n)
    s = sub(s, "<li>Chevron parcels in Assessor parcel books 405 and 408 have not been reviewed or included, so the boundary may understate the refinery's footprint.</li>",
            "<li>Other Richmond parcels with the same Chevron mailing address outside Assessor parcel book 561 are not coded heavy industrial and are not part of the boundary.</li>\n"
            "        <li>The 3-mile ring extends into Marin County. Parcel figures cover Contra Costa County only.</li>")
    s = sub(s, ", and the refinery covers about 2,900 acres, so a marker is approximate.", ", so the marker is approximate.")
    s = sub(s, " The refinery covers about 2,900 acres, so a ring measured from one point is approximate.", "")
    s = sub(s, "The county data have no owner-name field, so ownership of those parcels is inferred, not confirmed by an official ownership record.",
            "The county GIS layer has no owner-name field. The Contra Costa County Assessor's 2026 secured roll lists Chevron USA Inc. as prime owner of 15 of the 16 parcels and Standard Oil Co. of CA as prime owner of the other.")
    s = sub(s, "Some years were read from industry reproductions of the EIA tables, not from EIA directly. The totals matched EIA's California totals when they were checked. The table below uses only the 2013 and 2022 snapshots.",
            "The 2013 and 2022 figures in the table below come from EIA's Refinery Capacity Report, Table 3 (eia.gov/petroleum/refinerycapacity/archive/).")
    s, n = re.subn(r"function refTipHTML\(r\)\{.*?\n\}\n", lambda m: NEW_POPUP, s, flags=re.S)
    assert n == 1, ("popup", n)
    s = sub(s, "(eia.gov/petroleum/refinerycapacity/archive/).",
            "(eia.gov/petroleum/refinerycapacity/archive/). The popup on the map shows each refinery's last listed capacity; for the Tesoro plant in Martinez, that is the 161,000 EIA reported after it closed (eia.gov/todayinenergy/detail.php?id=48636).")
    s = sub(s, """(r.notes.length?". "+r.notes.join("; ")+".":"");""",
            """(r.notes.length?". "+r.notes.join("; ")+".":"")+(r.id==="p66_rodeo"?" Stopped processing crude oil in 2024 (Oil & Gas Journal, April 2, 2024).":"");""")
    # Refinery name labels: ordinary arrow (no question mark) and no oval outline on click; keyboard focus still shows.
    s = sub(s, ".reflbl.hov{pointer-events:auto;cursor:help}",
            ".reflbl.hov{pointer-events:auto;cursor:default}\n.reflbl.hov:focus{outline:none}\n.reflbl.hov:focus-visible{fill:#0b5fff;text-decoration:underline}")
    # Asthma notes: three periods, the state's small-count cutoff and missing years.
    # Cutoffs: CHHS dataset page, "De-Identification Method". Counts: the project's copy of the state file (checked Dec. 14, 2026).
    s = sub(s, "<li>Each value is the unweighted average of a ZIP area's annual rates for the years in the period that have a reported rate, as published by the California Department of Public Health. The number of years used is shown in the panel.</li>",
            "<li>Each value is the unweighted average of a ZIP area's annual child rates for the years in the period that have a published rate (California Department of Public Health). The panel shows how many years were used. The averages are this project's calculation, not a state figure.</li>")
    s = sub(s, "<li>Periods are split at 2015/2016 and at 2020 because of a possible comparability break in the series and because of pandemic-era changes in care-seeking. Both are noted but not adjusted for.</li>",
            "<li>Years are grouped as 2013\u20132015, 2016\u20132019 and 2020\u20132022. The breaks reflect the Oct. 1, 2015, change in diagnosis coding (ICD-9-CM to ICD-10-CM) and the COVID-19 pandemic. October through December 2015 use the new codes but fall in the first period. Neither break is adjusted for.</li>\n"
            "        <li>The state file also has 2023, which is not used. From 2022 to 2023, child visits in it rose while age-adjusted rates fell. This project has not confirmed why.</li>\n"
            "        <li>Why some years are missing: The state <a href=\"https://data.chhs.ca.gov/dataset/asthma-emergency-department-visit-rates\">suppresses small counts</a>. For children, it withholds counts under 11 and does not publish a rate based on fewer than 12 visits. The project's copy of the file has no ZIP code and year with fewer than 12 visits. A missing year does not mean zero visits.</li>\n"
            "        <li>Because low-count years drop out, a period average may run higher than one that included every year. In 2020\u20132022, 14 of the 31 Contra Costa ZIP codes with an average rest on a single year, and 11 have all three.</li>")
    s = sub(s, "Years without a dot have no reported rate.", "Years without a dot have no published rate. The state does not publish a rate based on fewer than 12 visits.")
    s = sub(s, "No rate for this ZIP area in the CDPH file (2013\u20132022, child age group)." if "(2013\u20132022, child" in s else "No rate for this ZIP area in the CDPH file (2013–2022, child age group).",
            "No rate for this ZIP area in the CDPH file (2013–2022, child age group). The state does not publish a rate based on fewer than 12 visits.")
    p.write_text(s, encoding="utf-8")
    print("patched", name)
