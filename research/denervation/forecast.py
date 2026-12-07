"""Recompute risk predictions from AIRFLOW-2 counts and its saved model draws."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("sham", "denervation")
HISTORY = (0, 1)
SEEDS = (22, 251)


def save_or_check(file, data, write):
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        file.write_text(content)
    elif file.read_text() != content:
        raise ValueError(f"Replay differs from {file.name}")


def forecast():
    source = ROOT / "development.csv"
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    labels = [(r["arm"], int(r["prior_admission"])) for r in rows]
    assert labels == [(arm, h) for arm in ARMS for h in HISTORY]
    counts = np.array([[int(r["admitted"]), int(r["total"])] for r in rows])
    assert (counts[:, 0] <= counts[:, 1]).all()
    empirical = (counts[:, 0] / counts[:, 1]).reshape(2, 2)
    pooled = counts.reshape(2, 2, 2).sum(axis=1)
    unstratified = pooled[:, 0] / pooled[:, 1]
    rates = {
        "source_strata": empirical.tolist(),
        "source_overall": np.repeat(unstratified[:, None], 2, axis=1).tolist(),
        "same_as_sham": np.tile(empirical[0], (2, 1)).tolist(),
    }
    learning = {}
    for variant in ("primary", "challenger"):
        per_seed = []
        for seed in SEEDS:
            with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as w:
                assert (
                    str(w["source_sha256"])
                    == hashlib.sha256(source.read_bytes()).hexdigest()
                )
                assert w["draws"].shape == (4, 4096, 1)
                final = (w["draws"] > 0).mean(axis=(1, 2))
                learning[f"{variant}-{seed}"] = {
                    str(k): w[f"risk_{k}"].tolist() for k in (750, 1500)
                }
                learning[f"{variant}-{seed}"]["3000"] = final.tolist()
                per_seed.append(final)
        rates[variant] = np.mean(per_seed, axis=0).reshape(2, 2).tolist()
    return {
        "arms": ARMS,
        "prior_admission": HISTORY,
        "rates": rates,
        "learning": learning,
    }


def standardize(rates, prior_fraction):
    return np.asarray(rates) @ np.array([1 - prior_fraction, prior_fraction])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    save_or_check(ROOT / "forecasts.json", forecast(), args.write)
