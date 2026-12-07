"""Freeze prescribing forecasts as functions of the target usual-care rate."""

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def record(name, data, write):
    path = ROOT / name
    if write:
        path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    elif json.loads(path.read_text()) != data:
        raise ValueError(f"Result differs from {name}")


def odds(p):
    return p / (1 - p)


def coefficients():
    out = {}
    for variant in ["primary", "challenger"]:
        positives = []
        for seed in [22, 251]:
            with np.load(
                ROOT / "weights" / f"{variant}-{seed}.npz", allow_pickle=False
            ) as archive:
                draws = archive["draws"]
                if draws.shape != (2, 4096, 1) or not np.isfinite(draws).all():
                    raise ValueError("Invalid source draws")
                positives.append((draws > 0).sum(axis=(1, 2)))
        total = 8192
        positive = np.sum(positives, axis=0)
        rates = positive / total
        control, guided = np.where(
            (positive == 0) | (positive == total), (positive + 0.5) / (total + 1), rates
        )
        out[variant] = {
            "odds_ratio": odds(guided) / odds(control),
            "raw_guided": rates[1],
            "positive_draws_by_seed": np.array(positives).tolist(),
            "draws_per_arm_per_seed": 4096,
        }
    source = json.loads((ROOT / "catch.json").read_text())
    control, guided = np.array(source["initial_antibiotics"]) / source["randomized"]
    out["counts"] = {
        "odds_ratio": odds(guided) / odds(control),
        "risk_ratio": guided / control,
        "risk_difference": guided - control,
        "raw_guided": guided,
    }
    return out


def forecasts(coeff, control):
    def apply_or(ratio):
        return control * ratio / (1 - control + control * ratio)

    rows = {}
    for variant in ["primary", "challenger"]:
        rows[variant] = apply_or(coeff[variant]["odds_ratio"])
        rows[variant + "_raw"] = coeff[variant]["raw_guided"]
    counts = coeff["counts"]
    rows.update(
        {
            "count_odds_ratio": apply_or(counts["odds_ratio"]),
            "count_risk_ratio": min(1, max(0, control * counts["risk_ratio"])),
            "count_risk_difference": min(
                1, max(0, control + counts["risk_difference"])
            ),
            "no_change": control,
            "count_raw": counts["raw_guided"],
        }
    )
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("coefficients.json", coefficients(), p.parse_args().write)
