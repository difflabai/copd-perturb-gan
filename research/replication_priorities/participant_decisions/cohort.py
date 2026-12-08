"""Rebuild aggregate cells from the original, checksummed participant release."""

import argparse
import csv
import hashlib
import io
import sys
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table

URL = "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0254425.s002&type=supplementary"
SHA = "49b5b7ec37df3eeddbdb5f7aed4fddc63c45d56323184ffbbc95b0ea35a9d828"
DIAG = "Previous_Respiratory_Diagnosis_Asthma_TRUE_Means_Asthma_FALSE_Means_COPD"
OUT = "Treatment_Outcome_Based_on_Readmission_or_Need_of_Additional_Steroids_or_Antibiotics_F_Means_Failure_S_Means_Success"


def symptom_benchmark(rows, write):
    """Fit two published symptom features on asthma with a fixed unit ridge penalty."""
    x = np.array(
        [
            [float(r["VAS_Breathlessness"]), float(r["VAS_Sputum_Purulence"])]
            for r in rows
        ]
    )
    y = np.array([{"S": 0, "F": 1}[r[OUT]] for r in rows])
    train = np.array([r[DIAG].lower() == "true" for r in rows])
    x = (x - x[train].mean(axis=0)) / x[train].std(axis=0)
    x = np.column_stack([np.ones(len(rows)), x])
    xt, yt = x[train], y[train]
    penalty = np.diag([0.0, 1.0, 1.0])
    beta = np.zeros(3)
    for _ in range(50):
        p = 1 / (1 + np.exp(-(xt @ beta)))
        gradient = xt.T @ (p - yt) + penalty @ beta
        if np.max(abs(gradient)) < 1e-10:
            break
        hessian = (xt.T * (p * (1 - p))) @ xt + penalty
        beta -= np.linalg.solve(hessian, gradient)
    else:
        raise ValueError("Symptom benchmark failed to converge")
    forecast = 1 / (1 + np.exp(-(x[~train] @ beta)))
    observed = y[~train]
    pairs = forecast[observed == 1, None] - forecast[observed == 0]
    auc = np.mean((pairs > 0) + 0.5 * (pairs == 0))
    loss_difference = (forecast - observed) ** 2 - (yt.mean() - observed) ** 2
    rng = np.random.default_rng(251)
    indices = rng.integers(len(observed), size=(5000, len(observed)))
    limits = np.quantile(loss_difference[indices].mean(axis=1), [0.025, 0.975])
    table(
        HERE / "symptom_comparison.csv",
        [
            "brier_difference_from_development_prevalence",
            "fixed_fit_bootstrap_lower95",
            "fixed_fit_bootstrap_upper95",
        ],
        [[f"{v:.8f}" for v in (loss_difference.mean(), *limits)]],
        write,
    )
    table(
        HERE / "symptom_model.csv",
        [
            "training_n",
            "evaluation_n",
            "observed_risk",
            "forecast_risk",
            "brier",
            "auc",
        ],
        [
            [
                sum(train),
                len(observed),
                *[
                    f"{v:.8f}"
                    for v in (
                        observed.mean(),
                        forecast.mean(),
                        np.mean((forecast - observed) ** 2),
                        auc,
                    )
                ],
            ]
        ],
        write,
    )


def records(raw, write):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    symptom_benchmark(rows, write)
    sub = Counter()
    for r in rows:
        cohort = {"true": "development", "false": "evaluation"}[r[DIAG].lower()]
        high = float(r["Eosinophils"]) >= 0.3
        eos = "high eos" if high else "lower eos"
        prior = (
            "prior admission"
            if int(r["Number of hospital admissions in previous 12 months"]) > 0
            else "no prior admission"
        )
        event = {"F": 1, "S": 0}[r[OUT]]
        before = r[
            "Systemic corticosteroids in week prior to exacerbation admission"
        ].lower()
        received = r["Systemic corticosteroids given at exacerbation"].lower()
        if before not in ("true", "false") or received not in ("true", "false"):
            raise ValueError("Unknown corticosteroid status")
        sub[cohort, eos, before, received, event] += 1
        yield cohort, eos + " / " + prior, eos, eos, event
    table(
        HERE / "steroid_exposure.csv",
        [
            "cohort",
            "eosinophils",
            "prior_week_steroids",
            "acute_steroids",
            "failure",
            "n",
        ],
        [[*key, v] for key, v in sorted(sub.items())],
        write,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--source", type=Path, help="Optional local copy of the published supplement"
    )
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urlopen(URL, timeout=45) as stream:
            raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError(
            "Published data differ from the version specified in the analysis"
        )
    cells = Counter()
    for cohort, profile, simple, alternative, event in records(raw, args.write):
        cells[cohort, profile, simple, alternative, event] += 1
    keys = sorted({c[:4] for c in cells})
    data = [
        [*key, cells[key + (1,)], cells[key + (0,)] + cells[key + (1,)]] for key in keys
    ]
    table(
        HERE / "cells.csv",
        ["cohort", "profile", "simple", "alternative", "events", "n"],
        data,
        args.write,
    )
    labels = sorted({key[1] for key in keys if key[0] == "development"})
    dev = []
    for profile in labels:
        matched = [r for r in data if r[0] == "development" and r[1] == profile]
        dev.append([profile, sum(r[4] for r in matched), sum(r[5] for r in matched)])
    table(HERE / "development.csv", ["profile", "events", "n"], dev, args.write)


if __name__ == "__main__":
    main()
