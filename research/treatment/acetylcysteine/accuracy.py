"""Evaluate the frozen treated-attack curves without person-specific features."""

import argparse

import numpy as np
import pandas as pd

from survival import (
    ARMS,
    HERE,
    HORIZONS,
    km,
    lookup,
    metrics,
    read_time,
    save,
    split,
    training,
)

FINAL = "ParticleGAN 3000"
SIMPLE = ("arm", "pooled", "smooth", "exponential")


def frozen():
    x = pd.read_csv(HERE / "forecasts.csv", float_precision="round_trip")
    x["model"] = x.method.where(x.step.eq(0), x.method + " " + x.step.astype(str))
    keys = ["fold", "size", "arm", "model"]
    test = pd.MultiIndex.from_product(
        [
            range(3),
            ["full", "half"],
            ARMS,
            [*SIMPLE, FINAL, "ParticleGAN 300", "ParticleGAN 1000"],
        ]
    )
    if (
        len(x) != len(test)
        or not x.set_index(keys, verify_integrity=True).index.isin(test).all()
    ):
        raise ValueError("Incomplete forecast")
    if not all(
        x[f"risk{h}"].between(0, 1).all() and x[f"days{h}"].between(0, h).all()
        for h in HORIZONS
    ):
        raise ValueError("Invalid survival probability")
    return x


def weights(d, t, train):
    cur = km(train.day, 1 - train.event)
    w = np.zeros(len(d))
    e = ((d.day <= t) & d.event.eq(1)).to_numpy()
    ok = d.day.to_numpy() > t
    g_event = lookup(cur, d.day.to_numpy()[e], left=True)
    g_clear = lookup(cur, t)
    if t > max(cur[0]) or np.any(g_event <= 0) or g_clear <= 0:
        raise ValueError("Censoring support issue")
    w[e] = 1 / g_event
    w[ok] = 1 / g_clear
    return e.astype(float), w, g_clear


def losses(data, forecast):
    benchmark = []
    positivity = []
    errors = {}
    fold = split(data)
    a = data.arm.to_numpy()
    for f in range(3):
        train = training(data, f, "full")
        for arm, group in enumerate(ARMS):
            sel = (fold == f) & (a == arm)
            ref = train[train.arm == arm]
            d = data.loc[sel]
            if d.day.max() < max(HORIZONS):
                raise ValueError("Insufficient held follow-up")
            held = metrics(km(d.day, d.event))
            table = forecast.loc[(forecast.fold == f) & forecast.arm.eq(group)]
            for h in HORIZONS:
                outcome, w, g = weights(d, h, ref)
                positivity.append(
                    {
                        "fold": f,
                        "arm": group,
                        "day": h,
                        "people": len(d),
                        "censor_survival": g,
                        "maximum_weight": w.max(),
                        "risk_set": sum(d.day >= h),
                    }
                )
                for _, row in table.iterrows():
                    k = row.model
                    loss = errors.setdefault(
                        (row["size"], k), np.full((len(data), len(HORIZONS)), np.nan)
                    )
                    loss[sel, HORIZONS.index(h)] = w * np.square(
                        outcome - row[f"risk{h}"]
                    )
                    for value in ("days", "risk"):
                        key = f"{value}{h}"
                        benchmark.append(
                            {
                                "fold": f,
                                "arm": arm,
                                "day": h,
                                "metric": value,
                                "model": k,
                                "size": row["size"],
                                "pred": row[key],
                                "actual": held[key],
                            }
                        )
    if not np.isfinite(np.stack(list(errors.values()))).all():
        raise ValueError("Incomplete score")
    table = pd.DataFrame(benchmark)
    by = ["fold", "day", "metric", "size", "model"]
    p = table.set_index(by + ["arm"])[["pred", "actual"]].unstack()
    results = p.xs(1, level=1, axis=1) - p.xs(0, level=1, axis=1)
    results["error"] = results.pred - results.actual
    return errors, results.reset_index(), pd.DataFrame(positivity)


def bootstrap(data, n=5000):
    ix = split(data)
    y = data.arm.to_numpy()
    gen = np.random.default_rng(501)
    units = []
    for f in range(3):
        for a in (0, 1):
            g = np.flatnonzero((ix == f) & (y == a))
            units.append(gen.choice(g, size=(n, len(g))))
    return np.hstack(units)


def evaluate(data, err):
    boot = bootstrap(data)
    rows = []
    for (size, model), point in err.items():
        base = err[(size, FINAL)]
        a = point.mean(0)
        diff = point - base
        gain = 1 - base.mean() / point.mean()
        low, high = np.quantile(diff.mean(1)[boot].mean(1), [0.025, 0.975])
        rows.append(
            {
                "size": size,
                "model": model,
                "brier365": a[0],
                "brier700": a[1],
                "average": a.mean(),
                "advantage": diff.mean(),
                "low": low,
                "high": high,
                "relative_gain": gain,
                "passes": bool(
                    gain >= 0.05
                    and low > 0
                    and (model != "arm" or (diff.mean(0) > 0).all())
                ),
            }
        )
    table = pd.DataFrame(rows)
    ok = table[(table["size"] == "full") & table.model.isin(SIMPLE)]
    return table, bool(len(ok) == len(SIMPLE) and ok.passes.all())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fore = frozen()
    data = read_time()
    by_method, compare, support = losses(data, fore)
    summary, passes = evaluate(data, by_method)
    save("brier.csv", summary, args.write)
    save("arm_contrasts.csv", compare, args.write)
    save("censoring.csv", support, args.write)
    print(summary.round(6).to_string(index=False))
    print("Passed", passes)
