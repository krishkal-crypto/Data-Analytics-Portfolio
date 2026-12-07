# Public data upgrade: NCES IPEDS

Official source: https://nces.ed.gov/ipeds/use-the-data

## Acquisition and modeling
Download institutional characteristics, enrollment and graduation survey files for multiple years. Join on UNITID and collection year after aggregating each survey to institution-year grain. Keep suppressed values null; compare consistent cohorts.

## Validation gates
Record source release, download date, raw and cleaned row counts, missingness, key uniqueness at declared grain and reconciliation of totals. Keep raw data outside Git when large. Publish only permitted non-sensitive aggregates.

## Status
Source and migration design only. Full data has not been imported or validated. Existing monthly CSV is a synthetic prototype, not this public dataset. Native BI workbook pending.
