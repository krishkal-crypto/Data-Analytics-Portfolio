# Enrollment & Student Success

Independent portfolio case study | Tableau · SQL

## Objective
Monitor monthly volume, adverse-event rates and credits by faculty. Identify changes requiring operational review.

## Data
[Monthly CSV](data/monthly.csv): 48 synthetic aggregate records covering January–December 2025. No individual records or confidential data. Values are illustrative, not observed business outcomes.

## Analysis
[SQL script](sql/analysis.sql) defines the schema and calculates weighted event rates, segment totals and month-over-month volume changes. Import CSV after creating the table.

## Dashboard specification
Import CSV into Tableau. Use KPI cards for total students, withdrawals, weighted event rate and credits; a monthly trend, segment comparison and month/segment filters. Tableau calculated field: SUM([withdrawals])/SUM([students]); format as percentage.

Native dashboard workbook not yet included. SQL has not been executed against a database.
