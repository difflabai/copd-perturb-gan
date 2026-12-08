"""Fit the ALZ formulation separately to UK walking and health-status changes."""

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

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)

STEPS = (750, 1500, 3000)


def source_values(arm):
    if arm == "sham":
        datafile = HERE / "figure_walk.csv"
        frame = pd.read_csv(datafile).query("arm=='sham'")
        # Fig. 4 says baseline was carried forward for one sham participant.
        # The plot contains exactly one zero after nearest-metre digitization.
        assert len(frame) == 25 and (frame.walk_rounded_m == 0).sum() == 1
        values = frame.loc[frame.walk_rounded_m != 0, ["walk_rounded_m"]].to_numpy(
            float
        )
    else:
        datafile = HERE / "patients.csv"
        frame = pd.read_csv(datafile, keep_default_na=False, na_values=[""]).dropna(
            subset=["walk_m"]
        )
        if arm in ("absent", "absent_walk"):
            frame = frame[frame.cv == "No"]
        if arm == "nonpositive":
            frame = frame[frame.cv != "Yes"]
        values = np.column_stack([frame.walk_m, -frame.sgrq_change])
        assert (
            len(values)
            == {"absent_walk": 17, "absent": 17, "nonpositive": 19, "all": 23}[arm]
        )
    if arm == "absent_walk":
        values = values[:, :1]
    return values, hashlib.sha256(datafile.read_bytes()).hexdigest()


def fit(arm, setting, seed, write):
    raw, digest = source_values(arm)
    fit_values(arm, setting, seed, write, raw, digest, HERE / "weights")


def fit_values(
    arm, setting, seed, write, raw, digest, output_dir, *, verify_wheel=True
):
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = (raw - mean) / sd
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    spec = json.loads(SPEC_FILE.read_bytes())
    assert version("particlegan") == spec["release"]
    if verify_wheel:
        check_pypi(spec)
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    out = {
        "mean": np.array(mean),
        "sd": np.array(sd),
        "input_sha256": np.array(digest),
        "arm": np.array(arm),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            x.shape[1],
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
                    draws = model.sample(0, 4096, seed=8003 + seed)
                    assert (
                        draws.shape == (4096, x.shape[1]) and np.isfinite(draws).all()
                    )
                    out[f"draws_{step}"] = draws.astype(np.float32)
                finally:
                    noise.sigma = old

        model.fit(
            x,
            np.zeros(len(x), dtype=int),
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
            for key, value in module.state_dict().items():
                out[f"{prefix}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.array(json.dumps(value, sort_keys=True))
                )
    path = output_dir / f"{arm}-{setting}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        temporary = path.with_suffix(f".{os.getpid()}.npz")
        try:
            np.savez_compressed(temporary, **out)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    else:
        with np.load(path) as saved:
            assert set(saved.files) == set(out)
            for key, value in out.items():
                np.testing.assert_array_equal(value, saved[key])
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "arm", choices=["all", "absent", "nonpositive", "sham", "absent_walk"]
    )
    p.add_argument("setting", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    fit(a.arm, a.setting, a.seed, a.write)
