# Who owns the land near the Richmond Chevron refinery, and how does that line up with child asthma?

Final project for J221 Data Visualization, UC Berkeley Graduate School of Journalism, by Xavier Zamora. Dec. 9, 2026; updated Dec. 13, 2026 with countywide parcel data and five Bay Area refineries, and Dec. 14, 2026 with corrected map notes and refinery pop-ups.

The project asks who lives and who owns homes near the Chevron refinery in Richmond, California, and how that lines up with child asthma emergency department (ED) visit rates by ZIP area. It is descriptive. It shows patterns by area and does not show that the refinery, or renting, causes asthma.

## View the maps

Open `index.html` (or the same file in `maps/`) in Chrome or Safari. It is one self-contained page and needs no internet connection.

- `index.html` / `maps/richmond_map_detailed_3_tabs.html`: the final map, with two tabs: (1) Living Near the Refinery, comparing ZIP areas inside and outside the 3-mile ring, and (2) Explore Contra Costa County. Five Bay Area refineries are marked; their pop-ups show last listed capacity, operator history and footnotes.
- `maps/richmond_map_simple.html`: a simplified version with four layers (ownership layer now countywide; no refineries).

## Data sources

| Data | Source | Date |
|---|---|---|
| Child asthma ED visit rates by ZIP area | California Department of Public Health | 2013 to 2022, in three periods |
| Renters, income and other resident measures | U.S. Census Bureau, American Community Survey 5-year estimates | 2020 to 2024, released Jan. 29, 2026 |
| Home ownership (parcels) | Contra Costa County Assessor, 2026 secured roll, plus county GIS parcels | Roll received Dec. 8, 2026; county GIS parcel attributes pulled countywide Dec. 13, 2026 (387,980 parcels); 40 ZIP areas have 200 or more residential parcels, 36 have map outlines |
| Refinery locations and capacity | EIA refinery capacity tables, EPA Facility Registry Service points, as recorded in an earlier project file; Oil & Gas Journal (April 2, 2024) for Phillips 66 Rodeo | 2013 and 2022 capacities checked against EIA Table 3 on Dec. 14, 2026 |
| County outlines | Census Bureau 2020 cartographic boundary file, cb_2020_us_county_500k | Downloaded Dec. 9, 2026 |

Every step, assumption and external figure, with its source and date, is in `analysis_log.md`.

## What is not in this repository

The raw assessor roll, parcel shapefiles, CDPH workbook and other row-level files are left out on purpose: they contain owner names and addresses. The maps show aggregates by ZIP area only, and no individual owner is identified. To rebuild from scratch you need to obtain those inputs yourself (see `analysis_log.md` for what was used and where it came from) and use your own Census API key.

## Method in brief

- ZIP-level asthma rates, Census estimates and parcel summaries are joined by ZIP area. Census figures use ZIP tabulation areas, which approximate ZIPs.
- Map layers use quantile classes: five for asthma and survey layers, four for the parcel layers. Asthma classes are pooled across the three periods.
- Margins of error use the Census proportion formula. The map flags a figure as a "wide margin" or "rough estimate" when the margin is more than half the estimate. That cutoff is the author's own rule.
- "Looks non-owner-occupied" is a proxy from parcel records, not a count of rentals.

## Limits

- Overlap, not cause.
- Ownership labels are inferred from tax-roll fields, not confirmed occupancy. ZIP areas with fewer than 200 residential parcels are hatched; four ZIPs with parcel data (94707, 94708, 94514, 94528) have no map outline.
- The ring and the comparisons are built around the Chevron Richmond refinery only. "Outside" groups include ZIP areas near the refineries in Rodeo, Martinez and Benicia. High non-owner-occupied shares and high asthma rates also appear in East County ZIPs and Rodeo; the data cannot say why.
- Refinery operator and closure notes are carried over from an earlier project file and have not all been re-checked against original documents; the Chevron location point has a stated accuracy of 81.8 km.
- The inside-vs.-outside comparison uses two different outside groups: renters, income and other survey measures compare the 4 ZIP areas with at least half of their residential parcels inside the 3-mile ring with the other 32 ZIP areas; the non-owner-occupied-looking homes figure compares single-family parcels inside the ring (24,802) with those in the rest of Contra Costa County (277,719). The gap between them ranges from 6.0 to 11.8 points across nine alternate rules, so cite it as at least about 6 points.
- Rates describe areas, not individual children or households.
- The 3-mile ring extends into Marin County. Parcel figures cover Contra Costa County only.
- Missing asthma years: the state suppresses child counts under 11 and publishes no rate on fewer than 12 visits ([dataset page](https://data.chhs.ca.gov/dataset/asthma-emergency-department-visit-rates), "De-Identification Method"). The project's copy of the file has no row under 12 visits. A missing year is not zero visits, and period averages built from fewer years may run high. In 2020–2022, 14 of 31 Contra Costa ZIP codes with an average rest on one year.
- 2020 to 2022 asthma counts overlap the pandemic and should not be read as a trend.
- Some Census estimates have wide margins of error. Income is top-coded at $250,001.
- The pages were tested only in headless Chromium.

## Verification

For earlier builds, a script (`scripts/09_map_verify.py` and related files) recomputed 380 values on the detailed map and 200 on the simple map from the source data with 0 mismatches.

## Scripts

Python scripts in `scripts/` and R scripts in `scripts_R/` are numbered in the order they were written; `analysis_log.md` records how each was run. The `09_*` files build and check the map pages; scripts with `_countywide` in the name (and `09_map_make_refineries.py`) produce the current maps, while the earlier 8-ZIP scripts are kept for the record. `27_mobile_layout.py` adds the phone layout and `28_notes_fixes.py`, run last, applies the Dec. 14 text corrections. The R scripts need a Census API key set as the `CENSUS_API_KEY` environment variable; never commit a key.
