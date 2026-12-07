-- PostgreSQL; normalize annual CMS provider/service releases to these fields before import.
CREATE TABLE hospital_stage (report_year integer, provider_id text, state text, drg text, discharges integer, avg_medicare_payment numeric(18,2));
CREATE VIEW hospital_kpi AS SELECT report_year,state,drg,SUM(discharges) AS discharges,COUNT(DISTINCT provider_id) AS providers,SUM(discharges*avg_medicare_payment)/NULLIF(SUM(discharges) FILTER(WHERE avg_medicare_payment IS NOT NULL),0) AS weighted_payment FROM hospital_stage WHERE discharges>0 GROUP BY 1,2,3;
SELECT report_year,provider_id,drg,COUNT(*) FROM hospital_stage GROUP BY 1,2,3 HAVING COUNT(*)>1;
WITH y AS (SELECT report_year,state,SUM(discharges) AS volume FROM hospital_kpi GROUP BY 1,2), t AS (SELECT *,LAG(volume) OVER(PARTITION BY state ORDER BY report_year) AS prior_volume FROM y) SELECT *,100.0*(volume-prior_volume)/NULLIF(prior_volume,0) AS growth_pct FROM t;
