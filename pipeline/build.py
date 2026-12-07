"""Run the SQL marts, reconcile public data, and build portable dashboards."""
import csv
from decimal import Decimal
import json
from pathlib import Path

import duckdb

BASE = Path(__file__).resolve().parent.parent
PROJECTS = {
    "healthcare": ("Healthcare Enterprise Analytics", "CMS FY 2026 HRRP", "State", "Condition", [
        ("above_expected_pct", "Reported ratios above 1", "%"), ("median_ratio", "Median excess readmission ratio", ""),
        ("reported_measures", "Reported hospital measures", ""), ("hospitals", "Reporting hospitals", ""),
        ("state_rank", "State rank by median ratio", "")]),
    "finance": ("Banking and Financial Analytics", "FDIC BankFind, 2025", "Quarter end", "State", [
        ("assets_kusd", "Assets", "USD thousands"), ("deposits_kusd", "Deposits", "USD thousands"),
        ("loans_kusd", "Net loans", "USD thousands"), ("quarter_income_kusd", "Quarterly net income", "USD thousands"),
        ("loan_to_deposit_pct", "Net loans to deposits", "%"), ("banks", "Reporting banks", ""),
        ("banks_with_quarter_income", "Banks with quarterly income", ""), ("asset_growth_pct", "Asset growth", "%")]),
    "ecommerce": ("E-commerce Business Intelligence", "UCI Online Retail II, Dec 2009–Dec 2011",
                  "Month", "Market", [
        ("net_gbp", "Net recorded sales", "GBP"), ("sales_gbp", "Positive sales", "GBP"),
        ("cancellation_gbp", "Cancellation and negative quantity value", "GBP"),
        ("sales_invoices", "Sales invoices", ""), ("valid_lines", "Valid invoice lines", ""),
        ("mom_net_pct", "Monthly net sales growth", "%")]),
    "university": ("University of Michigan–Flint Enrollment", "NCES IPEDS Fall Enrollment, 2019–2023",
                   "Fall survey year", "Student level", [
        ("headcount", "Enrollment", "students"), ("yoy_pct", "Year-over-year enrollment change", "%"),
        ("campus_share_pct", "Share of campus enrollment", "%"), ("rolling_mean", "Rolling enrollment mean", "students")]),
}

CHECKS = {
    "healthcare": [
        "SELECT count(*) = 18330 FROM source",
        "SELECT count(*) = count(DISTINCT (facility_id, raw_measure)) FROM source",
        "SELECT (SELECT count(*) FROM fact) = (SELECT sum(reported_measures) FROM mart)",
        "SELECT (SELECT count(*) FROM fact WHERE ratio > 1) = (SELECT sum(above_expected) FROM mart)",
        "SELECT count(*) = 1 FROM (SELECT DISTINCT facility_id FROM source WHERE facility_id = '010001')",
    ],
    "finance": [
        "SELECT count(*) = count(DISTINCT (cert, report_date)) AND count(DISTINCT report_date) = 4 AND count(*) > 16000 FROM fact",
        "SELECT count(assets) = count(*) AND count(deposits) = count(*) AND count(loans) = count(*) FROM fact",
        "SELECT (SELECT sum(assets) FROM fact) = (SELECT sum(assets_kusd) FROM mart)",
        "SELECT sum(quarter_income) = max(income_ytd) FILTER (WHERE quarter(report_date) = 4) FROM fact JOIN source USING(cert,report_date) GROUP BY cert HAVING count(quarter_income) = 4",
    ],
    "ecommerce": [
        "SELECT count(*) = 1067371 FROM source",
        "SELECT (SELECT count(*) FROM fact) = (SELECT sum(valid_lines) FROM mart)",
        "SELECT (SELECT sum(amount) FROM fact) = (SELECT sum(net_gbp) FROM mart)",
        "SELECT bool_and(net_gbp = sales_gbp - cancellation_gbp) FROM mart",
    ],
    "university": [
        "SELECT count(*) = 10 AND count(DISTINCT (year,level_code)) = 10 FROM fact",
        "SELECT bool_and(report.total = subtotals.total) AND count(*) = 5 FROM (SELECT year, headcount AS total FROM source WHERE level_code=1) report JOIN (SELECT year,sum(headcount) AS total FROM fact GROUP BY year) subtotals USING(year)",
        "SELECT headcount = 1379 AND campus_headcount = 6130 FROM mart WHERE period = '2023' AND segment = 'Graduate'",
    ],
}


def normalize(value):
    return float(value) if isinstance(value, Decimal) else value


def build(project):
    project_path = BASE / project
    with duckdb.connect() as db:
        db.execute((project_path / "sql/public.sql").read_text())
        checks = CHECKS[project] + [
            "SELECT count(*) = count(DISTINCT (period,segment)) AND count(*) > 0 FROM mart"
        ]
        for query in checks:
            result = db.execute(query).fetchall()
            if not result or any(row != (True,) for row in result):
                raise ValueError(f"{project} failed validation: {query} ({result[:8]})")
        counts = {name: db.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
                  for name in ("source", "fact", "mart")}
        data = db.execute("SELECT * FROM mart ORDER BY period, segment")
        columns = [item[0] for item in data.description]
        rows = [[normalize(value) for value in row] for row in data.fetchall()]

    output = project_path / "data/public-mart.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)

    title, source, period, segment, metrics = PROJECTS[project]
    payload = json.dumps(dict(columns=columns, rows=rows, metrics=metrics, period=period, segment=segment),
                         ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (BASE / "pipeline/dashboard.html").read_text()
    page = template.replace("{{TITLE}}", title).replace("{{SOURCE}}", source).replace("{{PAYLOAD}}", payload)
    (project_path / "dashboard.html").write_text(page)
    return dict(counts=counts, checks=checks)


if __name__ == "__main__":
    import os
    import sys

    os.chdir(BASE)
    for name in sys.argv[1:] or PROJECTS:
        report = build(name)
        print(name, json.dumps(report, ensure_ascii=False))
