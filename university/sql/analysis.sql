-- Load monthly.csv into enrollment using your SQL client's CSV import.
CREATE TABLE enrollment (month DATE NOT NULL, faculty VARCHAR(80) NOT NULL, students INTEGER NOT NULL, withdrawals INTEGER NOT NULL, credits DECIMAL(18,2) NOT NULL, PRIMARY KEY(month, faculty), CHECK (withdrawals BETWEEN 0 AND students));
-- Run the following after import.
SELECT faculty, SUM(students) AS volume, SUM(withdrawals) AS events, 100.0*SUM(withdrawals)/NULLIF(SUM(students),0) AS event_rate, SUM(credits) AS total_value FROM enrollment GROUP BY faculty;
WITH monthly AS (SELECT month,SUM(students) AS volume FROM enrollment GROUP BY month), trend AS (SELECT *,LAG(volume) OVER(ORDER BY month) AS previous_volume FROM monthly) SELECT *,100.0*(volume-previous_volume)/NULLIF(previous_volume,0) AS mom_pct FROM trend ORDER BY month;
