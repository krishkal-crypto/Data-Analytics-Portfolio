-- Load monthly.csv into loans using your SQL client's CSV import.
CREATE TABLE loans (month DATE NOT NULL, segment VARCHAR(80) NOT NULL, loans INTEGER NOT NULL, defaults INTEGER NOT NULL, balance DECIMAL(18,2) NOT NULL, PRIMARY KEY(month, segment), CHECK (defaults BETWEEN 0 AND loans));
-- Run the following after import.
SELECT segment, SUM(loans) AS volume, SUM(defaults) AS events, 100.0*SUM(defaults)/NULLIF(SUM(loans),0) AS event_rate, SUM(balance) AS total_value FROM loans GROUP BY segment;
WITH monthly AS (SELECT month,SUM(loans) AS volume FROM loans GROUP BY month), trend AS (SELECT *,LAG(volume) OVER(ORDER BY month) AS previous_volume FROM monthly) SELECT *,100.0*(volume-previous_volume)/NULLIF(previous_volume,0) AS mom_pct FROM trend ORDER BY month;
