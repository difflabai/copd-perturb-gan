"""Evaluate documented quits in the independent nicotine-replacement trial."""

import argparse
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np

ROOT = Path(__file__).resolve().parent
VARIANTS = ("primary", "challenger")
COMPARATORS = ("raw", "half_year", "pooled", "persist")


def curves():
    digest = hashlib.sha256((ROOT / "development.json").read_bytes()).hexdigest()
    result = {}
    for variant in VARIANTS:
        by_seed = []
        for seed in [22, 251]:
            with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as weights:
                assert str(weights["source_sha256"]) == digest
                draws = weights["draws"]
                assert draws.shape == (2, 4096, 1) and np.isfinite(draws).all()
                by_seed.append(
                    [
                        weights["risk_750"],
                        weights["risk_1500"],
                        (draws > 0).mean(axis=(1, 2)),
                    ]
                )
        result[variant] = dict(
            zip(["750", "1500", "3000"], np.mean(by_seed, axis=0).tolist(), strict=True)
        )
    return result


def later_quits(arm):
    """Each row is an early status. Columns are later verified and unverified."""
    n, early, late, both = (
        arm[k] for k in ["participants", "month6", "month12", "both"]
    )
    counts = np.array([[both, early - both], [late - both, n - early - late + both]])
    if (counts < 0).any():
        raise ValueError("Inconsistent visit and joint counts")
    return counts


def brier(counts, probability):
    loses = np.column_stack(((1 - probability) ** 2, probability**2))
    return float((counts * loses).sum() / counts.sum())


def wilson(events, total):
    z = NormalDist().inv_cdf(0.975)
    p = events / total
    den = 1 + z * z / total
    middle = (p + z * z / (2 * total)) / den
    half = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return [middle - half, middle + half]


def paired_interval(arms, primary, raw):
    """Stratified participant bootstrap conditional on the four early-status counts."""
    rng = np.random.default_rng(20261207)
    changes = np.zeros(50000)
    total = sum(c.sum() for c in arms.values())
    for counts in arms.values():
        for (yes, no), p, r in zip(counts, primary, raw, strict=True):
            n = yes + no
            sampled = rng.binomial(n, yes / n, size=changes.size)
            changes += sampled * ((1 - p) ** 2 - (1 - r) ** 2) + (n - sampled) * (
                p * p - r * r
            )
    return np.quantile(changes / total, [0.025, 0.975]).tolist()


def score():
    source = json.loads((ROOT / "development.json").read_text())["groups"]
    observed = json.loads((ROOT / "observations.json").read_text())
    curve = curves()
    totals = np.array([row["total"] for row in source])
    events = np.array([row["documented_quit"] for row in source])
    raw = events / totals
    # For a two-state chain the square-root transition has off-diagonals
    # equal to the annual ones divided by 1 + sqrt(the second eigenvalue).
    k = 1 + sqrt(raw[0] - raw[1])
    half = np.array([1 - (1 - raw[0]) / k, raw[1] / k])
    matrix = np.column_stack((half, 1 - half))
    assert np.allclose((matrix @ matrix)[:, 0], raw)
    methods = {v: np.array(curve[v]["3000"]) for v in VARIANTS}
    methods.update(
        raw=raw,
        pooled=np.repeat(events.sum() / totals.sum(), 2),
        persist=np.array([1.0, 0.0]),
        half_year=half,
    )
    arms = {name: later_quits(arm) for name, arm in observed["ellerbeck"].items()}
    combined = sum(arms.values())
    results = {}
    for name, prob in methods.items():
        results[name] = {
            "conditional": prob.tolist(),
            "pooled_brier": brier(combined, prob),
            "arm_brier": {k: brier(c, prob) for k, c in arms.items()},
            "arm_quit_fraction": {
                k: float(c.sum(axis=1) @ prob / c.sum()) for k, c in arms.items()
            },
        }
    primary = results["primary"]
    late = []
    for row in observed["later_scanlon_paths"]:
        counts = np.array([row["early_abstinent"], row["early_smoking"]])
        assert (counts[:, 0] >= counts[:, 1:].sum(axis=1)).all()
        late.append(
            {
                "from_year": row["from_year"],
                "verified_fraction": (counts[:, 1] / counts[:, 0]).tolist(),
                "outside_branches": (counts[:, 0] - counts[:, 1:].sum(axis=1)).tolist(),
            }
        )
    active = observed["lhs_active_inhaler_percent"]
    early = active["year1_quit"] / 100
    sia = {
        name: float(np.array([early, 1 - early]) @ methods[name])
        for name in ["primary", "raw"]
    }
    sia["observed_year2"] = active["year2_quit"] / 100
    measured = observed["fev1_ml"]
    association = {k: g["quit"] - g["smoking"] for k, g in measured.items()}
    return {
        "learning_curve": curve,
        "arms": {k: counts.tolist() for k, counts in arms.items()},
        "observed_by_early_status": [
            {
                "later_quit": int(yes),
                "n": int(yes + no),
                "wilson_95": wilson(yes, yes + no),
            }
            for yes, no in combined
        ],
        "month12_quitters_without_month6_verification": float(
            combined[1, 0] / combined[:, 0].sum()
        ),
        "methods": results,
        "primary_minus_raw_95_conditional": paired_interval(
            arms, methods["primary"], raw
        ),
        "advances": all(
            results[k]["pooled_brier"] - primary["pooled_brier"] >= 0.005
            for k in COMPARATORS
        )
        and all(primary["arm_brier"][k] < results["raw"]["arm_brier"][k] for k in arms),
        "later_same_path": late,
        "other_lhs_arm": sia,
        "fev1_quit_minus_smoking_ml": association,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    output = json.dumps(score(), indent=2, allow_nan=False) + "\n"
    path = ROOT / "results.json"
    if args.write:
        path.write_text(output)
    elif output != path.read_text():
        raise ValueError("Recomputed model or clinical results differ")
    print(
        "Verified transition forecasts, independent Brier scores, intervals and lung-function contrasts"
    )
