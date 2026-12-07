-- Load monthly.csv into sales using your SQL client's CSV import.
CREATE TABLE sales (month DATE NOT NULL, category VARCHAR(80) NOT NULL, orders INTEGER NOT NULL, returns INTEGER NOT NULL, revenue DECIMAL(18,2) NOT NULL, PRIMARY KEY(month, category), CHECK (returns BETWEEN 0 AND orders));
-- Run the following after import.
SELECT category, SUM(orders) AS volume, SUM(returns) AS events, 100.0*SUM(returns)/NULLIF(SUM(orders),0) AS event_rate, SUM(revenue) AS total_value FROM sales GROUP BY category;
WITH monthly AS (SELECT month,SUM(orders) AS volume FROM sales GROUP BY month), trend AS (SELECT *,LAG(volume) OVER(ORDER BY month) AS previous_volume FROM monthly) SELECT *,100.0*(volume-previous_volume)/NULLIF(previous_volume,0) AS mom_pct FROM trend ORDER BY month;
