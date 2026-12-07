"""Acquire genuine UCI Online Retail II data and export a privacy-minimized BI fact table."""
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
import pandas as pd
import json

root = Path(__file__).resolve().parent
out = root / "generated"
out.mkdir(exist_ok=True)
archive = out / "online-retail-ii.zip"
urlretrieve("https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip", archive)
with ZipFile(archive) as z:
    name = next(n for n in z.namelist() if n.lower().endswith(".xlsx"))
    with z.open(name) as f:
        sheets = pd.read_excel(f, sheet_name=None, engine="openpyxl")
raw = pd.concat(sheets.values(), ignore_index=True)
raw.columns = raw.columns.str.strip()
df = raw.rename(columns={"Invoice":"invoice","StockCode":"stock_code","Description":"description","Quantity":"quantity","InvoiceDate":"invoice_date","Price":"unit_price","Country":"country"})
cols = ["invoice","stock_code","description","quantity","invoice_date","unit_price","country"]
df = df[cols].copy()
df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
for c in ["quantity","unit_price"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
valid = df.dropna(subset=["invoice","stock_code","invoice_date","quantity","unit_price"])
valid = valid[(valid.unit_price >= 0) & (valid.quantity != 0)].copy()
valid["net_sales"] = valid.quantity * valid.unit_price
valid["is_cancellation"] = valid.invoice.astype(str).str.upper().str.startswith("C")
valid.to_csv(out / "retail_fact.csv", index=False)
report = {"raw_rows":len(raw),"clean_rows":len(valid),"excluded_rows":len(raw)-len(valid),"net_sales":float(valid.net_sales.sum()),"source":"UCI Online Retail II"}
(out / "validation.json").write_text(json.dumps(report,indent=2))
print(report)
