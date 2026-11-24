# Data audit

Checks that the Topic 2 Philippine data is complete enough, and runs a simplified first test of the method on it.

## Steps

```
# 1. NOAA station list
curl -o isd-history.csv https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv

# 2. Download GSOD daily files for every Philippine station active 1991-2024 (AWS Open Data, about 115 MB)
python -I gsod_audit.py isd-history.csv .
#    -> raw/<year>/<station>.csv and results are written to ph_gsod_coverage.csv

# 3. Simplified joint-vs-marginal check on stations with at least 90% complete dewpoint
python -I ph_quickcheck.py . results/ph_quickcheck.csv
```

## Results (in `results/`)

| File | What it shows |
|---|---|
| `ph_gsod_coverage.csv` | 47 Philippine stations active 1991-2024: share of the 12,419 days with valid temperature, dewpoint and wind speed |
| `ph_quickcheck.csv` | 31 stations with at least 90% complete dewpoint: coupling, observed and chance-level disagreement, excess, and each rule's flag rate in 2011-2024 |

## Summary

- 31 stations have at least 90% complete temperature and dewpoint, and 16 have at least 95%. Together that is 366,557 station-days; the smallest station has 11,210 days.
- The joint rule beats chance at 28 of the 31 stations. The excess rises with temperature-dewpoint coupling (rank correlation 0.73).
- Caution: in 2011-2024 some stations flag far from the 5% calibrated on 1991-2010 (Iba 0.7%, Dumaguete 24%). This points to station changes over time. The full study will screen for these breaks and cross-check each station against ERA5 reanalysis at the same location.

This check is simplified: 2 variables, one chance shuffle method, and 10 shuffles per station. It is not the final analysis.
