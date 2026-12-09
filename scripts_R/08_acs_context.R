# 08_acs_context.R
# Purpose : Pull income, poverty, housing age and uninsured rates (ACS 2020-2024 5-year) at two levels:
#           (a) ZCTA level for the Contra Costa ZIPs in the CDPH child asthma file  -> feeds the interactive ZIP map
#           (b) tract level for ring-vs-outside comparisons                          -> feeds the dot plot / confounder checks
# STATUS  : NOT TESTED by the assistant (R is not available in its sandbox). Run in RStudio and check the printed messages.
# Needs   : Census API key already installed (same as 06_acs_tenure.R); output/acs_tenure_tracts_2024.csv from step 06;
#           the CDPH workbook in the project folder (to get the list of ZIPs).
# Outputs : output/acs_context_zcta_2024.csv, output/zcta_cc_2020.geojson (simplified boundaries, WGS84),
#           output/acs_context_tracts_2024.csv, output/acs_context_ring_summary.csv, output/sessionInfo_08.txt
# Note    : ZCTAs approximate postal ZIP codes and can differ from them. Say so wherever ZCTA values are shown next to ZIP-based asthma rates.

if (exists("pull", envir = globalenv(), inherits = FALSE)) rm("pull", envir = globalenv())   # remove the leftover function from the first run
library(tidyverse); library(sf); library(tidycensus); library(tigris); library(readxl); library(here)
options(tigris_use_cache = TRUE)
ACS_YEAR <- 2024; STATE <- "CA"; COUNTY <- "013"
stopifnot("No Census API key found" = nzchar(Sys.getenv("CENSUS_API_KEY")))

# Variables (codes verified at run time by the label printout below)
vars <- c(
  med_income = "B19013_001",
  pov_total  = "B17001_001", pov_below = "B17001_002",
  med_yr_built = "B25035_001",
  yb_total = "B25034_001", yb_1950s = "B25034_009", yb_1940s = "B25034_010", yb_1939 = "B25034_011",
  ten_total = "B25003_001", ten_renter = "B25003_003",
  unins_total = "S2701_C01_001", unins_n = "S2701_C04_001"
)
lab <- bind_rows(load_variables(ACS_YEAR, "acs5", cache = TRUE), load_variables(ACS_YEAR, "acs5/subject", cache = TRUE)) %>%
  filter(name %in% unname(vars)) %>% select(name, label)
message("CHECK these labels match the names we gave them:")
print(left_join(tibble(short = names(vars), name = unname(vars)), lab, by = "name"), n = 20, width = 200)

get_context <- function(geography, ...) {
  # ACS detailed tables and the subject table need separate calls
  det  <- get_acs(geography = geography, variables = vars[!str_starts(vars, "S")], year = ACS_YEAR, survey = "acs5", output = "wide", ...)
  subj <- get_acs(geography = geography, variables = vars[str_starts(vars, "S")],  year = ACS_YEAR, survey = "acs5", output = "wide", ...)
  left_join(det, select(subj, GEOID, starts_with("unins")), by = "GEOID") %>%
    mutate(
      poverty_pct   = 100 * pov_belowE / pov_totalE,
      pre1960_pct   = 100 * (yb_1950sE + yb_1940sE + yb_1939E) / yb_totalE,
      renter_pct    = 100 * ten_renterE / ten_totalE,
      uninsured_pct = 100 * unins_nE / unins_totalE
    )
}

# ---- (a) ZCTA level ------------------------------------------------------------------------------
ax <- c(Sys.glob(here("asthma-ed-visit-rates*")), Sys.glob(here("raw", "asthma-ed-visit-rates*")))[1]
asth <- read_excel(ax, col_types = "text")
names(asth) <- c("Year", "Zip", "visits", "rate", "age_group", "county")
zips <- asth %>% filter(county == "Contra Costa") %>% distinct(Zip) %>% dplyr::pull(Zip)
message("ZIPs in the CDPH file for Contra Costa: ", length(zips))
zc <- get_context("zcta", zcta = zips)
write_csv(zc, here("output", "acs_context_zcta_2024.csv"))
message("ZCTAs returned: ", nrow(zc), " (ZIPs without a ZCTA: ", paste(setdiff(zips, zc$GEOID), collapse = ", "), ")")

zb <- zctas(year = 2020, cb = TRUE)
idcol <- intersect(c("GEOID20", "ZCTA5CE20", "GEOID"), names(zb))[1]
zb <- zb %>% rename(GEOID = all_of(idcol)) %>% filter(GEOID %in% zips) %>% select(GEOID) %>%
  st_transform(3310) %>% st_simplify(dTolerance = 30) %>% st_transform(4326)
st_write(zb, here("output", "zcta_cc_2020.geojson"), delete_dsn = TRUE, quiet = TRUE)

# ---- (b) tract level and ring comparison ----------------------------------------------------------
tr <- get_context("tract", state = STATE, county = COUNTY)
w  <- read_csv(here("output", "acs_tenure_tracts_2024.csv"), show_col_types = FALSE) %>% select(GEOID, hu_share_in_ring)
tr <- tr %>% mutate(GEOID = as.character(GEOID)) %>% left_join(mutate(w, GEOID = as.character(GEOID)), by = "GEOID")
write_csv(tr, here("output", "acs_context_tracts_2024.csv"))

wmed <- function(x, w) { ok <- !is.na(x) & !is.na(w) & w > 0; x <- x[ok]; w <- w[ok]; o <- order(x); x <- x[o]; w <- w[o]; x[which(cumsum(w) >= sum(w) / 2)[1]] }
grp <- function(d, label, wt) {
  d <- d %>% mutate(wt = wt)
  tibble(group = label, tracts = sum(d$wt > 0),
         poverty_pct   = 100 * sum(d$pov_belowE * d$wt, na.rm = TRUE) / sum(d$pov_totalE * d$wt, na.rm = TRUE),
         pre1960_pct   = 100 * sum((d$yb_1950sE + d$yb_1940sE + d$yb_1939E) * d$wt, na.rm = TRUE) / sum(d$yb_totalE * d$wt, na.rm = TRUE),
         uninsured_pct = 100 * sum(d$unins_nE * d$wt, na.rm = TRUE) / sum(d$unins_totalE * d$wt, na.rm = TRUE),
         median_income_weighted_median_of_tracts = wmed(d$med_incomeE, d$ten_totalE * d$wt),
         median_year_built_weighted_median_of_tracts = wmed(d$med_yr_builtE, d$ten_totalE * d$wt))
}
summ <- bind_rows(
  grp(tr, "tracts with 50%+ of housing units in 3-mile ring", as.numeric(tr$hu_share_in_ring >= 0.5)),
  grp(tr, "tracts with under 10% of housing units in ring",   as.numeric(tr$hu_share_in_ring < 0.10)),
  grp(tr, "all Contra Costa tracts",                          rep(1, nrow(tr))))
print(summ, width = 200)
write_csv(summ, here("output", "acs_context_ring_summary.csv"))
message("NOTE: medians are weighted medians of tract medians (an approximation, not a true group median). ",
        "Poverty, pre-1960 housing and uninsured shares are summed counts. Margins of error are in the tract and ZCTA files.")
writeLines(capture.output(sessionInfo()), here("output", "sessionInfo_08.txt"))
