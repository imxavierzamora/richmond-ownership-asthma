# 06_acs_tenure.R
# Purpose : Pull ACS tenure (renter vs. owner-occupied) for Contra Costa County census tracts, and work out how much of
#           each tract lies inside the 3-mile ring around the Chevron Richmond boundary.
# STATUS  : NOT TESTED by the assistant (R is not available in its sandbox). Run in RStudio and check the printed messages.
# Inputs  : output/rings_miles_3310.gpkg (layer "main_ring3mi", made by scripts/03b_rings_miles_qgis.py)
#           ACS 2020-2024 5-year estimates (Census API) and 2020 Census block housing-unit counts (Census API)
# Outputs : output/acs_tenure_tracts_2024.csv, output/acs_tenure_ring_summary.csv, output/sessionInfo_06.txt
# One-time setup (do NOT paste your key into chat or into this file):
#   tidycensus::census_api_key("YOUR_KEY", install = TRUE)   then restart R

library(tidyverse)
library(sf)
library(tidycensus)
library(tigris)
library(here)
options(tigris_use_cache = TRUE)

ACS_YEAR <- 2024      # 2020-2024 five-year estimates (uses 2020 tract boundaries)
STATE    <- "CA"
COUNTY   <- "013"     # Contra Costa
stopifnot("No Census API key found; see setup note at top of script" = nzchar(Sys.getenv("CENSUS_API_KEY")))

# ---- 1. Tenure by tract (B25003) -------------------------------------------------------------
ten <- get_acs(
  geography = "tract", state = STATE, county = COUNTY, year = ACS_YEAR, survey = "acs5",
  variables = c(total = "B25003_001", owner = "B25003_002", renter = "B25003_003"),
  output = "wide"
) %>%
  mutate(
    renter_share     = if_else(totalE > 0, renterE / totalE, NA_real_),
    renter_share_moe = if_else(totalE > 0, moe_prop(renterE, totalE, renterM, totalM), NA_real_)
  )
message("Tracts returned by ACS: ", nrow(ten))

# ---- 2. Tenure by units in structure (B25032), grouped to match our parcel groups ----------------
st_raw <- get_acs(geography = "tract", state = STATE, county = COUNTY, year = ACS_YEAR,
                  survey = "acs5", table = "B25032", cache_table = TRUE)
lab <- load_variables(ACS_YEAR, "acs5", cache = TRUE) %>%
  filter(str_starts(name, "B25032")) %>% select(variable = name, label)
st <- st_raw %>%
  left_join(lab, by = "variable") %>%
  filter(str_count(label, "!!") == 3) %>%                      # keep leaf rows only
  mutate(
    tenure = case_when(str_detect(label, "Owner-occupied")  ~ "owner",
                       str_detect(label, "Renter-occupied") ~ "renter"),
    struct = str_remove(label, ".*!!"),
    struct_group = case_when(
      str_detect(struct, "^1, (detached|attached)")                       ~ "units_1",
      struct %in% c("2", "3 or 4")                                        ~ "units_2_4",
      str_detect(struct, "^(5 to 9|10 to 19|20 to 49|50 or more)")        ~ "units_5plus",
      TRUE                                                                ~ "other"
    )
  )
message("CHECK these structure labels and groups look right:")
print(st %>% distinct(tenure, struct, struct_group) %>% arrange(tenure, struct_group), n = 60)
st_g <- st %>%
  group_by(GEOID, tenure, struct_group) %>%
  summarise(est = sum(estimate), moe = moe_sum(moe, estimate), .groups = "drop") %>%
  pivot_wider(names_from = c(tenure, struct_group), values_from = c(est, moe), names_sep = "_")
units1 <- st_g %>% transmute(
  GEOID,
  renter_1unit_n = est_renter_units_1,
  owner_1unit_n  = est_owner_units_1,
  renter_share_1unit = if_else(renter_1unit_n + owner_1unit_n > 0, renter_1unit_n / (renter_1unit_n + owner_1unit_n), NA_real_)
)

# ---- 3. How much of each tract is inside the 3-mile ring? ------------------------------------
tr   <- tracts(state = STATE, county = COUNTY, year = ACS_YEAR, cb = FALSE) %>% st_transform(3310)
ring <- st_read(here("output", "rings_miles_3310.gpkg"), layer = "main_ring3mi", quiet = TRUE) %>%
  st_transform(3310) %>% st_union()

# 3a. Area share (note: TIGER tract polygons include water, so this is only a rough check)
tr$area_m2 <- as.numeric(st_area(tr))
ix <- st_intersection(select(tr, GEOID), ring)
area_in <- ix %>% mutate(a = as.numeric(st_area(.))) %>% st_drop_geometry() %>%
  group_by(GEOID) %>% summarise(area_in_m2 = sum(a), .groups = "drop")

# 3b. Housing-unit share: 2020 Census block housing units whose point-on-surface falls inside the ring
get_blocks <- function(sumfile) {
  get_decennial(geography = "block", state = STATE, county = COUNTY, variables = "H1_001N",
                year = 2020, sumfile = sumfile, geometry = TRUE)
}
bl <- tryCatch(get_blocks("dhc"), error = function(e) { message("dhc failed: ", conditionMessage(e), " ; trying pl"); get_blocks("pl") })
bl <- st_transform(bl, 3310)
bl$in_ring <- lengths(st_intersects(st_point_on_surface(bl), ring)) > 0
hu <- bl %>% st_drop_geometry() %>%
  mutate(GEOID_tract = substr(GEOID, 1, 11)) %>%
  group_by(GEOID = GEOID_tract) %>%
  summarise(hu_total = sum(value, na.rm = TRUE), hu_in_ring = sum(value[in_ring], na.rm = TRUE), .groups = "drop") %>%
  mutate(hu_share_in_ring = if_else(hu_total > 0, hu_in_ring / hu_total, 0))

# ---- 4. Combine and summarize -----------------------------------------------------------------
tracts_out <- ten %>%
  left_join(units1, by = "GEOID") %>%
  left_join(hu, by = "GEOID") %>%
  left_join(area_in, by = "GEOID") %>%
  left_join(st_drop_geometry(tr) %>% select(GEOID, area_m2), by = "GEOID") %>%
  mutate(area_share_in_ring = coalesce(area_in_m2, 0) / area_m2,
         hu_share_in_ring = coalesce(hu_share_in_ring, 0))
write_csv(tracts_out, here("output", "acs_tenure_tracts_2024.csv"))

summ <- function(d, label, w) {
  d <- d %>% mutate(w = w)
  tibble(group = label,
         tracts = sum(d$w > 0),
         occupied_units = sum(d$totalE * d$w, na.rm = TRUE),
         renter_units = sum(d$renterE * d$w, na.rm = TRUE),
         renter_share = renter_units / occupied_units)
}
ring_summary <- bind_rows(
  summ(tracts_out, "A. apportioned inside 3-mile ring (assumes uniform within tract)", tracts_out$hu_share_in_ring),
  summ(tracts_out, "B. apportioned outside 3-mile ring (Contra Costa)",                 1 - tracts_out$hu_share_in_ring),
  summ(tracts_out, "C. tracts with 50%+ of housing units in ring",                      as.numeric(tracts_out$hu_share_in_ring >= 0.5)),
  summ(tracts_out, "D. tracts with under 10% of housing units in ring",                 as.numeric(tracts_out$hu_share_in_ring < 0.10)),
  summ(tracts_out, "E. all Contra Costa tracts",                                        rep(1, nrow(tracts_out)))
)
print(ring_summary)
write_csv(ring_summary, here("output", "acs_tenure_ring_summary.csv"))
message("Sanity checks to look at: (1) tract count near 242 (2020 geography); (2) hu_in_ring / hu_total across the county; ",
        "(3) compare area_share_in_ring with hu_share_in_ring for the biggest tracts; (4) margins of error in renter_share_moe.")
print(summary(tracts_out$hu_share_in_ring))
writeLines(capture.output(sessionInfo()), here("output", "sessionInfo_06.txt"))
