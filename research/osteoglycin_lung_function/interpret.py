"""Quantify recruitment coverage, donor-level marker uncertainty and culture provenance."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from inputs import HERE, inputs, save_csv
from openpyxl import load_workbook
from scipy.stats import rankdata


def rank_interval(x, y, rng):
    order = rng.integers(0, len(x), size=(5000, len(x)))
    ranks = [rankdata(v[order], axis=1) for v in [x, y]]
    a, b = [r - r.mean(axis=1, keepdims=True) for r in ranks]
    corr = (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    return np.quantile(corr, [0.025, 0.975])


def clinical_checks():
    df = pd.read_csv(HERE / "clinical.csv")
    target = df.loc[~df.calibration & df.fev1_post.notna()]
    rows = []
    bounds = []
    rng = np.random.default_rng(8918)
    for p, t in [("pooled", target), *target.groupby("platform")]:
        low = t.quartile.eq(0)
        severe = t.fev1_post.lt(50)
        rows.append(
            (
                p,
                len(t),
                severe.sum(),
                low.sum(),
                (low & severe).sum(),
                (~low & severe).sum(),
            )
        )
        if p != "pooled":
            bounds.append(
                (p, *rank_interval(t.ogn.to_numpy(), t.fev1_post.to_numpy(), rng))
            )
    return (
        pd.DataFrame(
            rows,
            columns=[
                "platform",
                "donors",
                "fev1_below_50",
                "selected",
                "selected_below_50",
                "omitted_below_50",
            ],
        ),
        pd.DataFrame(
            bounds, columns=["platform", "spearman_ci_low", "spearman_ci_high"]
        ),
    )


def cell_checks():
    rows = []
    for series in ("GSE173896", "GSE136831"):
        data = pd.read_csv(HERE / f"{series}_fibroblasts.csv")
        groups = {
            "COPD": (data.disease == "COPD")
            & (data.smoking_history.eq("yes") if series == "GSE136831" else True),
            "smoking_controls": (data.disease == "Control")
            & data.smoking_history.eq("yes"),
        }
        if series == "GSE136831":
            groups["all_controls_age40"] = (data.disease == "Control") & data.age.ge(40)
        for threshold in (10, 20):
            for k, sel in groups.items():
                t = data.loc[sel & data.fibroblasts.ge(threshold)]
                rows.append(
                    (
                        series,
                        k,
                        threshold,
                        sel.sum(),
                        len(t),
                        t.ogn_per_10k.median(),
                        t.ogn_per_10k.min(),
                        t.ogn_per_10k.max(),
                        t.captured_fibroblast_percent.median(),
                    )
                )
    return pd.DataFrame(
        rows,
        columns=[
            "series",
            "group",
            "minimum_cells",
            "available_donors",
            "eligible_donors",
            "median_ogn_per_10k",
            "min_ogn",
            "max_ogn",
            "median_fibroblast_percent",
        ],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    enroll, corr = clinical_checks()
    cells = cell_checks()
    for table, name in (
        (enroll, "exploratory_selection.csv"),
        (corr, "airflow_uncertainty.csv"),
        (cells, "cell_comparisons.csv"),
    ):
        save_csv(table, name, a.write)
    wb = load_workbook(
        inputs(a.cache, "clinical_supplement.xlsx"), read_only=True, data_only=True
    )
    try:
        header, _, values, missing = wb.active.values
        details = {
            k.strip(): {"value": v, "missing_note": m}
            for k, v, m in zip(header, values, missing)
        }
    finally:
        wb.close()
    r = pd.read_csv(HERE / "regions.csv")
    coefficients = pd.read_csv(HERE / "within_lung.csv").query("copd == 1")
    deficient = r.loc[r.notes.eq("alpha1-antitrypsin deficiency"), "donor"].unique()
    assert len(deficient) == 1
    region = {}
    for key, g in [
        ("all", coefficients),
        ("without_known_AATD", coefficients.loc[~coefficients.donor.isin(deficient)]),
    ]:
        vals = g.rho.to_numpy()
        signs = np.array(list(itertools.product([-1, 1], repeat=len(vals))))
        extreme = int(np.sum((signs * vals).mean(axis=1) <= vals.mean() + 1e-12))
        region[key] = {
            "lungs": len(g),
            "mean_rho": round(vals.mean(), 8),
            "negative_correlations": int((vals < 0).sum()),
            "mean_slice_partial_rho": round(g.slice_partial_rho.mean(), 8),
            "directional_extremes": extreme,
            "enumerations": len(signs),
        }
    path = HERE / "source_and_region_checks.json"
    value = (
        json.dumps(
            {"supplementary_data_7": details, "regional": region},
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    if a.write:
        path.write_text(value)
    else:
        assert path.read_text() == value


if __name__ == "__main__":
    main()
