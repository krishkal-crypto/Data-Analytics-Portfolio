CREATE TABLE source AS
SELECT "Facility ID" facility_id, "Facility Name" facility_name, State state,
       replace("Measure Name", 'READM-30-', '') AS raw_measure,
       try_cast("Excess Readmission Ratio" AS DOUBLE) AS ratio
FROM read_csv('.cache/hospital.csv', all_varchar=true);

CREATE TABLE dim_facility AS SELECT DISTINCT facility_id, facility_name, state FROM source;
CREATE TABLE dim_measure AS
SELECT DISTINCT raw_measure, replace(raw_measure, '-HRRP', '') AS measure FROM source;
CREATE TABLE fact AS
SELECT facility_id, raw_measure, ratio
FROM source
WHERE ratio IS NOT NULL AND ratio > 0;

CREATE VIEW mart AS
WITH measures AS (
 SELECT f.state AS period, m.measure AS segment, round(median(a.ratio), 4) AS median_ratio,
        count(*) AS reported_measures,
        count(*) FILTER (WHERE a.ratio > 1) AS above_expected,
        count(DISTINCT a.facility_id) AS hospitals
 FROM fact a JOIN dim_facility f USING(facility_id) JOIN dim_measure m USING(raw_measure)
 GROUP BY 1, 2
)
SELECT *, round(100.0 * above_expected / reported_measures, 2) AS above_expected_pct,
       dense_rank() OVER (PARTITION BY segment ORDER BY median_ratio DESC) AS state_rank
FROM measures;
