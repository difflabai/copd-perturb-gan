"""Form source-only predictions for both exercise change and serious adverse events."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
VARIANTS = ("primary", "challenger")
METRICS = ("mean", "median", "gain30")
SEEDS = (22, 251)


def walk_forecasts(fold):
    panel = np.genfromtxt(ROOT / "pilot.csv", delimiter=",", names=True)
    t = panel[panel["fold"] != fold]
    x = t["baseline"]
    y = t["week16"] - x
    split = np.median(x)
    groups = (x > split).astype(int)
    slope, intercept = np.polyfit(x, y, 1)
    out = {}
    for name in ("zero", "pooled", "group"):
        responses = (
            [[0]] * 2
            if name == "zero"
            else [y if name == "pooled" else y[groups == j] for j in (0, 1)]
        )
        out[name] = {
            "mean": [float(np.mean(d)) for d in responses],
            "median": [float(np.median(d)) for d in responses],
            "gain30": [float(np.mean(np.asarray(d) >= 30)) for d in responses],
        }
    for var in VARIANTS:
        samples = []
        for seed in SEEDS:
            with np.load(ROOT / "weights" / f"walk{fold}-{var}-{seed}.npz") as w:
                assert w["train_sha256"] == hashlib.sha256(t.tobytes()).hexdigest()
                assert w["cutoff"] == split
                assert np.array_equal(w["training_markers"], t["id"])
                samples.append(
                    w["draws"].astype(float) * float(w["sd"]) + float(w["mean"])
                )
        draws = np.concatenate(samples, axis=1)
        out[var] = {
            "mean": draws.mean(axis=1).tolist(),
            "median": np.median(draws, axis=1).tolist(),
            "gain30": (draws >= 30).mean(axis=1).tolist(),
        }
    return {
        "cutoff": float(split),
        "forecasts": out,
        "regression": {
            "slope": float(slope),
            "intercept": float(intercept),
            "residuals": (y - (intercept + slope * x)).tolist(),
        },
        "training_low_fraction": float(np.mean(groups == 0)),
    }


def safety_forecasts():
    t = np.genfromtxt(
        ROOT / "increase.csv", delimiter=",", names=True, dtype=None, encoding="utf-8"
    )
    assert t["arm"].tolist() == ["treprostinil", "placebo"]
    out = {
        "empirical": (t["serious"] / t["total"]).tolist(),
        "pooled": np.repeat(t["serious"].sum() / t["total"].sum(), 2).tolist(),
    }
    for var in VARIANTS:
        for r in ["hard", "soft"]:
            vals = []
            for seed in SEEDS:
                with np.load(ROOT / "weights" / f"safety-{var}-{seed}.npz") as w:
                    vals.append(w[f"{r}_3000"].astype(float))
            out[f"{var}_{r}"] = np.mean(vals, axis=0).tolist()
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = (
        json.dumps(
            {"walk": walk_forecasts(-1), "safety": safety_forecasts()},
            sort_keys=True,
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )
    target = ROOT / "forecasts.json"
    if args.write:
        target.write_text(result)
    else:
        assert target.read_text() == result
    print("Verified all source-only walking and safety forecasts.")
