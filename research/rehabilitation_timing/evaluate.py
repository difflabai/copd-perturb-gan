"""Estimate programme participation and score the frozen study-level forecasts."""

import argparse
import json
from math import hypot, sqrt
from statistics import NormalDist

import numpy as np

from data import ROOT, STAGES, STUDIES, read_source, record, training_data


def wilson(k, n):
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    d = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / d
    width = z / d * sqrt(p * (1 - p) / n + z**2 / (4 * n * n))
    return centre - width, centre + width


def contrast(events, totals):
    a, b = events / totals
    (al, ah), (bl, bh) = [wilson(k, n) for k, n in zip(events, totals, strict=True)]
    return {
        "difference": a - b,
        "ci95": [a - b - hypot(a - al, bh - b), a - b + hypot(ah - a, b - bl)],
    }


def bounds(events, observed, assigned):
    """Allocation differences if every unknown could have either completion status."""
    low = events / assigned
    high = (events + assigned - observed) / assigned
    return [low[0] - high[1], high[0] - low[1]]


def flow(data):
    n, start, completed, assigned = (
        np.array(data[k]) for k in ("analysed", "started", "completed", "assigned")
    )
    uptake = start / n
    retention = completed / start
    offer_difference = contrast(completed, n)
    start_component = (uptake[0] - uptake[1]) * retention.mean()
    retention_component = (retention[0] - retention[1]) * uptake.mean()
    if not np.isclose(
        start_component + retention_component, offer_difference["difference"]
    ):
        raise ValueError("Stage decomposition differs from observed yield")
    unique = assigned - np.array(data.get("excluded_duplicate_assignment", [0, 0]))
    return {
        "completion_per_offer": offer_difference,
        "start_per_offer": contrast(start, n),
        "completion_per_start": contrast(completed, start),
        "all_allocation_record_bounds": bounds(completed, n, assigned),
        "after_removing_duplicate_record_bounds": bounds(completed, n, unique),
        "descriptive_start_component": start_component,
        "descriptive_retention_component": retention_component,
    }


def forecasts(held, stage):
    source_n, source_k, digests = training_data(held, stage)
    forecasts = {
        "source_pooled": np.repeat(source_k.sum() / source_n.sum(), 2),
        "source_arm": source_k / source_n,
    }
    for variant in ("primary", "challenger"):
        draws = []
        for seed in (22, 251):
            path = ROOT / "fits" / f"{held}-{stage}-{variant}-{seed}.json"
            fit = json.loads(path.read_text())
            if (
                fit["held_study"],
                fit["stage"],
                fit["variant"],
                fit["seed"],
                fit["source_sha256"],
            ) != (held, stage, variant, seed, digests) or fit["conditions"] != [
                "early",
                "delayed",
            ]:
                raise ValueError(f"Fit identity or training sources changed in {path}")
            counts = np.array(fit["completion_draws"])
            if (
                counts.shape != (2,)
                or fit["draws"] != 4096
                or np.any((counts < 0) | (counts > 4096))
            ):
                raise ValueError(f"Invalid hard readout in {path}")
            draws.append(counts / 4096)
        forecasts[variant] = np.mean(draws, axis=0)
    return forecasts


def score(held):
    data, _ = read_source(held)
    out = {"flow": flow(data), "forecasts": {}}
    assigned_for_analysis = np.array(data["analysed"])
    completed = np.array(data["completed"])
    observed_difference = np.subtract(*(completed / assigned_for_analysis))
    for stage, metric in STAGES.items():
        n = np.array(data[metric])
        rows = {}
        for method, p in forecasts(held, stage).items():
            expected = n * p
            difference = np.subtract(*(expected / assigned_for_analysis))
            loss = (completed * (1 - p) ** 2 + (n - completed) * p**2).sum() / n.sum()
            rows[method] = {
                "probability": p.tolist(),
                "expected_completers": expected.tolist(),
                "predicted_difference_per_offer": difference,
                "absolute_difference_error": abs(difference - observed_difference),
                "brier_per_person_at_stage": loss,
            }
        out["forecasts"][stage] = rows
    return out


def evaluate():
    trials = {s: score(s) for s in STUDIES}
    means = {}
    for stage in STAGES:
        means[stage] = {}
        for method in ("primary", "challenger", "source_arm", "source_pooled"):
            scores = [study["forecasts"][stage][method] for study in trials.values()]
            means[stage][method] = {
                col: np.mean([s[col] for s in scores])
                for col in ("absolute_difference_error", "brier_per_person_at_stage")
            }
    return {"studies": trials, "study_equal_means": means}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), ap.parse_args().write)
    print("Verified participation estimates and both stages of external forecasts")
