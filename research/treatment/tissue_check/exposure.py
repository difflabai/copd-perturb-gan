"""Bound the value of better exposure information in the A549 series."""

import argparse
from itertools import combinations

import numpy as np
import pandas as pd

from tissue import STUDY, VIEWS, emit, read

NAMES = {
    "CHEMBL714": "albuterol",
    "CHEMBL1370": "budesonide",
    "CHEMBL1473": "fluticasone propionate",
    "CHEMBL64391": "itraconazole",
    "CHEMBL1263": "salmeterol",
}
# Healthy volunteers, oral parent only, means and SD in micrograms/mL.
# https://pmc.ncbi.nlm.nih.gov/articles/PMC521869/ Tables 1 and 2
FLUID = [
    (4, 5, 0.3, 0.3),
    (8, 6, 0.3, 0.3),
    (12, 5, 0.5, 0.7),
    (16, 5, 0.3, 0.3),
    (24, 5, 0.2, 0.1),
]
MW = 705.65


def bounds(key, base):
    yield {"scenario": "free blood reference", "ceiling": base}
    if key == "CHEMBL64391":
        for hour, n, avg, sd in FLUID:
            yield {
                "scenario": "lining fluid total",
                "hour": hour,
                "people": n,
                "mean_ug_ml": avg,
                "sd_ug_ml": sd,
                "ceiling": 1000 * avg / MW,
            }
    if key == "CHEMBL1473":
        # Decades to test sensitivity. No digitized data or measured free concentrations.
        for cap in (0.001, 0.01, 0.1, 1.0):
            yield {"scenario": "illustrative airway bound", "ceiling": cap}
    yield {"scenario": "no limit", "ceiling": np.nan}


def series(rows, cap, cut):
    a = rows if pd.isna(cap) else rows[rows.pert_dose.le(cap)]
    a = a.sort_values("pert_dose")
    pairs = []
    for x, y in combinations(a.itertuples(), 2):
        if y.pert_dose < 2 * x.pert_dose:
            continue
        row = {
            "lo": x.pert_dose,
            "hi": y.pert_dose,
            "plates_lo": x.plates,
            "plates_hi": y.plates,
            "repeated": min(x.plates, y.plates) >= 2,
            "growth_clear": x.growth == y.growth == "clear",
            "growth_lo": x.growth,
            "growth_hi": y.growth,
        }
        for v, low in zip(VIEWS, ["lowest", "pg_lowest"], strict=True):
            row[v + "_aggregate"] = min(getattr(x, v), getattr(y, v))
            row[v + "_minimum"] = min(
                row[v + "_aggregate"], getattr(x, low), getattr(y, low)
            )
            row[v + "_over"] = row[v + "_minimum"] > cut[v]
        row["both"] = row["direct_over"] and row["separate_over"]
        pairs.append(row)
    multi = [r for r in pairs if r["repeated"]]
    tab = {
        "levels": len(a),
        "repeat_levels": int(a.plates.ge(2).sum()),
        "eligible_pairs": len(pairs),
        "repeat_pairs": len(multi),
        "direct": sum(r["direct_over"] for r in multi),
        "separate": sum(r["separate_over"] for r in multi),
        "both": sum(r["both"] for r in multi),
        "growth_clear": sum(r["growth_clear"] for r in multi),
        "all_clear": sum(r["growth_clear"] and r["both"] for r in multi),
        "best_direct": max((r["direct_minimum"] for r in multi), default=np.nan),
        "best_separate": max((r["separate_minimum"] for r in multi), default=np.nan),
    }
    return pairs, tab


def run(check):
    if STUDY != "copd":
        raise ValueError("Lung comparisons only")
    parents = read("parent_levels/current.csv").set_index("key")
    mat = read("available_peaks/material.csv")
    x = read("individual_wells/levels.csv.gz")
    cutoff = read("individual_wells/cutoffs.csv").set_index("view").loc[VIEWS, "cutoff"]
    out = []
    all_pairs = []
    for key, name in NAMES.items():
        data = x[x.key.eq(key)]
        if (
            not parents.index.is_unique
            or parents.at[key, "name"] != name
            or set(data.name) != {name}
            or not data.pert_dose.is_unique
            or set(mat.loc[mat.key.eq(key), "decision"]) != {"consistent"}
        ):
            raise ValueError("Parent mismatch")
        ref = parents.at[key, "free_peak_min_uM"]
        if not ref > 0:
            raise ValueError("Check blood reference")
        for bound in bounds(key, ref):
            pairs, tab = series(data, bound["ceiling"], cutoff)
            out.append(dict(name=name, key=key, **bound, **tab))
            if bound["scenario"] == "no limit":
                all_pairs.extend(dict(name=name, key=key, **r) for r in pairs)
    results = pd.DataFrame(out)
    emit("exposure.csv", results, check)
    emit("pairs.csv", pd.DataFrame(all_pairs), check)
    print(
        results[
            [
                "name",
                "scenario",
                "ceiling",
                "repeat_pairs",
                "direct",
                "both",
                "growth_clear",
                "best_direct",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
