"""After-the-fact lower bounds for the fixed assessment. Never used for forecasting."""

import argparse
import json

import numpy as np
import pandas as pd
from conditional_eval import CHECKS, TARGET, P, c, inputs
from conditional_eval import original as a
from scipy.optimize import minimize_scalar
from survival import ARMS, HORIZONS, save, split, training

PLAN = "9a929e14df406cf0b53d68f01c837e851fa553b7"


def optimum(event, weight):
    event = np.asarray(event, dtype=float)
    weight = np.asarray(weight, dtype=float)
    if (
        not event.shape == weight.shape
        or event.ndim != 1
        or not np.isin(event, [0, 1]).all()
        or not np.isfinite(weight).all()
        or (weight < 0).any()
        or not weight.sum() > 0
    ):
        raise ValueError("Invalid weighted indicator")
    mean = float(np.average(event, weights=weight))

    def objective(p):
        return float(np.sum(weight * (event - p) ** 2))

    loss = objective(mean)
    r = minimize_scalar(
        objective, bounds=(0, 1), method="bounded", options={"xatol": 1e-12}
    )
    if not r.success or not 0 <= mean <= 1 or abs(r.x - mean) > 1e-6:
        raise ValueError("Numerical optimizer disagrees")
    np.testing.assert_allclose(
        [r.fun, weight.sum() * mean * (1 - mean)], loss, atol=1e-10, rtol=1e-11
    )
    return mean, loss


def groups(data):
    folds = split(data)
    x = []
    for k in range(3):
        train = training(data, k, "full")
        for h in HORIZONS:
            prev = []
            for arm, name in enumerate(ARMS):
                selected = (folds == k) & data.arm.eq(arm).to_numpy()
                held = data.loc[selected]
                event, w, _ = a.weights(held, h, train[train.arm == arm])
                prev.append((event, w))
                x.append((k, h, name, event, w))
            outcome, weight = map(np.concatenate, zip(*prev, strict=True))
            x.append((k, h, "both", outcome, weight))
    return x


def solve(data, forecasts, summary):
    by = []
    for fold, h, arm, e, w in groups(data):
        p, loss = optimum(e, w)
        by.append(
            {
                "fold": fold,
                "day": h,
                "arm": arm,
                "people": len(e),
                "weight": w.sum(),
                "best_in_sample": p,
                "min_sum": loss,
            }
        )
    q = pd.DataFrame(by)
    q["grouping"] = np.where(q.arm.eq("both"), "combined", "separate")
    totals = q.groupby(["grouping", "day"]).people.sum()
    if len(q) != 18 or not totals.eq(len(data)).all():
        raise ValueError("Changed risk set")
    risks = q.pivot(index=["fold", "arm"], columns="day", values="best_in_sample")
    q["monotone"] = [
        risks.loc[(r.fold, r.arm), 700] >= risks.loc[(r.fold, r.arm), 365]
        for r in q.itertuples()
    ]
    lower = q.groupby("grouping").min_sum.sum() / (2 * len(data))
    if not 0 <= lower.separate <= lower.combined + 1e-14:
        raise ValueError("Incorrect nesting")
    curves = []
    for h in HORIZONS:
        x = forecasts[c.KEYS + [f"risk{h}"]].rename(columns={f"risk{h}": "p"})
        x = x.merge(
            q[q.day.eq(h) & ~q.arm.eq("both")],
            on=["fold", "arm"],
            validate="m:1",
            how="left",
        )
        if x.weight.isna().any() or not x.p.between(0, 1).all():
            raise ValueError("Missing forecast")
        x["excess"] = x.weight * (x.p - x.best_in_sample) ** 2
        curves.append(x)
    raw = pd.concat(curves, ignore_index=True)
    checks = raw.groupby(["size", "model", "day"], as_index=False).agg(
        error=("min_sum", "sum"), distance=("excess", "sum"), people=("people", "sum")
    )
    if not checks.people.eq(len(data)).all():
        raise ValueError("Incomplete model")
    checks["minimum"] = checks.error / len(data)
    checks["excess"] = checks.distance / len(data)
    scores = summary.set_index(["size", "model"], verify_integrity=True)
    for tag, v in checks.groupby("day"):
        comp = scores.loc[pd.MultiIndex.from_frame(v[["size", "model"]]), f"brier{tag}"]
        np.testing.assert_allclose(
            v.minimum + v.excess, comp.to_numpy(), atol=2e-14, rtol=0
        )
    full = checks.groupby(["size", "model"])[["minimum", "excess"]].mean()
    if not full.index.equals(scores.sort_index().index):
        raise ValueError("Model count")
    np.testing.assert_allclose(
        full.minimum.to_numpy(), lower.separate, rtol=0, atol=1e-14
    )
    summary = full.join(scores.average, validate="1:1")
    np.testing.assert_allclose(
        summary.minimum + summary.excess, summary.average, atol=2e-14, rtol=0
    )
    summary["best_possible_gain"] = 1 - summary.minimum / summary.average
    summary["threshold"] = summary.average * 0.95
    summary["possible"] = summary.threshold >= summary.minimum
    summary["required"] = summary.index.get_level_values("model").isin(CHECKS)
    summary["combined_minimum"] = lower.combined
    summary["group_gap"] = lower.combined - lower.separate
    for size in c.SIZES:
        if not summary.loc[(size, TARGET), "excess"] >= 0:
            raise ValueError("Inconsistent bound")
    return q, checks.drop(columns=["error", "distance"]), summary.reset_index()


def run(check):
    stamp = c.stamp
    ev = json.loads((P / "evaluation.json").read_text())
    if any(stamp(P / n) != v for n, v in ev["files"].items()):
        raise ValueError("Changed original scores")
    data = c.read_time()
    c.check_source(data)
    results = solve(
        data,
        inputs(c.frozen()),
        pd.read_csv(P / "brier.csv", float_precision="round_trip"),
    )
    names = ["limits_by_group", "limits_by_day", "limits"]
    for name, t in zip(names, results, strict=True):
        save("conditional/" + name + ".csv", t, not check)
    meta = {
        "plan": PLAN,
        "files": {
            n: stamp(P / n)
            for n in [
                "../LIMIT_PLAN.md",
                "../conditional_limit.py",
                "evaluation.json",
                *[k + ".csv" for k in names],
            ]
        },
    }
    file = P / "limits.json"
    if check:
        if json.loads(file.read_bytes()) != meta:
            raise ValueError("Bounds changed")
    else:
        file.write_text(json.dumps(meta, sort_keys=True, indent=2) + "\n")
    t = results[-1]
    print(
        t[t.required | t.model.isin([TARGET, a.FINAL])].round(7).to_string(index=False)
    )
    print("Monotone", results[0].monotone.all())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
