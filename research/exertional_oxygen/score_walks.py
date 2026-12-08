"""Evaluate the frozen whole-person predictions and the actual repeat assessments."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from forecast_walks import PRIMARY, SIMPLE, allocate
from walk_data import HERE, people, save


def confusion(observed, flag):
    return {
        "people": len(flag),
        "low": observed.sum(),
        "flagged": flag.sum(),
        "found": (observed & flag).sum(),
        "missed": (observed & ~flag).sum(),
        "false_alerts": (~observed & flag).sum(),
    }


def measurements(d, walks, repeat, paired):
    for oxygen, group in d.groupby("oxygen"):
        for time in ["first", "second"]:
            for subset, mask in [
                ("all", group.oxygen.notna()),
                ("no_recorded_artifact", group[f"{time}_artefact_n"] == 0),
            ]:
                g = group[mask]
                start, end, nadir = (
                    g[f"{time}_{k}"] for k in ("start", "end", "nadir")
                )
                for criterion, truth, flag in [
                    ("nadir_87", nadir <= 87, end <= 87),
                    ("nadir_88", nadir <= 88, end <= 88),
                    ("nadir_89", nadir <= 89, end <= 89),
                    ("fall_4", start - nadir >= 4, start - end >= 4),
                ]:
                    walks.append(
                        {
                            "oxygen": oxygen,
                            "period": time,
                            "subset": subset,
                            "criterion": criterion,
                            **confusion(truth, flag),
                            "end_below_reported_nadir": (end < nadir).sum(),
                            "median_artifact_seconds": g[
                                f"{time}_artefact_sec"
                            ].median(),
                        }
                    )
        for cut in [87, 88, 89]:
            for rule, flag in [
                ("first_end", group.first_end <= cut),
                ("first_nadir", group.first_nadir <= cut),
            ]:
                truth = group.second_nadir <= cut
                repeat.append(
                    {
                        "oxygen": oxygen,
                        "cutoff": cut,
                        "first_rule": rule,
                        **confusion(truth, flag),
                    }
                )
        for order, g in [
            ("both", group),
            ("accompanied_first", group[group.accompanied_first == 1]),
            ("unaccompanied_first", group[group.accompanied_first == 0]),
        ]:
            for v in ["distance", "nadir", "end", "borg_dysp_end", "artefact_sec"]:
                delta = (g[f"first_{v}"] - g[f"second_{v}"]) * (
                    2 * g.accompanied_first - 1
                )
                gen = np.random.default_rng(903)
                samples = gen.choice(
                    delta.to_numpy(), (4000, len(g)), replace=True
                ).mean(axis=1)
                lo, hi = np.quantile(samples, [0.025, 0.975])
                paired.append(
                    {
                        "oxygen": oxygen,
                        "order": order,
                        "measure": v,
                        "n": len(g),
                        "mean_accompanied_minus_alone": delta.mean(),
                        "lower": lo,
                        "upper": hi,
                        "at_least_30m_further": (delta >= 30).sum()
                        if v == "distance"
                        else np.nan,
                        "at_least_30m_shorter": (delta <= -30).sum()
                        if v == "distance"
                        else np.nan,
                    }
                )


def found(score, y, k):
    return allocate(score, k) @ y


def score(cache, write):
    d = people(cache)
    f = pd.read_csv(HERE / "forecasts.csv")
    walks = []
    repeat = []
    paired = []
    performance = []
    comparisons = []
    misses = []
    measurements(d, walks, repeat, paired)
    for oxygen, g in d.groupby("oxygen"):
        fs = f[f.oxygen == oxygen]
        ranks = fs.pivot(index="id", columns="method", values="score").loc[g.index]
        y = g.second_nadir.to_numpy() <= 88
        n = len(g)
        k = n // 2
        for m, ds in fs.groupby("method"):
            a = ds.set_index("id").loc[g.index]
            np.testing.assert_allclose(a.review, allocate(a.score, k))
            for capacity in sorted({max(1, n // 4), k, 3 * n // 4}):
                performance.append(
                    {
                        "oxygen": oxygen,
                        "method": m,
                        "slots": capacity,
                        "n": n,
                        "low_repeat": y.sum(),
                        "found": found(a.score, y, capacity),
                        "low_repeat_87_found": found(
                            a.score, g.second_nadir <= 87, capacity
                        ),
                        "low_repeat_89_found": found(
                            a.score, g.second_nadir <= 89, capacity
                        ),
                        "mae_points": (a.pred_nadir - g.second_nadir).abs().mean(),
                        "brier": ((a.risk - y) ** 2).mean(),
                        "mean_risk": a.risk.mean(),
                    }
                )
        for rule in [PRIMARY, "end", "prior_trace"]:
            a = fs[fs.method == rule].set_index("id").loc[g.index]
            mask = g.first_end > 88
            misses.append(
                {
                    "oxygen": oxygen,
                    "rule": rule,
                    "first_end_over_88": mask.sum(),
                    "low_repeat_in_these": y[mask].sum(),
                    "slots_spent_in_these": a.review[mask].sum(),
                    "low_repeat_found_in_these": a.review[mask] @ y[mask],
                }
            )
        rng = np.random.default_rng(446)
        scores = ranks[[PRIMARY, *SIMPLE, "prior_trace"]].to_numpy()
        reps = []
        for _ in range(3000):
            ix = rng.integers(n, size=n)
            hits = np.array([found(s, y[ix], k) for s in scores[ix].T])
            reps.append(hits[0] - hits[1:])
        lo, hi = np.quantile(reps, [0.025, 0.975], axis=0)
        for j, m in enumerate([*SIMPLE, "prior_trace"]):
            v = found(ranks[PRIMARY], y, k) - found(ranks[m], y, k)
            comparisons.append(
                {
                    "oxygen": oxygen,
                    "method": m,
                    "additional_low": v,
                    "lower": lo[j],
                    "upper": hi[j],
                }
            )
    for values, name in [
        (walks, "spot_and_trace"),
        (repeat, "repeat_agreement"),
        (paired, "paired_accompaniment"),
        (performance, "performance"),
        (comparisons, "paired_yield"),
        (misses, "normal_first_end"),
    ]:
        save(pd.DataFrame(values), name + ".csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)
