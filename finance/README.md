# Loan Portfolio Performance

Independent portfolio case study | Power BI · SQL

## Objective
Monitor monthly volume, adverse-event rates and balance by segment. Identify changes requiring operational review.

## Data
[Monthly CSV](data/monthly.csv): 48 synthetic aggregate records covering January–December 2025. No individual records or confidential data. Values are illustrative, not observed business outcomes.

## Analysis
[SQL script](sql/analysis.sql) defines the schema and calculates weighted event rates, segment totals and month-over-month volume changes. Import CSV after creating the table.

## Dashboard specification
Import CSV into Power BI. Use KPI cards for total loans, defaults, weighted event rate and balance; a monthly trend, segment comparison and month/segment filters. DAX measures: Total Volume = SUM('loans'[loans]); Total Events = SUM('loans'[defaults]); Event Rate = DIVIDE([Total Events], [Total Volume]); Total Value = SUM('loans'[balance]). Rename imported table to loans. Format Event Rate as percentage.

Native dashboard workbook not yet included. SQL has not been executed against a database.
