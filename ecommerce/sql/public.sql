CREATE TABLE source AS
SELECT invoice, stock_code, try_cast(quantity AS BIGINT) AS quantity,
       try_cast(invoice_date AS TIMESTAMP) AS ordered_at,
       try_cast(unit_price AS DECIMAL(18,4)) AS unit_price,
       coalesce(nullif(trim(country), ''), 'Unknown') AS country
FROM read_csv('.cache/retail.csv', all_varchar=true);

CREATE TABLE dim_market AS SELECT DISTINCT country FROM source;
CREATE TABLE dim_month AS SELECT DISTINCT date_trunc('month', ordered_at)::DATE AS month
FROM source WHERE ordered_at IS NOT NULL;
CREATE TABLE fact AS
SELECT upper(invoice) AS invoice, stock_code, quantity,
       date_trunc('month', ordered_at)::DATE AS month, country,
       quantity * unit_price AS amount,
       starts_with(upper(invoice), 'C') OR quantity < 0 AS cancellation
FROM source
WHERE invoice IS NOT NULL AND stock_code IS NOT NULL AND ordered_at IS NOT NULL
AND unit_price >= 0 AND quantity <> 0;

CREATE VIEW mart AS
WITH totals AS (
 SELECT strftime(m.month, '%Y-%m') AS period, d.country AS segment,
        sum(f.amount) AS net_gbp,
        coalesce(sum(f.amount) FILTER (WHERE NOT f.cancellation), 0) AS sales_gbp,
        coalesce(sum(-f.amount) FILTER (WHERE f.cancellation), 0) AS cancellation_gbp,
        count(DISTINCT f.invoice) FILTER (WHERE NOT f.cancellation) AS sales_invoices,
        count(*) AS valid_lines
 FROM fact f JOIN dim_market d USING(country) JOIN dim_month m USING(month)
 GROUP BY 1, 2
), prior AS (
 SELECT *, lag(net_gbp) OVER history AS previous_net,
        lag(period) OVER history AS previous_period
 FROM totals WINDOW history AS (PARTITION BY segment ORDER BY period)
)
SELECT * EXCLUDE(previous_net, previous_period),
       CASE WHEN date_diff('month', (previous_period || '-01')::DATE, (period || '-01')::DATE) = 1
                 AND previous_net > 0
            THEN round(100.0 * (net_gbp / previous_net - 1), 2) END AS mom_net_pct
FROM prior;
