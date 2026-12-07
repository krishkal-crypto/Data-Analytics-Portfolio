"""Cache original publications locally and normalize containers for DuckDB."""
import csv
import io
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from zipfile import ZipFile

from openpyxl import load_workbook

CACHE = Path(".cache")
CMS = "https://data.cms.gov/provider-data/sites/default/files/resources/a171bc36c488d3e0dc33ec63abb469a6_1770163617/FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv"
FDIC = "https://banks.data.fdic.gov/api/financials"
UCI = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"


def download(url, name):
    path = CACHE / name
    if not path.exists():
        temporary = path.with_suffix(path.suffix + ".part")
        with urlopen(url, timeout=100) as response, temporary.open("wb") as out:
            shutil.copyfileobj(response, out)
        temporary.replace(path)
    return path


def healthcare():
    download(CMS, "hospital.csv")


def finance():
    fields = "CERT,STALP,ASSET,DEP,LNLSNET,NETINC,REPDTE"
    with (CACHE / "bank.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields.split(","))
        writer.writeheader()
        for period in ("0331", "0630", "0930", "1231"):
            offset = 0
            while True:
                date = f"2025{period}"
                query = urlencode(dict(filters=f"REPDTE:{date}", fields=fields,
                                      limit=1000, offset=offset, sort_by="CERT", sort_order="ASC"))
                batch = json.loads(download(f"{FDIC}?{query}", f"fdic-{date}-{offset}.json").read_text())
                records = [item["data"] for item in batch["data"]]
                writer.writerows({key: row.get(key) for key in writer.fieldnames} for row in records)
                offset += len(records)
                if offset >= batch["meta"]["total"]:
                    break
                if not records:
                    raise ValueError(f"FDIC pagination stopped at {date}/{offset}")


def ecommerce():
    if (CACHE / "retail.csv").exists():
        return
    with ZipFile(download(UCI, "retail.zip")) as archive:
        name = next(name for name in archive.namelist() if name.lower().endswith(".xlsx"))
        workbook = load_workbook(io.BytesIO(archive.read(name)), read_only=True, data_only=True)
        with (CACHE / "retail.tmp").open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("invoice", "stock_code", "quantity", "invoice_date", "unit_price", "country"))
            for sheet in workbook:
                rows = sheet.values
                columns = list(next(rows))
                positions = [columns.index(c) for c in ("Invoice", "StockCode", "Quantity", "InvoiceDate", "Price", "Country")]
                for row in rows:
                    writer.writerow(row[index] for index in positions)
        workbook.close()
    (CACHE / "retail.tmp").replace(CACHE / "retail.csv")


def university():
    with (CACHE / "enrollment.csv").open("w", newline="") as out:
        columns = ("UNITID", "EFALEVEL", "EFTOTLT")
        writer = csv.DictWriter(out, fieldnames=("year", *columns))
        writer.writeheader()
        for year in range(2019, 2024):
            name = f"EF{year}A"
            url = f"https://nces.ed.gov/ipeds/datacenter/data/{name}.zip"
            with ZipFile(download(url, f"{name}.zip")) as archive:
                member = next(n for n in archive.namelist() if n.upper() == f"{name}.CSV")
                with archive.open(member) as source:
                    for row in csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig", errors="replace")):
                        if row["UNITID"] == "171146":
                            writer.writerow(dict(year=year, **{key: row[key] for key in columns}))


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    projects = {f.__name__: f for f in (healthcare, finance, ecommerce, university)}
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda name: projects[name](), sys.argv[1:] or projects))
