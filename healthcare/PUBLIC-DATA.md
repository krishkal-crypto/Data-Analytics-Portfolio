# Public data upgrade: CMS Medicare inpatient hospital provider and service

Official source: https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-provider-and-service

## Acquisition and modeling
Download full annual CSV releases; retain provider identifier, state, DRG, discharges and average Medicare payment. Grain: provider × DRG × year. Weighted payment = sum(discharges × average payment)/sum(discharges). Do not infer readmissions from this dataset.

## Validation gates
Record source release, download date, raw and cleaned row counts, missingness, key uniqueness at declared grain and reconciliation of totals. Keep raw data outside Git when large. Publish only permitted non-sensitive aggregates.

## Status
Source and migration design only. Full data has not been imported or validated. Existing monthly CSV is a synthetic prototype, not this public dataset. Native BI workbook pending.
