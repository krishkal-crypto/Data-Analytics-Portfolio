# Hospital Operations & Readmissions

Independent portfolio case study | Power BI · SQL

## Objective
Monitor monthly volume, adverse-event rates and cost by department. Identify changes requiring operational review.

## Data
[Monthly CSV](data/monthly.csv): 48 synthetic aggregate records covering January–December 2025. No individual records or confidential data. Values are illustrative, not observed business outcomes.

## Analysis
[SQL script](sql/analysis.sql) defines the schema and calculates weighted event rates, segment totals and month-over-month volume changes. Import CSV after creating the table.

## Dashboard specification
Import CSV into Power BI. Use KPI cards for total admissions, readmissions, weighted event rate and cost; a monthly trend, segment comparison and month/segment filters. DAX measures: Total Volume = SUM('admissions'[admissions]); Total Events = SUM('admissions'[readmissions]); Event Rate = DIVIDE([Total Events], [Total Volume]); Total Value = SUM('admissions'[cost]). Rename imported table to admissions. Format Event Rate as percentage.

Native dashboard workbook not yet included. SQL has not been executed against a database.
