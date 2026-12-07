-- Load monthly.csv into admissions using your SQL client's CSV import.
CREATE TABLE admissions (month DATE NOT NULL, department VARCHAR(80) NOT NULL, admissions INTEGER NOT NULL, readmissions INTEGER NOT NULL, cost DECIMAL(18,2) NOT NULL, PRIMARY KEY(month, department), CHECK (readmissions BETWEEN 0 AND admissions));
-- Run the following after import.
SELECT department, SUM(admissions) AS volume, SUM(readmissions) AS events, 100.0*SUM(readmissions)/NULLIF(SUM(admissions),0) AS event_rate, SUM(cost) AS total_value FROM admissions GROUP BY department;
WITH monthly AS (SELECT month,SUM(admissions) AS volume FROM admissions GROUP BY month), trend AS (SELECT *,LAG(volume) OVER(ORDER BY month) AS previous_volume FROM monthly) SELECT *,100.0*(volume-previous_volume)/NULLIF(previous_volume,0) AS mom_pct FROM trend ORDER BY month;
