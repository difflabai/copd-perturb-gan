"""Fit whole donor panels from three people and preserve joint response draws."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from fit import (
    ALZ_SPEC_SHA256,
    DRUGS,
    SPEC_FILE,
    STEPS,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)

DONORS = ("D4", "D5", "D6", "D7")


def source(donor):
    path = HERE.parent / f"train_{donor}.csv"
    raw = pd.read_csv(path)
    assert set(raw.donor) == set(DONORS) - {donor}
    vehicle = raw.groupby("donor").vehicle.first().sort_index()
    assert raw.groupby("donor").vehicle.nunique().eq(1).all()
    currents = raw.pivot(index="donor", columns="drug", values="current").loc[
        vehicle.index, list(DRUGS)
    ]
    matrix = np.column_stack(
        [vehicle, currents.to_numpy() - vehicle.to_numpy()[:, None]]
    )
    assert matrix.shape == (3, 4) and np.isfinite(matrix).all()
    return matrix, hashlib.sha256(path.read_bytes()).hexdigest()


def table(df, name, write):
    dest = HERE / name
    data = df.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    if write:
        dest.write_text(data)
    elif dest.read_text() != data:
        raise ValueError(f"Replay differs for {name}")


def first_measurements(write):
    raw = pd.read_csv(HERE.parent / "measured.csv")
    first = raw[raw.drug == DRUGS[0]].copy()
    first["ivacaftor"] = first.current - first.vehicle
    assert set(first.donor) == set(DONORS) and len(first) == 4
    table(first[["donor", "vehicle", "ivacaftor"]], "first_measurements.csv", write)


def fit_panel(donor, variant, seed, write):
    if donor in DONORS:
        raw, digest = source(donor)
    else:
        path = HERE / f"mucus_train_{donor}.csv"
        tr = pd.read_csv(path)
        assert set(tr.donor) == {f"P{i}" for i in range(1, 6)} - {donor}
        raw = tr[["ivacaftor", "SK-POT1"]].to_numpy()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if variant.startswith("gain_"):
        assert donor not in DONORS
        raw[:, 1] -= raw[:, 0]
    width = raw.shape[1]
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    assert (sd > 0).all()
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"] and seed in spec["seeds"]
    check_pypi(spec)
    cfg = spec["variants"][variant.removeprefix("gain_")].copy()
    lr = cfg.pop("lr")
    out = {"mean": mean, "sd": sd, "input_sha256": np.array(digest)}
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            width,
            1,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
        )
        os.sched_setaffinity(0, affinity)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )

        def capture(step):
            if step in STEPS:
                old = noise.sigma
                try:
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=seed + 8003)
                    assert draws.shape == (4096, width) and np.isfinite(draws).all()
                    out[f"draws_{step}"] = draws
                finally:
                    noise.sigma = old

        model.fit(
            (raw - mean) / sd,
            np.zeros(len(raw), dtype=int),
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == 3000
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, v in module.state_dict().items():
                out[f"{prefix}.{key}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = HERE / "weights" / f"{donor}-{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **out)
    else:
        with np.load(path) as saved:
            assert set(saved.files) == set(out)
            for k, v in out.items():
                np.testing.assert_array_equal(v, saved[k])
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--first-measurements", action="store_true")
    p.add_argument("--donor", choices=(*DONORS, "P1", "P2", "P3", "P4", "P5"))
    p.add_argument(
        "--variant",
        choices=["primary", "challenger", "gain_primary", "gain_challenger"],
    )
    p.add_argument("--seed", choices=[22, 251], type=int)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    if a.first_measurements:
        first_measurements(a.write)
    elif all([a.donor, a.variant, a.seed]):
        fit_panel(a.donor, a.variant, a.seed, a.write)
    else:
        p.error("Supply --first-measurements or a donor, variant and seed")
