# E-commerce Business Intelligence

Analyze recorded sales activity from two years of transaction lines from a UK-based online retailer. Explore the [dashboard](dashboard.html), [monthly market mart](data/public-mart.csv) and [DuckDB SQL](sql/public.sql). Only monthly market aggregates are published.

The pipeline imports both UCI sheets, validates invoice line fields and derives month and market dimensions. Positive sales exclude cancellations and negative quantities. Cancellation value is the negative of the signed amount on flagged rows and reflects the source records. Net sales is the sum of signed line values. Invoice counts are distinct within market and month. Avoid adding them across markets where an invoice could appear in more than one market. The first and last dataset months have partial coverage. Month-over-month growth requires a contiguous month and positive prior net sales. These data describe recorded transactions and cancellations. They have no costs or settlement records. [Daqing Chen, Online Retail II, UCI Machine Learning Repository, CC BY 4.0](https://doi.org/10.24432/C5CG6D)

The pipeline checks the 1,067,371 source lines, reconciles clean line counts and net sales between the fact and mart, and verifies the gross-to-net identity.

## Power BI

Open [Retail.pbip](powerbi/Retail.pbip) in Power BI Desktop and refresh the public data. The project includes a report, a semantic model and DAX measures. Desktop refresh and visual rendering remain unverified.

Import the mart through [Power Query](powerbi/import.pq) and use the monthly date for the chart axis. Add a market slicer and measures for net sales, positive sales and cancellation value. Use `DIVIDE(SUM(Mart[cancellation_gbp]), SUM(Mart[sales_gbp]))` for the cancellation-value share of positive sales.
