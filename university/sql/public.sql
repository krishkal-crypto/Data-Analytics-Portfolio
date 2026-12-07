CREATE TABLE source AS
SELECT year, UNITID AS unit_id, EFALEVEL AS level_code, EFTOTLT AS headcount
FROM read_csv('.cache/enrollment.csv');

CREATE TABLE dim_institution AS SELECT 171146 AS unit_id, 'University of Michigan–Flint' AS institution;
CREATE TABLE dim_level AS
SELECT * FROM (VALUES (2, 'Undergraduate'), (12, 'Graduate')) AS d(level_code, level);
CREATE TABLE fact AS
SELECT year, unit_id, level_code, headcount
FROM source JOIN dim_institution USING(unit_id) JOIN dim_level USING(level_code)
WHERE headcount >= 0;

CREATE VIEW mart AS
WITH trends AS (
 SELECT f.year::VARCHAR AS period, d.level AS segment, f.headcount,
        lag(f.headcount) OVER history AS previous_headcount,
        sum(f.headcount) OVER (PARTITION BY f.year) AS campus_headcount,
        round(avg(f.headcount) OVER (
          PARTITION BY f.level_code ORDER BY f.year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 1) AS rolling_mean
 FROM fact f JOIN dim_level d USING(level_code)
 WINDOW history AS (PARTITION BY f.level_code ORDER BY f.year)
)
SELECT *, round(100.0 * (headcount / nullif(previous_headcount, 0) - 1), 2) AS yoy_pct,
       round(100.0 * headcount / nullif(campus_headcount, 0), 2) AS campus_share_pct
FROM trends;
