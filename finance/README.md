# Banking and Financial Analytics

Compare assets, deposits, net loans and earnings by reporting state across four 2025 quarters. The [dashboard](dashboard.html), [CSV mart](data/public-mart.csv) and [DuckDB SQL](sql/public.sql) use FDIC financial filings.

Each record represents a bank certificate and reporting quarter. Balance-sheet values are quarter-end snapshots in thousands of U.S. dollars. Compare quarters individually for stocks. Quarterly net income is the difference between consecutive year-to-date amounts for the same institution. First-quarter income equals its reported year-to-date value. A missing previous filing leaves later quarterly income unavailable. The dashboard includes coverage for that metric. State describes the institution's reporting location. It does not identify where customers or deposits originated. [FDIC BankFind API](https://api.fdic.gov/banks/docs)

The pipeline verifies bank–quarter uniqueness, checks asset totals against the output and reconciles each complete bank's quarterly net income to its year-end year-to-date filing. Compare state asset growth and loan-to-deposit ratios alongside reporting-bank counts because the mix of institutions can change.

## Power BI

Open [Banking.pbip](powerbi/Banking.pbip) in Power BI Desktop and refresh the public data. The project includes a report, a semantic model and DAX measures. Desktop refresh and visual rendering remain unverified.

Import the [Power Query connector](powerbi/import.pq) and use quarter and state slicers. Plot quarterly income and balance-sheet values in separate charts. For cross-state rollups within one quarter, use `DIVIDE(SUM(Mart[loans_kusd]), SUM(Mart[deposits_kusd]))` and format as a percentage.
