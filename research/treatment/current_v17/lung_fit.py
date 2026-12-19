"""Fit equal-donor ParticleGAN references. Keep every attempt and verify the weights."""

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

import balance
import label_fit
import label_lock as ll
import lung_data as ld
from v17 import HERE, SEEDS, STEPS, VERSION, WHEEL_SHA256, Conditional

PRIMARY = "v21-mixed"
ARMS = (PRIMARY, "v17-mixed", "v21-separate", "v17-separate")
MODELS = ld.ROOT / "models"


def jobs():
    for arm in ARMS:
        for fold in ld.FOLDS:
            for seed in SEEDS:
                yield arm, fold, seed


def path(arm, fold, seed):
    return MODELS / f"{arm}-{fold}-{seed}.npz"


def eligible():
    if (
        not {PRIMARY, "v17-mixed"} <= set(ll.active())
        or "separate" not in ll.prev.active()
        or VERSION != "0.19.0"
    ):
        raise ValueError("Controls or recipe changed")


def fit(sp, arm, seed):
    if arm not in ARMS or seed not in SEEDS:
        raise ValueError("Not a planned method")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if arm in ll.ARMS:
        res = label_fit.fit(sp, seed, *ll.ARMS[arm])
    else:
        try:
            run = ll.prev.challenge if arm == "v21-separate" else balance.fit
            res = run(sp, seed, "separate")
            res["status"] = np.array("completed")
        except (torch.linalg.LinAlgError, FloatingPointError) as e:
            res = {"status": np.array(type(e).__name__)}
    res.update(
        arm=np.array(arm),
        fold=np.array(sp.name),
        seed=np.array(seed),
        training_sha256=np.array(sp.signature()),
        release=np.array(VERSION),
        wheel_sha256=np.array(WHEEL_SHA256),
    )
    return res


def verify(t, arm, fold, seed, signature):
    if arm in ll.ARMS:
        with patch.object(ll.prev, "reference", return_value=signature):
            return ll.verify(t, arm, fold, seed)
    if (
        (t["arm"].item(), t["fold"].item(), t["seed"].item()) != (arm, fold, seed)
        or t["training_sha256"].item() != signature
        or t["release"].item() != VERSION
        or t["wheel_sha256"].item() != WHEEL_SHA256
    ):
        raise ValueError("Wrong settings")
    status = t["status"].item()
    if status != "completed":
        if status not in ("LinAlgError", "_LinAlgError", "FloatingPointError"):
            raise ValueError("Unexpected failure")
        return status
    for step in STEPS:
        x = t[f"support_{step}"]
        if x.shape != (2, 64, 8) or not np.isfinite(x).all():
            raise ValueError("Invalid output")
    for k in (0, 1):
        key = f"arm{k}."
        model = Conditional(16, 8)
        model.net.load_state_dict(
            {n: torch.from_numpy(t[key + "net." + n]) for n in model.net.state_dict()}
        )
        model.select(k)
        z = t[key + "centers"]
        if z.shape != (64, 16) or not np.isfinite(z).all():
            raise ValueError("Wrong prior")
        pred = model(torch.from_numpy(z)).detach().numpy()
        np.testing.assert_array_equal(pred, t[f"support_{STEPS[-1]}"][k])
    return status


def train(folder, arm, fold, seed, check):
    eligible()
    p = path(arm, fold, seed)
    if not check and p.exists():
        raise FileExistsError("Previous attempt")
    MODELS.mkdir(exist_ok=True)
    sp, _, _ = ld.training(folder, fold)
    t = fit(sp, arm, seed)
    status = verify(t, arm, fold, seed, ld.manifest()["training"][fold])
    if check:
        with np.load(p, allow_pickle=False) as old:
            if set(old.files) != set(t) or any(
                v.shape != old[k].shape
                or v.dtype != old[k].dtype
                or v.tobytes() != old[k].tobytes()
                for k, v in t.items()
            ):
                raise ValueError("Changed predictions")
    else:
        tmp = p.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f, **t)
        tmp.replace(p)
    print(arm, fold, seed, status, flush=True)


def lock(check=True):
    torch.set_num_threads(1)
    eligible()
    if set(MODELS.glob("*.npz")) != {path(*args) for args in jobs()}:
        raise ValueError("Incomplete experiment")
    files = [
        HERE / k
        for k in (
            "lung_fit.py",
            "lung/inputs.json",
            "labels/lock.json",
            "v21/lock.json",
            "v17.py",
            "balance.py",
            "label_fit.py",
            "label_lock.py",
            "control_v21.py",
            "labels/controls.csv",
            "v21_controls.csv",
        )
    ]
    status = {}
    expected = ld.manifest()["training"]
    complete = set(ARMS)
    for arm, fold, seed in jobs():
        p = path(arm, fold, seed)
        files.append(p)
        with np.load(p, allow_pickle=False) as t:
            status[p.name] = verify(t, arm, fold, seed, expected[fold])
        if status[p.name] != "completed":
            complete.discard(arm)
    receipt = {
        "release": VERSION,
        "wheel": WHEEL_SHA256,
        "plan": ld.PIN,
        "status": status,
        "files": {str(f.relative_to(HERE)): ld.sha(f) for f in files},
    }
    ld.save(ld.ROOT / "lock.json", ld.encode(receipt), check)
    return tuple(k for k in ARMS if k in complete)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train", type=Path)
    p.add_argument("--job", type=int, choices=range(len(list(jobs()))))
    p.add_argument("--lock", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.train:
        ld.check_folder(a.train)
        for i, job in enumerate(jobs()):
            if a.job is None or i == a.job:
                train(a.train, *job, a.check)
    if a.lock:
        print("Complete methods", lock(a.check))
    elif not a.train:
        p.error("Train or verify a full set")
