"""Score whole-person forecasts and audit discordant spirometry and CAT responses."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from feno_data import HERE, people, table
from predict_feno import PRIMARY
from scipy.stats import t


def mean_ci(a):
    a = np.asarray(a, float)
    margin = t.ppf(0.975, len(a) - 1) * a.std(ddof=1) / np.sqrt(len(a))
    return [a.mean(), a.mean() - margin, a.mean() + margin]


def clinical(d, write):
    records = d[
        [
            "feno",
            "fev1",
            "last_fev1",
            "pct",
            "last_pct",
            "cat",
            "last_cat",
            "litre_gain",
            "cat_gain",
        ]
    ].copy()
    records["ref_before"] = 100 * d.fev1 / d.pct
    records["ref_after"] = 100 * d.last_fev1 / d.last_pct
    records["ref_change_fraction"] = records.ref_after / records.ref_before - 1
    records["reference_flag"] = records.ref_change_fraction.abs() > 0.1
    table(records.reset_index(), "paired_outcomes.csv", write)
    rows = []
    for group, sel in {
        "all": np.ones(len(d), bool),
        "reference_consistent": ~records.reference_flag,
        "FeNO_36_to_50": d.feno <= 50,
        "FeNO_over_50": d.feno > 50,
        "eligible_CAT_at_least_2": d.cat >= 2,
    }.items():
        s = d.loc[sel]
        for cutoff in [0.1, 0.2]:
            air = s.litre_gain >= cutoff
            symptom = s.cat_gain >= 2
            rows.append(
                {
                    "group": group,
                    "people": len(s),
                    "airflow_threshold_litres": cutoff,
                    "both": (air & symptom).sum(),
                    "airflow_only": (air & ~symptom).sum(),
                    "symptoms_only": (~air & symptom).sum(),
                    "neither": (~air & ~symptom).sum(),
                    "cat_worsened": (s.cat_gain <= -2).sum(),
                    "cat_floor": (s.cat < 2).sum(),
                    "mean_litre_gain": s.litre_gain.mean(),
                    "median_litre_gain": s.litre_gain.median(),
                    "mean_cat_gain": s.cat_gain.mean(),
                    "median_cat_gain": s.cat_gain.median(),
                }
            )
    table(pd.DataFrame(rows), "response_counts.csv", write)
    for metric in ["litre_gain", "cat_gain"]:
        assert np.isfinite(d[metric]).all()
    summary = []
    for label, sel in [
        ("all", np.ones(len(d), bool)),
        ("reference_consistent", ~records.reference_flag),
    ]:
        for metric in ["litre_gain", "cat_gain"]:
            mean, lower, upper = mean_ci(d.loc[sel, metric])
            summary.append(
                {
                    "group": label,
                    "outcome": metric,
                    "n": sel.sum(),
                    "mean": mean,
                    "lower": lower,
                    "upper": upper,
                }
            )
    table(pd.DataFrame(summary), "mean_changes.csv", write)
    return records.reference_flag


def score(d, reference_flag, write):
    f = pd.read_csv(HERE / "forecasts.csv", float_precision="round_trip")
    held = d[d.fold >= 0]
    assert len(held) == 19 and set(f.case) == set(held.index)
    rows = []
    errors = {}
    consistent = ~reference_flag.loc[held.index].to_numpy()
    sensitivity = []
    for method, p in f.groupby("method", sort=False):
        p = p.set_index("case", verify_integrity=True).loc[held.index]
        assert (p.training_fold.to_numpy() == held.fold).all()
        loss = (p.prob_joint.to_numpy() - held.joint.to_numpy()) ** 2
        errors[method] = loss
        sensitivity.append(
            {
                "method": method,
                "held_people": consistent.sum(),
                "joint_events": held.joint.to_numpy()[consistent].sum(),
                "brier": loss[consistent].mean(),
            }
        )
        rows.append(
            {
                "method": method,
                "held_people": len(held),
                "joint_events": held.joint.sum(),
                "brier": loss.mean(),
                "mean_joint_probability": p.prob_joint.mean(),
                "fev1_mae_litres": abs(
                    p.litre_gain.to_numpy() - held.litre_gain
                ).mean(),
                "cat_mae_points": abs(p.cat_gain.to_numpy() - held.cat_gain).mean(),
            }
        )
    table(pd.DataFrame(rows), "model_scores.csv", write)
    table(pd.DataFrame(sensitivity), "reference_sensitivity.csv", write)
    ix = np.random.default_rng(226810).integers(len(held), size=(20000, len(held)))
    pairs = []
    for method in ["mean", "nearest5", "ridge_logistic", "unchanged"]:
        diff = errors[method] - errors[PRIMARY]
        lo, hi = np.quantile(diff[ix].mean(axis=1), [0.025, 0.975])
        pairs.append(
            {
                "comparator": method,
                "brier_improvement": diff.mean(),
                "lower": lo,
                "upper": hi,
            }
        )
    table(pd.DataFrame(pairs), "paired_model_scores.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = people(args.cache)
    flags = clinical(data, args.write)
    score(data, flags, args.write)
