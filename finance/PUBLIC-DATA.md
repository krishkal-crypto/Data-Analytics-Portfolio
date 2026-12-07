# Public data upgrade: FDIC BankFind financial reports

Official source: https://api.fdic.gov/banks/docs

## Acquisition and modeling
Download quarterly financial CSVs from https://banks.data.fdic.gov/bankfind-suite/bulkData/bulkDataDownload. Grain: bank certificate × reporting quarter. Analyze assets, deposits, net income and loan balances; use documented units and distinguish year-to-date income from quarterly flows.

## Validation gates
Record source release, download date, raw and cleaned row counts, missingness, key uniqueness at declared grain and reconciliation of totals. Keep raw data outside Git when large. Publish only permitted non-sensitive aggregates.

## Status
Source and migration design only. Full data has not been imported or validated. Existing monthly CSV is a synthetic prototype, not this public dataset. Native BI workbook pending.
