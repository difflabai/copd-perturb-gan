"""Secondary checks using previously defined alternative disease comparisons."""

import argparse
from pathlib import Path

import pandas as pd

from locked_wells import verify
from project import PLATE, group, matrix, project, treatment
from roster import REPOS, read
from tables import LEVEL, emit, frame


def axis(x, d, study):
    columns = d.columns[3:]
    if study == "copd":
        if len(columns) != 6:
            raise ValueError("Need all six")
        data = pd.DataFrame({c: project(x, d[c].to_numpy()) for c in columns})
        m = data.median(axis=1)
        n = data.gt(0).sum(axis=1)
        data["median"] = m
        data["positive"] = n
        data["consistent"] = (m > 0.05) & (n >= 5)
        return data
    if study == "osteo":
        z = project(x, d.external.to_numpy())
        return pd.DataFrame({"external": z, "consistent": z > 0.05})
    raise ValueError("No second RNA direction in this project")


def run(cache, study, root, check):
    folder = root / "individual_wells"
    verify(folder)
    w = read(cache / "wells.csv")
    w = w[w.study.eq(study) & w.role.eq("listed")].copy().reset_index(drop=True)
    d = frame(root / "repurpose/contrasts.csv.gz")
    z = matrix(cache, "instances", w.sample_id, d.gene)
    plates, x = treatment(w, z, w.qc_pass.eq(1))
    measured, y = group(plates, x, LEVEL)
    t = measured.join(axis(y, d, study))
    per = plates[PLATE].join(axis(x, d, study))
    k = (
        per.groupby(LEVEL)
        .consistent.agg(["size", "sum"])
        .reset_index()
        .rename(columns={"size": "plates", "sum": "consistent_plates"})
    )
    summary = t.merge(k, on=LEVEL, validate="1:1")
    known = frame(folder / "levels.csv.gz")
    summary = summary.merge(
        known[
            LEVEL + ["name", "direct", "separate", "adjusted_direct", "score", "growth"]
        ],
        on=LEVEL,
        validate="1:1",
    )
    emit(folder / "other_views.csv.gz", summary, check)
    emit(folder / "other_plates.csv.gz", per, check)
    print(study, len(t), int(t.consistent.sum()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--check", action="store_true")
    p = parser.parse_args()
    for site in ["copd", "osteo"]:
        run(p.cache, site, REPOS[site], p.check)
