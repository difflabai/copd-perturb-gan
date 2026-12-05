"""Trace catalog identities to measured v17 inputs and reproduce arm contrasts."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ASSAY = HERE.parent / "functional_transfer"
FORMULATION = HERE.parent / "patient_outcomes" / "formulation.json"


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_panel():
    spec = json.loads((HERE / "panel.json").read_text())
    source = REPO / spec["catalog"]
    if sha(source) != spec["catalog_sha256"]:
        raise ValueError("catalog changed; review the nominated records")
    catalog = rows(source)
    assays = {name: rows(ASSAY / name) for name in spec["assay_tables"]}
    recipe = json.loads(FORMULATION.read_text())
    if sha(FORMULATION) != spec["alz_formulation_sha256"]:
        raise ValueError("ALZ reference changed")
    for variant in recipe["variants"]:
        for seed in recipe["seeds"]:
            fit = json.loads((ASSAY / "fits" / f"{variant}-{seed}.json").read_text())
            if (fit["variant"], fit["seed"], fit["release"], fit["updates"]) != (
                variant,
                seed,
                recipe["release"],
                recipe["updates"],
            ):
                raise ValueError("checkpoint configuration mismatch")
            for name, expected in fit["sha256"].items():
                path = FORMULATION if name == FORMULATION.name else ASSAY / name
                if sha(path) != expected:
                    raise ValueError(f"checkpoint input changed: {name}")
    panel = []
    for entry in spec["panel"]:
        name = entry["name"]
        rank = None
        if entry["role"] == "screen candidate":
            selected = [r for r in catalog if r[spec["name_column"]] == name]
            if len(selected) != 1:
                raise ValueError(f"ambiguous catalog identity: {name}")
            rank = selected[0][spec["rank_column"]]
        matches = []
        for table, records in assays.items():
            for record in records:
                if record["compound"].casefold() == name.casefold():
                    fields = (
                        "compound",
                        "point",
                        "proxy",
                        "target",
                        "primary",
                        "ridge",
                    )
                    matches.append(
                        {
                            "table": table,
                            **{k: record[k] for k in fields if k in record},
                        }
                    )
        panel.append({**entry, "catalog_rank": rank, "assay_rows": matches})
    return panel


def contrasts():
    results = []
    for row in rows(HERE / "clinical.csv"):
        active, control = (float(row[key]) for key in ("active", "control"))
        if row["active_n"] or row["control_n"]:
            raise ValueError("expected published summary measures")
        results.append(
            {
                "id": row["id"],
                "unit": row["difference_unit"],
                "active_minus_control": round(active - control, 3),
            }
        )
    return results


if __name__ == "__main__":
    output = {"panel": audit_panel(), "clinical_contrasts": contrasts()}
    (HERE / "audit.json").write_text(json.dumps(output, indent=2) + "\n")
