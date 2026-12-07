"""Generate the Power BI project sources from the published marts."""
import csv
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
CONFIG = {
    "healthcare": ("Readmissions", "State", "Condition", "clusteredBarChart", {
        "Share above expected": ("DIVIDE(SUM(Mart[above_expected]), SUM(Mart[reported_measures]))", "0.0%"),
        "Median state-condition ratio": ("SELECTEDVALUE(Mart[median_ratio])", "0.0000"),
        "Reported facility measures": ("SUM(Mart[reported_measures])", "#,##0"),
    }),
    "finance": ("Banking", "Quarter", "State", "lineChart", {
        "Assets (USD thousands)": ("SUM(Mart[assets_kusd])", "#,##0"),
        "Quarterly income (USD thousands)": ("SUM(Mart[quarter_income_kusd])", "#,##0"),
        "Loan-to-deposit ratio": ("DIVIDE(SUM(Mart[loans_kusd]), SUM(Mart[deposits_kusd]))", "0.0%"),
    }),
    "ecommerce": ("Retail", "Month", "Market", "lineChart", {
        "Net recorded sales (GBP)": ("SUM(Mart[net_gbp])", "#,##0.00"),
        "Cancellation value (GBP)": ("SUM(Mart[cancellation_gbp])", "#,##0.00"),
        "Cancellation-value share": ("DIVIDE(SUM(Mart[cancellation_gbp]), SUM(Mart[sales_gbp]))", "0.0%"),
    }),
}


def write(path, schema, **document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"$schema": f"{SCHEMA}/{schema}/schema.json", **document}, indent=2) + "\n")


def projection(prop, kind):
    return {
        "field": {kind: {"Expression": {"SourceRef": {"Entity": "Mart"}}, "Property": prop}},
        "queryRef": f"Mart.{prop}",
        "nativeQueryRef": prop,
        "active": True,
    }


def visual(page, name, kind, roles, position):
    x, y, width, height, order = position
    write(page / "visuals" / name / "visual.json", "item/report/definition/visualContainer/2.0.0",
          name=name, position=dict(x=x, y=y, z=order, width=width, height=height, tabOrder=order),
          visual=dict(visualType=kind, query=dict(queryState={
              role: {"projections": fields} for role, fields in roles.items()
          }), drillFilterOtherVisuals=True))


def project(name, settings):
    title, period, segment, chart, measures = settings
    root = ROOT / name / "powerbi"
    report = root / f"{title}.Report"
    model = root / f"{title}.SemanticModel"
    definition = model / "definition"
    write(root / f"{title}.pbip", "pbip/pbipProperties/1.0.0", version="1.0",
          artifacts=[{"report": {"path": report.name}}], settings={"enableAutoRecovery": True})
    write(report / "definition.pbir", "item/report/definitionProperties/2.0.0", version="4.0",
          datasetReference={"byPath": {"path": f"../{model.name}"}})
    write(model / "definition.pbism", "item/semanticModel/definitionProperties/1.0.0",
          version="4.2", settings={})
    report_def = report / "definition"
    write(report_def / "version.json", "item/report/definition/versionMetadata/1.0.0", version="2.0.0")
    write(report_def / "report.json", "item/report/definition/report/1.0.0", themeCollection={},
          layoutOptimization="None")
    pages = report_def / "pages"
    page = pages / "overview"
    write(pages / "pages.json", "item/report/definition/pagesMetadata/1.0.0",
          pageOrder=["overview"], activePageName="overview")
    write(page / "page.json", "item/report/definition/page/2.0.0", name="overview",
          displayName=title, displayOption="FitToPage", height=720, width=1280)
    keys = list(measures)
    axis = "State" if name == "healthcare" else period
    visual(page, "segment_slicer", "slicer", {"Values": [projection(segment, "Column")]},
           (28, 28, 260, 162, 0))
    visual(page, "primary_metric", chart, {
        "Category": [projection(axis, "Column")],
        "Y": [projection(keys[0], "Measure")],
    }, (310, 28, 940, 335, 1))
    visual(page, "metric_details", "tableEx", {
        "Values": [projection(period, "Column"), projection(segment, "Column"),
                   *(projection(metric, "Measure") for metric in keys)]
    }, (28, 380, 1222, 306, 2))

    tables = definition / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    (definition / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1604\n")
    (definition / "model.tmdl").write_text(
        "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tdiscourageImplicitMeasures\n\nref table Mart\n"
    )
    with (ROOT / name / "data/public-mart.csv").open() as file:
        columns = next(csv.reader(file))
    lines = ["table Mart"]
    for label, (formula, format_string) in measures.items():
        lines.extend(["", f"\tmeasure '{label}' = {formula}", f"\t\tformatString: {format_string}"])
    for col in columns:
        label = {"period": period, "segment": segment}.get(col, col)
        if col == "period" and name == "finance":
            dtype = "dateTime"
        elif col in ("period", "segment"):
            dtype = "string"
        else:
            dtype = "double"
        lineage = uuid5(NAMESPACE_URL, f"portfolio/{name}/{col}")
        lines.extend(["", f"\tcolumn '{label}'", f"\t\tdataType: {dtype}",
                      f"\t\tsourceColumn: {col}", "\t\tsummarizeBy: none", f"\t\tlineageTag: {lineage}"])
    query = (root / "import.pq").read_text().splitlines()
    lines.extend(["", "\tpartition Mart = m", "\t\tmode: import", "\t\tsource =",
                  *("\t\t\t" + line for line in query)])
    (tables / "Mart.tmdl").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    for name, settings in CONFIG.items():
        project(name, settings)
