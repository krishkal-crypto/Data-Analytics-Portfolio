-- PostgreSQL; aggregate each IPEDS survey to institution-year before loading.
CREATE TABLE institution_year (unitid integer, report_year integer, state text, sector text, enrollment integer, cohort integer, graduates integer, PRIMARY KEY(unitid,report_year));
CREATE VIEW education_kpi AS SELECT report_year,state,sector,SUM(enrollment) AS enrollment,COUNT(*) AS institutions,100.0*SUM(graduates) FILTER(WHERE cohort>0)/NULLIF(SUM(cohort) FILTER(WHERE graduates IS NOT NULL AND cohort>0),0) AS graduation_pct FROM institution_year GROUP BY 1,2,3;
SELECT * FROM institution_year WHERE graduates>cohort OR enrollment<0 OR cohort<0;
WITH t AS (SELECT *,LAG(enrollment) OVER(PARTITION BY unitid ORDER BY report_year) AS prior_enrollment FROM institution_year) SELECT unitid,report_year,enrollment,100.0*(enrollment-prior_enrollment)/NULLIF(prior_enrollment,0) AS growth_pct FROM t;
