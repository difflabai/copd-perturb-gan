"""Freeze inpatient mortality probabilities from the derivation cohort alone."""

import argparse
import hashlib

import numpy as np
from scipy.optimize import root
from scipy.special import expit
from study import ROOT, development, save


def forecast():
    n, deaths = development()
    score = np.arange(len(n))
    features = np.column_stack([np.ones_like(score), score])

    def equations(coef):
        return features.T @ (deaths - n * expit(features @ coef))

    regression = root(equations, [-5, 1])
    if not regression.success or max(abs(equations(regression.x))) > 1e-6:
        raise ValueError("Incomplete logistic fit")
    result = {
        "prevalence": np.repeat(deaths.sum() / n.sum(), len(n)).tolist(),
        "published": (deaths / n).tolist(),
        "jeffreys": ((deaths + 0.5) / (n + 1)).tolist(),
        "logistic": expit(features @ regression.x).tolist(),
    }
    digest = hashlib.sha256((ROOT / "development.json").read_bytes()).hexdigest()
    for variant in ("primary", "challenger"):
        curves = {step: [] for step in [750, 1500, 3000]}
        for seed in [22, 251]:
            with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as fitted:
                if fitted["source_sha256"].item() != digest:
                    raise ValueError("Model source differs")
                for step in (750, 1500):
                    curves[step].append(fitted[f"risk_{step}"])
                curves[3000].append((fitted["draws"] > 0).mean(axis=(1, 2)))
        for step, rates in curves.items():
            result[f"{variant}_{step}"] = np.mean(rates, axis=0).tolist()
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("forecasts", forecast(), p.parse_args().write)
