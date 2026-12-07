"""Fix arm risks from pilot data, correcting for event-weighted training."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def population_risk(q, weight):
    return q / (weight * (1 - q) + q)


def freeze():
    source = ROOT / "development.csv"
    with source.open() as f:
        rows = list(csv.DictReader(f))
    assert [r["arm"] for r in rows] == ["high", "standard"]
    n = np.array([int(r["total"]) for r in rows])
    y = np.array([int(r["admitted"]) for r in rows])
    observed = y / n
    variance = np.sum(1 / y - 1 / n)
    ratio = np.exp(np.log(observed[0] / observed[1]) * 0.20**2 / (0.20**2 + variance))
    standard = y.sum() / (n[0] * ratio + n[1])
    risks = {
        "observed": observed.tolist(),
        "pooled": [y.sum() / n.sum()] * 2,
        "shrunken": [ratio * standard, standard],
    }
    curves = {}
    for sampling in ("original", "enriched"):
        for variant in ("primary", "challenger"):
            estimates = []
            for seed in (22, 251):
                key = f"{sampling}-{variant}-{seed}"
                with np.load(ROOT / "weights" / f"{key}.npz") as data:
                    assert (
                        str(data["source_sha256"])
                        == hashlib.sha256(source.read_bytes()).hexdigest()
                    )
                    assert data["draws"].shape == (2, 4096, 1)
                    q = (data["draws"] > 0).mean(axis=(1, 2))
                    weight = int(data["event_weight"])
                    curves[key] = {
                        str(k): population_risk(data[f"risk_{k}"], weight).tolist()
                        for k in (750, 1500)
                    }
                    p = population_risk(q, weight)
                    curves[key]["3000"] = p.tolist()
                    estimates.append(p)
            risks[f"{sampling}-{variant}"] = np.mean(estimates, axis=0).tolist()
    scenarios = {}
    for name, (high, standard) in risks.items():
        rr = high / standard if standard else None
        scenarios[name] = {
            "difference_per_1000": 1000 * (standard - high),
            "risk_ratio": rr,
            "per_1000_at_standard_risk": {
                str(p): None if rr is None else 1000 * p * (1 - rr)
                for p in (0.005, 0.01, 0.025, 0.05)
            },
        }
    return {
        "arms": ["high", "standard"],
        "risks": risks,
        "curves": curves,
        "scenarios": scenarios,
        "flu_component_relative_reduction": 0.242,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    out = json.dumps(freeze(), indent=2, allow_nan=False) + "\n"
    path = ROOT / "forecasts.json"
    if p.parse_args().write:
        path.write_text(out)
    else:
        assert path.read_text() == out
