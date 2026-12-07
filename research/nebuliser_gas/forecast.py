"""Estimate the chance of a 15-minute rise using only the first nebulisation."""

import argparse

import numpy as np
from joint import reconstruct
from source import ROOT, load, record


def forecast():
    source = reconstruct(load("first_period.json"))
    n, k = (np.array(source[key]) for key in ["total_by_early", "events_by_early"])
    risk = {
        "prevalence": [float(k.sum() / n.sum())] * 2,
        "conditional": (k / n).tolist(),
        "smoothed_conditional": ((k + 0.5) / (n + 1)).tolist(),
        "persistence": [0.0, 1.0],
    }
    counts = {}
    for variant in ["primary", "challenger"]:
        seeds = []
        for seed in [22, 251]:
            with np.load(
                ROOT / "weights" / f"{variant}-{seed}.npz", allow_pickle=False
            ) as f:
                draws = f["draws"]
                if draws.shape != (2, 4096, 1) or not np.isfinite(draws).all():
                    raise ValueError("Corrupt draws")
                seeds.append((draws > 0).sum(axis=(1, 2)).tolist())
        counts[variant] = seeds
        risk[variant] = (np.sum(seeds, axis=0) / 8192).tolist()
    return {
        "early_status": ["negative", "positive"],
        "late_risk": risk,
        "positive_draws_per_seed": counts,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record("forecasts.json", forecast(), parser.parse_args().write)
