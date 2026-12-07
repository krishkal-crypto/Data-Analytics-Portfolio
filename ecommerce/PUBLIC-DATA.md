# Public data upgrade: UCI Online Retail II

Official source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## Acquisition and modeling
Download both workbook sheets and append in Power Query. Remove customer identifiers from published outputs. Retain invoice date, stock code, quantity, unit price and country; distinguish cancellations and returns from gross sales. Grain: invoice line; do not deduplicate identical lines without evidence.

## Validation gates
Record source release, download date, raw and cleaned row counts, missingness, key uniqueness at declared grain and reconciliation of totals. Keep raw data outside Git when large. Publish only permitted non-sensitive aggregates.

## Status
Source and migration design only. Full data has not been imported or validated. Existing monthly CSV is a synthetic prototype, not this public dataset. Native BI workbook pending.
