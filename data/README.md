# data/refinery_parcels_contra_costa.geojson

One GeoJSON file (WGS84, EPSG:4326) with the refinery land shown on the map: 96 features.

| refinery | features | drawn on the map | used in the ring and comparisons |
|---|---|---|---|
| Chevron Richmond | 1 (dissolved boundary of 16 use-code-54 parcels) | red | yes |
| Phillips 66 Rodeo | 25 parcels (7 use code 54) | purple, use code 54 only | no, location only |
| Martinez Refining Co. | 42 parcels (17 use code 54) | purple, use code 54 only | no, location only |
| Tesoro/Marathon Martinez | 28 parcels (all use code 54) | purple | no, location only |

Fields: `refinery`, `feature`, `basis`, `used_for`, `drawn_on_map`; parcels also carry `apn`, `acres`, `use_code`, `use_description`. Acreage is blank where the county layer has none.

Sources: Contra Costa County GIS parcel layer (CCMAP/Assessment_Parcels_ArcPro/MapServer/0), queried Dec. 6 and Dec. 13, 2026; geometry simplified about 3 m for the other refineries. The other-refinery parcels were selected by matching the prime owner name on the 2026 Contra Costa secured roll to each refinery owner's names, within the parcel books for that site (see `scripts/10_other_refinery_parcels.py` and `analysis_log.md`, Stage 10). The Chevron boundary was found by a shared mailing address; the county layer has no owner-name field, so that match is inferred. Owner names and mailing addresses are left out of this file on purpose. A colored parcel does not mean the site refines crude oil today.
