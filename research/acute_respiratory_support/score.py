"""Evaluate independent support trials and held-out RENOVATE syndromes."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
ARMS = ("high_flow", "mask")
STEPS = (750, 1500, 3000)
VARIANTS = ("primary", "challenger")


def load_observations():
    return json.loads((ROOT / "observations.json").read_text())


def counts(group):
    return np.array([[group[arm]["events"], group[arm]["total"]] for arm in ARMS])


def risk_difference(pair):
    """High-flow minus mask risk and Newcombe's unpaired Wilson interval."""
    y, n = pair.T
    p = y / n
    z = norm.ppf(0.975)
    center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    lo, hi = center - half, center + half
    diff = p[0] - p[1]
    return [
        diff,
        diff - np.hypot(p[0] - lo[0], hi[1] - p[1]),
        diff + np.hypot(hi[0] - p[0], p[1] - lo[1]),
    ]


def brier(pair, risk):
    y, n = pair.T
    return np.sum(y * (1 - risk) ** 2 + (n - y) * risk**2) / n.sum()


def load_fit(source):
    path = ROOT / "sources" / f"{source}.json"
    rows = json.loads(path.read_text())["groups"]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    progress = {step: {} for step in STEPS}
    for variant in VARIANTS:
        by_step = {step: [] for step in STEPS}
        for seed in (22, 251):
            archive = ROOT / "weights" / source / f"{variant}-{seed}.npz"
            with np.load(archive, allow_pickle=False) as w:
                assert w["source_sha256"].item() == digest
                draws = w["draws"]
                assert draws.shape == (len(rows), 4096, 1) and np.isfinite(draws).all()
                for step in STEPS:
                    risk = (
                        (draws > 0).mean(axis=(1, 2))
                        if step == 3000
                        else w[f"risk_{step}"]
                    )
                    by_step[step].append(risk)
        for step, rates in by_step.items():
            progress[step][variant] = np.mean(rates, axis=0)
    return rows, progress


def independent(greece):
    rows, progress = load_fit("china")
    assert [r["arm"] for r in rows] == list(ARMS)
    source = np.array([[r["events"], r["total"]] for r in rows])
    y, n = source.T
    target = counts(greece)
    observed = risk_difference(target)
    static = {
        "raw": y / n,
        "jeffreys": (y + 0.5) / (n + 1),
        "pooled": np.repeat(y.sum() / n.sum(), 2),
    }
    result = {}
    for step, models in progress.items():
        result[step] = {}
        for key, risk in (models | static).items():
            delta = risk[0] - risk[1]
            result[step][key] = {
                "risk": risk.tolist(),
                "risk_difference": delta,
                "absolute_difference_error": abs(delta - observed[0]),
                "brier": brier(target, risk),
            }
    final = result[3000]
    gain = min(
        value["brier"] - final["primary"]["brier"]
        for key, value in final.items()
        if key != "primary"
    )
    return {
        "china_rd": risk_difference(source),
        "greece_rd": observed,
        "checkpoints": result,
        "gain_over_best": gain,
        "advance": bool(
            gain >= 0.005 and final["primary"]["absolute_difference_error"] <= 0.05
        ),
    }


def transport(cohorts):
    folds = {}
    for index, target in cohorts.items():
        rows, progress = load_fit(index)
        expected = [
            dict(syndrome=key, arm=arm, **arms[arm])
            for key, arms in cohorts.items()
            if key != index
            for arm in ARMS
        ]
        assert rows == expected
        # Within each source syndrome, order is high flow followed by mask.
        table = np.array(
            [[r["events"], r["total"] - r["events"]] for r in rows]
        ).reshape(-1, 2, 2)
        a, b, c, d = table.reshape(-1, 4).T
        totals = table.sum(axis=(1, 2))
        weight = 1 / (1 / (table + 0.5)).sum(axis=(1, 2))
        empirical = np.log((a + 0.5) * (d + 0.5) / ((b + 0.5) * (c + 0.5)))
        effects = {
            "inverse_variance": np.average(empirical, weights=weight),
            "mantel_haenszel": np.log(np.sum(a * d / totals) / np.sum(b * c / totals)),
            "equal_risk": 0.0,
        }
        pair = counts(target)
        q = pair[1, 0] / pair[1, 1]
        output = {}
        for step, models in progress.items():
            output[step] = {}
            for key, rates in models.items():
                odds = logit((rates.reshape(-1, 2) * 8192 + 0.5) / 8193)
                effects[key] = np.average(odds[:, 0] - odds[:, 1], weights=weight)
            for key, theta in effects.items():
                p = expit(logit(q) + theta)
                output[step][key] = {
                    "source_odds_ratio": np.exp(theta),
                    "high_flow_risk": p,
                    "brier": brier(pair[:1], p),
                }
        folds[index] = {
            "observed_risk": (pair[:, 0] / pair[:, 1]).tolist(),
            "risk_difference": risk_difference(pair),
            "checkpoints": output,
        }
    averages = {}
    for step in STEPS:
        averages[step] = {
            k: np.average(
                [folds[g]["checkpoints"][step][k]["brier"] for g in cohorts],
                weights=[cohorts[g]["high_flow"]["total"] for g in cohorts],
            )
            for k in folds["copd"]["checkpoints"][step]
        }
    primary = folds["copd"]["checkpoints"][3000]
    gain = min(
        v["brier"] - primary["primary"]["brier"]
        for k, v in primary.items()
        if k != "primary"
    )
    all_gain = min(
        v - averages[3000]["primary"]
        for k, v in averages[3000].items()
        if k != "primary"
    )
    return {
        "folds": folds,
        "weighted_brier": averages,
        "copd_gain_over_best": gain,
        "overall_gain_over_best": all_gain,
        "advance": bool(gain >= 0.005 and all_gain > 0),
    }


def save_or_check(filename, payload, write):
    path = ROOT / filename
    text = json.dumps(payload, indent=2, allow_nan=False) + "\n"
    if write:
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"Recomputed data differ from {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    obs = load_observations()
    save_or_check(
        "scores.json",
        {
            "independent": independent(obs["greece"]),
            "transport": transport(obs["renovate"]),
        },
        parser.parse_args().write,
    )
