# Retail BI implementation
Import generated/retail_fact.csv from acquire.py. Set invoice and stock_code to text, quantity to whole number, unit_price and net_sales to decimal, invoice_date to datetime, is_cancellation to boolean. Create a date-only transaction_date column.
Create Calendar = CALENDAR(MIN(retail_fact[transaction_date]), MAX(retail_fact[transaction_date])) and mark as date table. Relate Calendar[Date] 1:* retail_fact[transaction_date], single direction.
Create measures individually from measures.dax.
Page 1: executive overview — net sales, gross sales, orders, return value rate; monthly sales trend and country breakdown.
Page 2: product and returns — stock code sales, return value by product, country and month filters.
Use GBP for currency, avoid customer-level claims because customer IDs are excluded. Partial first and last months should be flagged. Validate total sales against validation.json and reconcile gross and net sales with cancellations and negative lines.
Status: implementation instructions and measure definitions; native PBIX not generated or tested.
