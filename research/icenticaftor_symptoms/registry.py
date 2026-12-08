"""Extract the prespecified week-12 contrasts from verified ClinicalTrials.gov records."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE, TARGET = "NCT04072887", "NCT04268823"
HASHES = {
    SOURCE: "7233136a53011921cb2722b4e52cae8900865f59d9aa90d8653349e3f4ebfff2",
    TARGET: "b5cf5490a1ae531038d341bc96efa00089ad510f348b632657336be5cf14b796",
}
CASA = ["cough_symptoms", "sputum_symptoms", "cough_impact", "sputum_impact"]
SGRQ = ["sgrq_total", "sgrq_symptoms", "sgrq_activity", "sgrq_impact"]
ENDPOINTS = CASA + SGRQ + ["fev1_ml"]


def results(trial, cache):
    path = cache / (trial + ".json")
    if path.exists():
        content = path.read_bytes()
    else:
        with urlopen(
            f"https://clinicaltrials.gov/api/v2/studies/{trial}", timeout=45
        ) as r:
            content = r.read()
    data = json.loads(content)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != HASHES[trial]:
        raise ValueError(f"Registry snapshot changed for {trial}")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return data["resultsSection"]


def table(df, name, write):
    data = df.to_csv(index=False, float_format="%.11g", lineterminator="\n").encode()
    path = HERE / name
    if write:
        path.write_bytes(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Cannot reproduce {path}")


def measures(record):
    return record["outcomeMeasuresModule"]["outcomeMeasures"]


def observations(measure, visit):
    groups = {g["id"]: g["title"] for g in measure["groups"]}
    denoms = {
        r["groupId"]: int(r["value"])
        for r in visit.get("denoms", measure["denoms"])[0]["counts"]
    }
    rows = []
    for item in visit["categories"][0]["measurements"]:
        ident = item["groupId"]
        name = groups[ident]
        dose = (
            0 if name == "Placebo" else int(re.fullmatch(r"QBW251 (\d+)\s*mg", name)[1])
        )
        rows.append(
            {
                "dose": dose,
                "n": denoms[ident],
                "value": float(item["value"]),
                "spread": float(item["spread"]) if "spread" in item else None,
            }
        )
    return pd.DataFrame(rows).set_index("dose")


def week12(record, trial):
    items = measures(record)
    rows = []
    indices = (5, 6, 0) if trial == SOURCE else (5, 4, 7)
    for index, family in zip(indices, ("casa", "sgrq", "fev1")):
        m = items[index]
        assert m["paramType"] == "LEAST_SQUARES_MEAN"
        for visit in m["classes"]:
            label = visit.get("title", "").lower()
            scale = 1
            if family == "fev1":
                assert "week 12" in (m["title"] + " " + m["timeFrame"]).lower()
                endpoint, scale = "fev1_ml", 1000
            elif "week 12" not in label:
                continue
            elif family == "casa":
                symptom = "cough" if "cough" in label else "sputum"
                endpoint = symptom + ("_symptoms" if "symptom" in label else "_impact")
            else:
                endpoint = next(e for e in SGRQ if e.split("_")[1] in label)
            vals = observations(m, visit)
            for dose, arm in vals.loc[vals.index.isin([25, 75, 150, 300])].iterrows():
                control = vals.loc[0]
                rows.append(
                    {
                        "endpoint": endpoint,
                        "dose": dose,
                        "active_n": int(arm.n),
                        "placebo_n": int(control.n),
                        "active": scale * arm.value,
                        "placebo": scale * control.value,
                        "effect": scale * (arm.value - control.value),
                    }
                )
    out = pd.DataFrame(rows)
    pivot = out.pivot(index="dose", columns="endpoint", values="effect")
    assert set(pivot.columns) == set(ENDPOINTS) and pivot.notna().all().all()
    assert list(pivot.index) == ([25, 75, 150, 300] if trial == SOURCE else [300])
    return out.sort_values(["dose", "endpoint"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    table(week12(results(SOURCE, a.cache), SOURCE), "source.csv", a.write)
