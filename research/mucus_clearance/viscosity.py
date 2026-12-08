"""Transfer a single-agent airway endpoint to a different compound, using observed cultures."""

import argparse
import re
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from lxml import etree

from public import document
from source import csv_file

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
PANELS = {
    "1C": ("nesolicaftor", "CFTR"),
    "2B": ("nesolicaftor", "BK"),
    "2D": ("nesolicaftor", "FRAP"),
    "2E": ("nesolicaftor", "beat"),
    "7A": ("telmisartan", "CFTR"),
    "7B": ("telmisartan", "BK"),
    "7C": ("telmisartan", "FRAP"),
}


def panel(cache, labels):
    with ZipFile(document(cache, "silswal_tables")) as zipped:
        doc = etree.fromstring(zipped.read("word/document.xml"))
    rows = []
    for table in doc.xpath("//w:tbl", namespaces=NS):
        data = [
            [
                " ".join("".join(cell.xpath(".//w:t/text()", namespaces=NS)).split())
                for cell in row.xpath("w:tc", namespaces=NS)
            ]
            for row in table.xpath("w:tr", namespaces=NS)
        ]
        key = data[0][0].removeprefix("Figure ")
        if key not in labels:
            continue
        drug, endpoint = PANELS[key]
        vals = []
        for line in data[2:6]:
            m = re.fullmatch(r"\s*(-?[\d.]+)\s*\(\s*([\d.]+)\s*\)", line[1])
            vals.append((line[0], float(m[1]), float(m[2])))
        assert (
            "Air" in vals[0][0]
            and "DMSO" in vals[0][0]
            and "CS" in vals[2][0]
            and "DMSO" in vals[2][0]
        )
        # The final contrast is the treated smoke group versus its own smoke vehicle.
        assert "REF" in data[-3][0] and "DMSO" in data[-3][0] and "CS" in data[-2][0]
        note = data[-1][0]
        n = re.search(
            r"(\d+)\s+(?:observations?|samples?)\s+from\s+(\d+)\s+(?:COPD\s+)?lungs?",
            note,
            re.IGNORECASE,
        )
        a, at, cs, ct = [v[1] for v in vals]
        record = {
            "panel": key,
            "drug": drug,
            "endpoint": endpoint,
            "air": a,
            "air_drug": at,
            "smoke": cs,
            "smoke_drug": ct,
            "recovered": (ct - cs) / (a - cs),
            "adjusted_p": data[-2][-1].split("*")[0].strip(),
            "model_coefficient": data[-2][-2],
            "model_notes": note,
        }
        for (label, _, sd), field in zip(
            vals, ["air", "air_drug", "smoke", "smoke_drug"]
        ):
            record[field + "_sd"] = sd
            record[field + "_n"] = int(re.search(r"\((\d+)\)", label)[1])
        record["model_lungs"] = int(n[2]) if n else None
        record["model_observations"] = int(n[1]) if n else None
        rows.append(record)
    assert len(rows) == len(labels)
    return pd.DataFrame(rows)


def inputs(cache):
    given = panel(cache, ["2D", "7A"]).set_index("panel")
    return pd.DataFrame(
        [
            ("nesolicaftor_viscosity", given.loc["2D", "recovered"]),
            ("telmisartan_CFTR", given.loc["7A", "recovered"]),
            ("no_recovery", 0.0),
            ("complete_recovery", 1.0),
        ],
        columns=["method", "forecast_recovered"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    if a.source_only:
        csv_file(inputs(a.cache), "viscosity_predictions.csv", a.write)
    else:
        table = panel(a.cache, list(PANELS))
        csv_file(table, "mucus_assays.csv", a.write)
        target = table.set_index("panel").loc["7C"]
        from source import HERE

        frozen = pd.read_csv(HERE / "viscosity_predictions.csv")
        frozen["predicted_half_time"] = target.smoke + frozen.forecast_recovered * (
            target.air - target.smoke
        )
        frozen["observed_half_time"] = target.smoke_drug
        frozen["observed_recovered"] = target.recovered
        frozen["error_half_time"] = frozen.predicted_half_time - target.smoke_drug
        csv_file(frozen, "viscosity_scores.csv", a.write)
