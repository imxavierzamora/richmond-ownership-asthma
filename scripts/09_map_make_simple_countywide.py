"""Countywide-parcel version of the simple map: same template as the Dec. 9 simple map, new data blob and wording.
Inputs: scripts/09_map_page_template.html, output/map_build_countywide/data.json (refineries key ignored by this page)
Output: output/map_build_countywide/index_simple.html      Run: python3 -I scripts/09_map_make_simple_countywide.py"""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t = open("scripts/09_map_page_template.html", encoding="utf-8").read()
def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:70]); t = t.replace(old, new)
rep('Ownership results cover only the eight ZIP areas shaded in the parcel layers. Two other ZIPs (94707, 94708) were summarized but have no outline here.',
    'Ownership results cover the 36 ZIP areas shaded in the parcel layers, each with at least 200 residential parcels in the county data. Four more ZIPs (94707, 94708, 94514, 94528) were summarized but have no outline here. ZIP areas not shaded have fewer parcels or are not in the county data.')
rep('For parcels, "outside" means parcels within about 11 km of the refinery boundary but beyond 3 miles. It is not the rest of the county.',
    'For parcels, "outside" means every other taxable residential parcel in Contra Costa County whose center point is beyond the 3-mile ring.')
rep('A screening label, not proof. Eight ZIP areas only; the rest are hatched.','A screening label, not proof. ZIP areas with at least 200 residential parcels only; the rest are hatched.')
rep('Parcels. “Outside” means within about 11 km (roughly 7 miles) of the refinery but beyond 3 miles, not the whole county.','Parcels. “Outside” means all other residential parcels in Contra Costa County beyond 3 miles.')
rep('land-use codes retrieved Dec. 8, 2026;','land-use codes retrieved Dec. 13, 2026 for all 387,980 parcels;')
import re
print("remaining eight/11 km:", re.findall(r'.{60}(?:[Ee]ight ZIP|11 km).{60}', t))
d = open("output/map_build_countywide/data.json", encoding="utf-8").read().replace("</", "<\\/")
assert t.count("/*DATA*/null") == 1
open("output/map_build_countywide/index_simple.html", "w", encoding="utf-8").write(t.replace("/*DATA*/null", d)); print("ok")
