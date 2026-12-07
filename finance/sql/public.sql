CREATE TABLE source AS
SELECT strptime(REPDTE, '%Y%m%d')::DATE AS report_date,
       CERT AS cert, coalesce(nullif(STALP, ''), 'Unknown') AS state, ASSET AS assets,
       DEP AS deposits, LNLSNET AS loans, NETINC AS income_ytd
FROM read_csv('.cache/bank.csv', types={'REPDTE':'VARCHAR'});

CREATE TABLE dim_bank AS SELECT DISTINCT cert FROM source;
CREATE TABLE dim_quarter AS SELECT DISTINCT report_date FROM source;
CREATE TABLE fact AS
WITH prior AS (
 SELECT *, lag(income_ytd) OVER history AS prior_income,
        lag(report_date) OVER history AS prior_date
 FROM source
 WINDOW history AS (PARTITION BY cert ORDER BY report_date)
)
SELECT report_date, cert, state, assets, deposits, loans,
       CASE WHEN quarter(report_date) = 1 THEN income_ytd
            WHEN date_diff('quarter', prior_date, report_date) = 1 THEN income_ytd - prior_income END AS quarter_income
FROM prior;

CREATE VIEW mart AS
WITH snapshots AS (
 SELECT strftime(q.report_date, '%Y-%m-%d') AS period, f.state AS segment,
        sum(f.assets) AS assets_kusd, sum(f.deposits) AS deposits_kusd,
        sum(f.loans) AS loans_kusd, sum(f.quarter_income) AS quarter_income_kusd,
        count(*) AS banks, count(f.quarter_income) AS banks_with_quarter_income
 FROM fact f JOIN dim_bank USING(cert) JOIN dim_quarter q USING(report_date)
 GROUP BY 1, 2
)
SELECT *, round(100.0 * loans_kusd / nullif(deposits_kusd, 0), 2) AS loan_to_deposit_pct,
       round(100.0 * (assets_kusd / nullif(lag(assets_kusd) OVER
          (PARTITION BY segment ORDER BY period), 0) - 1), 2) AS asset_growth_pct
FROM snapshots;
