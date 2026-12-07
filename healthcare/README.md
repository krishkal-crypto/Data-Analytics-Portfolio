# Healthcare Enterprise Analytics

Compare reported excess readmission ratios across states and six conditions. The [public dashboard](dashboard.html) uses the [published aggregate mart](data/public-mart.csv). The [DuckDB SQL](sql/public.sql) models facilities and measures separately and benchmarks states within each measure.

## Data and interpretation

The CMS FY 2026 Hospital Readmissions Reduction Program file contains 18,330 facility–measure records. This release covers July 2021 through June 2024. The mart includes 11,720 numeric, positive ratios across 306 state–condition combinations. Ratios above 1 indicate predicted readmissions above the CMS expected rate. The share above 1 uses available ratios as its denominator. Each measure reports a state median, valid hospital count and state rank. Rank 1 is the highest median and ties share a rank. Missing and suppressed outcomes are excluded from the ratio calculations. The median does not pool case-level risk or estimate statewide patients readmitted. [CMS dataset and dictionary](https://data.cms.gov/provider-data/dataset/9n3s-kdb3)

Use counts alongside rankings to identify state–condition groups with enough observations for follow-up. The pipeline checks distinct facility–measure keys, valid-record coverage, the count above 1 and preservation of leading zeros in facility IDs.

## Power BI

Open [Readmissions.pbip](powerbi/Readmissions.pbip) in Power BI Desktop and refresh the public data. The project includes a report, a semantic model and DAX measures. Desktop refresh and visual rendering remain unverified.

Import the published CSV using [Power Query](powerbi/import.pq). Plot median ratios by state with a condition slicer and a reference line at 1. Recompute the share above 1 as `DIVIDE(SUM(Mart[above_expected]), SUM(Mart[reported_measures]))`. Keep medians and ranks at the original state–condition grain.
