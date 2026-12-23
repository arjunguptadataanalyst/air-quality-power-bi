"""Checks on the Power BI text files. These do not run DAX: Power BI Desktop does that."""
import csv
import json
import re

from kpis import DATA

POWER_BI = DATA.parent / "powerbi"
MODEL = POWER_BI / "AirQuality.SemanticModel" / "definition"
REPORT = POWER_BI / "AirQuality.Report" / "definition"


def read_model():
    """Return {table: {fields}} and {measure: DAX} from the TMDL files."""
    fields, dax = {}, {}
    for path in (MODEL / "tables").glob("*.tmdl"):
        text = path.read_text(encoding="utf-8")
        table = re.search(r"^table (.+)$", text, re.M).group(1).strip("'")
        names = re.findall(r"^\t(?:column|measure) ('[^']+'|[^\s=]+)", text, re.M)
        fields[table] = {name.strip("'") for name in names}
        for name, body in re.findall(r"^\tmeasure '([^']+)' =\n((?:\t{3}.*\n|\n)+)", text, re.M):
            dax[name] = body
    return fields, dax


def find_fields(node):
    """Yield (table, field) for every field that a visual uses."""
    if isinstance(node, dict):
        source = node.get("Expression", {}) if "Property" in node else {}
        entity = source.get("SourceRef", {}).get("Entity")
        if entity:
            yield entity, node["Property"]
        for value in node.values():
            yield from find_fields(value)
    elif isinstance(node, list):
        for value in node:
            yield from find_fields(value)


def test_every_field_in_a_visual_exists_in_the_model():
    fields, _ = read_model()
    used = set()
    for path in REPORT.glob("pages/*/visuals/*/visual.json"):
        for table, field in find_fields(json.loads(path.read_text(encoding="utf-8"))):
            assert field in fields.get(table, set()), f"{path.parent.name}: {table}[{field}]"
            used.add(field)
    assert "Average PM2.5" in used


def test_every_reference_in_the_dax_exists():
    fields, dax = read_model()
    assert len(dax) == len(fields["Key Measures"]) - 1  # all measures parsed; one placeholder column
    for name, body in dax.items():
        for quoted, plain, field in re.findall(r"(?:'([^']+)'|\b([A-Za-z]+))?\[([^\]@]+)\]", body):
            table = quoted or plain or "Key Measures"
            assert field in fields.get(table, set()), f"{name}: {table}[{field}]"


def test_power_bi_and_python_use_the_same_cities():
    text = (MODEL / "tables" / "City.tmdl").read_text(encoding="utf-8")
    in_model = re.findall(r'\{(\d+), "([^"]+)", "([^"]+)", ([\d.]+), ([\d.]+)\}', text)
    with open(DATA / "cities.csv", newline="", encoding="utf-8") as f:
        assert in_model == [tuple(row) for row in list(csv.reader(f))[1:]]


def test_no_table_uses_the_reserved_name_measures():
    # Power BI Desktop refuses to open a model with a table called "Measures".
    fields, _ = read_model()
    assert "measures" not in {table.lower() for table in fields}


def test_table_columns_are_not_marked_active():
    # "active" marks a drill level. In a table visual it hides every other column.
    for path in REPORT.glob("pages/*/visuals/*/visual.json"):
        visual = json.loads(path.read_text(encoding="utf-8"))["visual"]
        if visual["visualType"] == "tableEx":
            columns = visual["query"]["queryState"]["Values"]["projections"]
            assert not any(column.get("active") for column in columns), path.parent.name
