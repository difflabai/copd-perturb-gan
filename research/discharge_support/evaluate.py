"""Compare held-out six-month readmission risks with two training-only baselines."""

import argparse
import json
from statistics import NormalDist

import numpy as np

from data import CONDITIONS, ROOT, STUDIES, read_source, record, training_data


def wilson(events, total):
    z = NormalDist().inv_cdf(0.975)
    p = events / total
    den = 1 + z**2 / total
    mid = (p + z**2 / (2 * total)) / den
    width = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / den
    return mid - width, mid + width


def difference_interval(events, sizes):
    control, program = np.array(events) / sizes
    lo_c, hi_c = wilson(events[0], sizes[0])
    lo_p, hi_p = wilson(events[1], sizes[1])
    diff = program - control
    return [
        diff - np.hypot(program - lo_p, hi_c - control),
        diff + np.hypot(hi_p - program, control - lo_c),
    ]


def score(estimated, observed):
    diff = estimated[1] - estimated[0]
    actual = observed[1] - observed[0]
    return {
        "risk": estimated.tolist(),
        "mean_brier": float(
            np.mean(observed * (1 - estimated) ** 2 + (1 - observed) * estimated**2)
        ),
        "mean_absolute_error": float(np.abs(estimated - observed).mean()),
        "copd_risk_difference": diff,
        "absolute_copd_difference_error": abs(diff - actual),
        "copd_direction_matches": bool(np.sign(diff) == np.sign(actual)),
    }


def study_forecast(held, variant):
    per_seed = []
    _, _, digests = training_data(held)
    for seed in (22, 251):
        fit = json.loads((ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text())
        if (
            fit["source_sha256"] != digests
            or fit["held_study"] != held
            or fit["variant"] != variant
            or tuple(fit["conditions"]) != CONDITIONS
            or fit["seed"] != seed
            or fit["draws"] != 4096
        ):
            raise ValueError("Training sources, conditions or fit identifiers differ")
        samples = np.asarray(fit["readmission_draws"])
        if (
            samples.shape != (4,)
            or np.any(samples < 0)
            or np.any(samples > fit["draws"])
        ):
            raise ValueError("Invalid condition totals")
        per_seed.append(samples / fit["draws"])
    return np.mean(per_seed, axis=0)


def evaluate():
    folds = {}
    for held in STUDIES:
        reference = np.mean([read_source(s)[0] for s in STUDIES if s != held], axis=0)
        equal_arms = np.repeat(reference.reshape(2, 2).mean(axis=1), 2)
        observed, _ = read_source(held)
        forecasts = {
            "source_frequency": reference,
            "common_risk": equal_arms,
            **{v: study_forecast(held, v) for v in ("primary", "challenger")},
        }
        fold = {
            "observed": observed.tolist(),
            "risk_difference": (observed[1::2] - observed[::2]).tolist(),
            "forecast": {k: score(v, observed) for k, v in forecasts.items()},
        }
        source = json.loads((ROOT / "sources" / f"{held}.json").read_text())
        if "people_readmitted" in source:
            fold["risk_difference_95ci"] = [
                difference_interval(
                    source["people_readmitted"][j : j + 2], source["arm_sizes"]
                )
                for j in (0, 2)
            ]
        if held in ("golnik", "minnesota"):
            other = "minnesota" if held == "golnik" else "golnik"
            fold["single_source_frequency"] = {
                other: score(read_source(other)[0], observed)
            }
        folds[held] = fold
    metrics = ("mean_brier", "mean_absolute_error", "absolute_copd_difference_error")
    grouped = {
        name: {
            m: np.mean([fold["forecast"][name][m] for fold in folds.values()])
            for m in metrics
        }
        for name in ("source_frequency", "common_risk", "primary", "challenger")
    }
    return {
        "conditions": CONDITIONS,
        "held_studies": folds,
        "equal_study_average": grouped,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), parser.parse_args().write)
