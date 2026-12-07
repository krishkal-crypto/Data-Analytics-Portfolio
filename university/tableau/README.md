# Tableau enrollment dashboard

Connect Tableau Desktop or Tableau Public to `../data/public-mart.csv` as a text file. Set `period` to a dimension and `segment` to a string dimension. Set `headcount`, `campus_headcount` and `rolling_mean` to numbers. The mart has one record per survey year and level.

1. Build an Enrollment Trend sheet with `period` on Columns, `SUM(headcount)` on Rows and `segment` on Color. Use a line mark.
2. Build a Campus Mix sheet using `period` on Columns, `AVG(campus_share_pct) / 100` on Rows and `segment` on Color. Format the calculation as a percentage.
3. Build a Year-over-Year sheet using `period` on Columns, `AVG(yoy_pct) / 100` on Rows and `segment` on Color. Format as a percentage. The 2019 value is blank because 2018 falls outside the study.
4. Put the three sheets on one dashboard and apply a `segment` filter to all worksheets using this source. The campus-share denominator should remain the total campus after filtering because the percentage is calculated in the mart.
5. Validate fall 2023 totals. Graduate enrollment is 1,379 and undergraduate enrollment is 4,751. Use `MAX(campus_headcount)` for a single-year campus total because it is repeated across levels.
