"""Score frozen forecasts and reconstruct patient-reported benefits and harms."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, t
from source import ARMS, END, HERE, save, source, split

DOMAINS = ("total", "symptoms", "activity", "impacts")
HARMS = ("irritation", "allergic", "taste", "teeth", "other")


def wilson(events, n):
    p = events / n
    z = norm.ppf(0.975)
    denom = 1 + z**2 / n
    mid = (p + z**2 / (2 * n)) / denom
    width = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return mid - width, mid + width


def risk_difference(active, placebo):
    a, b = active.mean(), placebo.mean()
    al, ah = wilson(active.sum(), len(active))
    bl, bh = wilson(placebo.sum(), len(placebo))
    return a - b, a - b - np.hypot(a - al, bh - b), a - b + np.hypot(ah - a, b - bl)


def mean_difference(active, placebo):
    a, b = (v.dropna() for v in (active, placebo))
    delta = a.mean() - b.mean()
    va, vb = a.var() / len(a), b.var() / len(b)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    width = t.ppf(0.975, df) * np.sqrt(va + vb)
    return delta, delta - width, delta + width


def followup(path):
    visits = [f"sgrq_{d}_score_visit{visit}" for d in DOMAINS for visit in (1, 2)]
    raw = pd.read_csv(
        path,
        usecols=[
            "subject_id",
            "withdrawn",
            "bcss_changew8",
            *visits,
            *(f"sgrq_{d}_changew8" for d in DOMAINS),
            *(f"adverse_{d}_2" for d in HARMS[:-1]),
            "adverse_other_wk8_adj",
        ],
    )
    frame = split(path).merge(
        raw, left_on="id", right_on="subject_id", validate="one_to_one"
    )
    assert frame[END].isna().equals(frame.withdrawn.eq(1))
    for d in DOMAINS:
        measured = (
            frame[f"sgrq_{d}_score_visit1"] - frame[f"sgrq_{d}_score_visit2"]
        ).round(2)
        np.testing.assert_allclose(
            measured, -frame[f"sgrq_{d}_changew8"], atol=0.021, equal_nan=True
        )
        frame[d] = measured
    frame["diary"] = -frame.bcss_changew8
    frame["response"] = frame.total.ge(4).astype(int)
    frame["diary_response"] = frame.diary.ge(1).astype(int)
    frame["both"] = frame.response * frame.diary_response
    for harm in HARMS:
        field = "adverse_other_wk8_adj" if harm == "other" else f"adverse_{harm}_2"
        frame[harm] = frame[field]
    return frame[
        [
            "id",
            "arm",
            "split",
            "baseline",
            "withdrawn",
            *DOMAINS,
            "diary",
            "response",
            "diary_response",
            "both",
            *HARMS,
        ]
    ]


def clinical(d, write):
    binary = []
    means = []
    for name in (
        "response",
        "diary_response",
        "both",
        "complete_case",
        "best_active_missing",
    ):
        parts = []
        for arm in ARMS:
            part = d.loc[d.arm.eq(arm)]
            if name == "complete_case":
                y = part.loc[part.total.notna(), "response"]
            elif name == "best_active_missing":
                y = part.response | (part.total.isna() & (arm == "active"))
            else:
                y = part[name]
            parts.append(y)
        a, p = parts
        binary.append(
            [name, len(a), int(a.sum()), len(p), int(p.sum()), *risk_difference(a, p)]
        )
    for name in (*DOMAINS, "diary"):
        a, p = (d.loc[d.arm.eq(arm), name].dropna() for arm in ARMS)
        means.append([name, len(a), a.mean(), len(p), p.mean(), *mean_difference(a, p)])
    cols = [
        "measure",
        "active_n",
        "active_value",
        "placebo_n",
        "placebo_value",
        "difference",
        "lower",
        "upper",
    ]
    save(pd.DataFrame(binary, columns=cols), "clinical_responses.csv", write)
    save(pd.DataFrame(means, columns=cols), "clinical_means.csv", write)
    rows = []
    for arm, g in d.groupby("arm"):
        for name in HARMS:
            rows.append([arm, name, len(g), g[name].count(), g[name].sum()])
        measured = g[list(HARMS)].dropna()
        rows.append([arm, "any", len(g), len(measured), measured.max(axis=1).sum()])
    save(
        pd.DataFrame(rows, columns=["arm", "harm", "randomized", "assessed", "events"]),
        "harms.csv",
        write,
    )


def score(d, write):
    held = d.loc[d.split.eq("held"), ["id", "arm", "response"]]
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    rows = []
    individual = []
    for method, f in forecasts.groupby("method", sort=False):
        g = held.merge(f, on="id", validate="one_to_one").sort_values("id")
        assert len(g) == len(held) and np.isclose(g.selected.sum(), len(g) / 2)
        y, w = g.response.to_numpy(), g.selected.to_numpy()
        a = g.arm.eq("active").to_numpy()
        probability = np.where(a, g.active, g.placebo)
        contributions = (w - 0.5) * (y - 0.5)
        rng = np.random.default_rng(210)
        boot = [
            rng.choice(contributions[mask], (10000, mask.sum()), replace=True).mean(
                axis=1
            )
            for mask in [a, ~a]
        ]
        low, high = np.percentile(100 * (boot[0] - boot[1]), [2.5, 97.5])
        advantage = 100 * (contributions[a].mean() - contributions[~a].mean())
        rows.append(
            [
                method,
                np.square(probability - y).mean(),
                advantage,
                low,
                high,
                w[a].sum(),
                w[a] @ y[a],
                w[~a].sum(),
                w[~a] @ y[~a],
            ]
        )
        individual.append(g.assign(assigned_probability=probability))
    cols = [
        "method",
        "brier",
        "extra_per_100",
        "lower",
        "upper",
        "active_selected",
        "active_responses",
        "placebo_selected",
        "placebo_responses",
    ]
    save(pd.DataFrame(rows, columns=cols), "held_scores.csv", write)
    save(pd.concat(individual, ignore_index=True), "held_results.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    frame = followup(source(args.cache))
    save(frame, "observations.csv", args.write)
    score(frame, args.write)
    clinical(frame, args.write)
