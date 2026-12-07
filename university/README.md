# University of Michigan–Flint Enrollment

This master's-level portfolio reconstruction uses public institutional totals to study changes in campus size and the mix of undergraduate and graduate students. It is inspired by Krishna's graduate work at UM–Flint and uses independently reproduced analysis.

The [interactive dashboard](dashboard.html), [CSV mart](data/public-mart.csv) and [DuckDB SQL](sql/public.sql) cover five fall surveys from 2019 to 2023. The mart has two enrollment categories per year. It calculates student-level headcounts, year-over-year change, share of total campus enrollment and a trailing mean over up to three available surveys. The two category totals reconcile to the IPEDS campus total each year. [IPEDS reported data for UM–Flint](https://nces.ed.gov/ipeds/reported-data/171146)

Campus headcount declined from 7,297 in fall 2019 to 5,985 in fall 2022, then rose to 6,130 in fall 2023. From 2022 to 2023, undergraduate enrollment rose by 142 and graduate enrollment rose by three. The 2019–2023 comparison shows how a smaller undergraduate population can increase the graduate share of campus enrollment even when graduate headcount falls. These public snapshots measure enrollment. They do not track individual students or establish the causes of changes.

## Tableau

Download and open the [packaged Tableau workbook](tableau/UM-Flint-Enrollment.twbx). It includes the enrollment CSV. Tableau Desktop rendering remains unverified.

Use [the Tableau field and dashboard setup](tableau/README.md) with the published CSV. It describes level filters, the trend view and percent formatting.
