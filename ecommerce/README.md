# Sales & Customer Intelligence

Independent portfolio case study | Power BI · SQL

## Objective
Monitor monthly volume, adverse-event rates and revenue by category. Identify changes requiring operational review.

## Data
[Monthly CSV](data/monthly.csv): 48 synthetic aggregate records covering January–December 2025. No individual records or confidential data. Values are illustrative, not observed business outcomes.

## Analysis
[SQL script](sql/analysis.sql) defines the schema and calculates weighted event rates, segment totals and month-over-month volume changes. Import CSV after creating the table.

## Dashboard specification
Import CSV into Power BI. Use KPI cards for total orders, returns, weighted event rate and revenue; a monthly trend, segment comparison and month/segment filters. DAX measures: Total Volume = SUM('sales'[orders]); Total Events = SUM('sales'[returns]); Event Rate = DIVIDE([Total Events], [Total Volume]); Total Value = SUM('sales'[revenue]). Rename imported table to sales. Format Event Rate as percentage.

Native dashboard workbook not yet included. SQL has not been executed against a database.
