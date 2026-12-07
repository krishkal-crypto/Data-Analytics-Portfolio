"""Generate the UM–Flint Tableau workbook from the enrollment mart schema."""
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "textscan.enrollment"
CSV = "public-mart.csv"
DASHBOARD = "UM–Flint Enrollment"
FIELDS = {
    "period": ("Fall year", "integer", "dimension", "ordinal"),
    "segment": ("Student level", "string", "dimension", "nominal"),
    "headcount": ("Enrollment", "integer", "measure", "quantitative"),
    "yoy_pct": ("Annual growth (%)", "real", "measure", "quantitative"),
    "campus_share_pct": ("Campus enrollment share (%)", "real", "measure", "quantitative"),
}


def add(parent, tag, text=None, **attrs):
    node = SubElement(parent, tag, {key.replace("_", "-"): str(value) for key, value in attrs.items()})
    node.text = text
    return node


def column(parent, key):
    caption, datatype, role, kind = FIELDS[key]
    return add(parent, "column", caption=caption, datatype=datatype, name=f"[{key}]", role=role, type=kind)


def instance(parent, key, derivation, prefix, suffix):
    kind = FIELDS[key][3]
    name = f"[{prefix}:{key}:{suffix}]"
    add(parent, "column-instance", column=f"[{key}]", derivation=derivation, name=name, pivot="key", type=kind)
    return f"[{SOURCE}].{name}"


def identifier(parent, label):
    uuid = str(uuid5(NAMESPACE_URL, f"portfolio/um-flint/{label}")).upper()
    add(parent, "simple-id", uuid="{" + uuid + "}")


def sheet(parent, name, metric, mark, number):
    sheet_node = add(parent, "worksheet", name=name, number=number)
    table = add(sheet_node, "table")
    view = add(table, "view")
    add(add(view, "datasources"), "datasource", name=SOURCE)
    dependencies = add(view, "datasource-dependencies", datasource=SOURCE)
    for key in ("period", "segment", metric):
        column(dependencies, key)
    period = instance(dependencies, "period", "None", "none", "ok")
    segment = instance(dependencies, "segment", "None", "none", "nk")
    value = instance(dependencies, metric, "Sum" if metric == "headcount" else "Avg",
                     "sum" if metric == "headcount" else "avg", "qk")
    add(view, "aggregation", value="true")
    add(table, "style")
    pane = add(add(table, "panes"), "pane")
    add(add(pane, "view"), "breakdown", value="auto")
    add(pane, "mark", **{"class": mark, "type": mark})
    add(add(pane, "encodings"), "color", column=segment)
    add(table, "rows", value)
    add(table, "cols", period)
    identifier(sheet_node, name)
    add(sheet_node, "worksheet-number", number=number)


def build():
    workbook = Element("workbook", {"version": "26.1", "original-version": "26.1", "source-platform": "win",
                                    "source-build": "0.0.0 (0000.0.0.0)"})
    source = add(add(workbook, "datasources"), "datasource", name=SOURCE, caption="IPEDS enrollment",
                 inline="true", version="26.1")
    connection = add(source, "connection", **{"class": "textscan", "directory": "../data",
                                               "filename": CSV, "password": ""})
    relation = add(connection, "relation", name=CSV, table=f"[{CSV}]", type="table")
    columns = add(relation, "columns", character_set="UTF-8", header="yes", locale="en_US",
                  separator=",")
    positions = {"period": 0, "segment": 1, "headcount": 2, "yoy_pct": 6, "campus_share_pct": 7}
    for key, ordinal in positions.items():
        add(columns, "column", datatype=FIELDS[key][1], name=key, ordinal=ordinal)
    metadata = add(connection, "metadata-records")
    for key, ordinal in positions.items():
        record = add(metadata, "metadata-record", **{"class": "column"})
        for tag, value in (("remote-name", key), ("local-name", f"[{key}]"), ("parent-name", f"[{CSV}]"),
                           ("remote-alias", key), ("ordinal", str(ordinal)), ("local-type", FIELDS[key][1]),
                           ("aggregation", "Sum" if key == "headcount" else "Count"), ("contains-null", "true")):
            add(record, tag, value)
    for key in FIELDS:
        column(source, key)

    worksheets = add(workbook, "worksheets")
    charts = [("Fall Enrollment", "headcount", "Line"), ("Enrollment Share", "campus_share_pct", "Bar"),
              ("Year-over-Year Growth", "yoy_pct", "Bar")]
    for number, (name, metric, mark) in enumerate(charts, start=1):
        sheet(worksheets, name, metric, mark, number)

    dashboard = add(add(workbook, "dashboards"), "dashboard", name=DASHBOARD)
    add(dashboard, "size", minwidth=1120, maxwidth=1120, minheight=760, maxheight=760)
    zones = add(dashboard, "zones")
    layout = add(zones, "zone", id=1, x=0, y=0, w=100000, h=100000, type_v2="layout-basic")
    for index, (name, x, y, w, h) in enumerate([
        (charts[0][0], 1000, 1000, 98000, 54500),
        (charts[1][0], 1000, 56500, 48000, 42500),
        (charts[2][0], 51000, 56500, 48000, 42500),
    ], start=2):
        add(layout, "zone", name=name, id=index, x=x, y=y, w=w, h=h)
    identifier(dashboard, "dashboard")
    window = add(add(workbook, "windows"), "window", **{"class": "dashboard", "name": DASHBOARD})
    viewpoints = add(window, "viewpoints")
    for name, _, _ in charts:
        add(viewpoints, "viewpoint", name=name)

    add(window, "active", id=2)
    identifier(window, "window")
    explain = add(workbook, "explain-data", enabled_for_viewer="false", extreme_values_enabled_for_all="false")
    add(explain, "explanation-types")

    indent(workbook)
    target = ROOT / "university/tableau/UM-Flint-Enrollment.twb"
    ElementTree(workbook).write(target, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    build()
