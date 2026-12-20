"""Refit the paired basal-to-differentiated comparison with both labels in each update."""

import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

import airway_data as a
import lung_fit as lf

OLD = a.ROOT / "cilia"
OUT = a.HERE / "transition"
ARM = ("v21-mixed", "v17-mixed")
FOLDS = tuple(range(4))
PLAN = "56c77e90db293ffbe5f1d4be7b5f9a3c75041154"

with patch.object(sys, "path", [str(OLD), *sys.path]):
    import paired_model as pm
    import validate as validation

if validation.HERE != OLD or pm.HERE != OLD:
    raise ImportError("Wrong cilia code")


def save(name, value, check):
    a.cd.publish(OUT / name, value, check)


def read(name):
    return a.cd.read(OUT / name)


def matrices(src):
    if not __debug__:
        raise ValueError("Assertions required")
    x = pm.paired(src)
    if (
        x.shape != (24, 23623)
        or not x.columns.is_unique
        or not np.isfinite(x.to_numpy()).all()
    ):
        raise ValueError("Array shape")
    return x


def folds(x):
    previous = a.cd.read(OLD / "folds.csv")
    for k in FOLDS:
        for n in pm.SIZES:
            f = pm.build(x, k, n)
            s = f.space
            old = previous[(previous.fold == k) & (previous.limit == n)]
            if (
                old.donor.tolist() != list(pm.SUBJECTS)
                or set(old.training_hash) != {s.signature()}
                or not np.array_equal(old.role == "train", np.isin(range(12), s.train))
                or not np.array_equal(old.role == "test", np.isin(range(12), f.hold))
            ):
                raise ValueError(f"Different fold {k}/{n}")
            for label in (0, 1):
                ix = (s.labels == label) & np.isin(s.donor, s.train)
                np.testing.assert_array_equal(s.donor[ix], np.sort(s.train))
            yield k, n, f


def files():
    for script in [
        "paired_model.py",
        "validate.py",
        "folds.csv",
        "axes.csv.gz",
        "separate_axes.csv.gz",
    ]:
        yield OLD / script
    for script in [
        "cilia_fit.py",
        "v17.py",
        "airway_data.py",
        "label_fit.py",
        "label_lock.py",
        "lung_fit.py",
        "CILIA_PLAN.md",
    ]:
        yield a.HERE / script
    yield a.ROOT / "basal/cohort.py"


def receipt(x):
    rows = []
    for k, n, f in folds(x):
        rows.append(
            {
                "fold": k,
                "limit": n,
                "name": f.space.name,
                "n": len(f.train),
                "test": len(f.hold),
                "training": f.space.signature(),
            }
        )
    return {
        "arms": ARM,
        "release": lf.VERSION,
        "wheel": lf.WHEEL_SHA256,
        "inputs": {str(p.relative_to(a.ROOT)): a.cd.stamp(p) for p in files()},
        "folds": rows,
        "plan": PLAN,
    }


def path(name, arm, s):
    return OUT / "models" / f"{name}-{arm}-{s}.npz"


def load(sp, arm, s):
    with np.load(path(sp.name, arm, s), allow_pickle=False) as t:
        status = lf.verify(t, arm, sp.name, s, sp.signature())
        if status != "completed":
            raise ValueError("Failed comparison")
        return {k: t[k] for k in t}


def jobs(x):
    done = set()
    for k, n, f in folds(x):
        sp = f.space
        if sp.name in done:
            continue
        done.add(sp.name)
        for arm in ARM:
            for seed in a.SEEDS:
                yield k, sp, arm, seed


def run(x, fold, check):
    save("inputs.json", receipt(x), True)
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    for k, sp, arm, s in jobs(x):
        if fold is not None and fold != k:
            continue
        outfile = path(sp.name, arm, s)
        if outfile.exists() and not check:
            load(sp, arm, s)
            continue
        t = lf.fit(sp, arm, s)
        status = lf.verify(t, arm, sp.name, s, sp.signature())
        if check:
            old = load(sp, arm, s)
            if set(t) != set(old) or any(
                v.shape != old[key].shape
                or v.dtype != old[key].dtype
                or v.tobytes() != old[key].tobytes()
                for key, v in t.items()
            ):
                raise ValueError("Changed training")
        else:
            tmp = outfile.with_suffix(".tmp")
            with tmp.open("wb") as h:
                np.savez_compressed(h, **t)
            tmp.replace(outfile)
        print(sp.name, arm, s, status, flush=True)


def lock(x, check=True):
    save("inputs.json", receipt(x), True)
    records = {}
    for k, sp, arm, s in jobs(x):
        load(sp, arm, s)
        p = path(sp.name, arm, s)
        records[p.name] = a.cd.stamp(p)
    if set(records) != {p.name for p in (OUT / "models").glob("*.npz")}:
        raise ValueError("Unexpected files")
    save(
        "models.json",
        {"inputs": a.cd.stamp(OUT / "inputs.json"), "fits": records},
        check,
    )
    return len(records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("--check", action="store_true")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--lock", action="store_true")
    group.add_argument("--fold", type=int, choices=FOLDS)
    arg = p.parse_args()
    lf.eligible()
    x = matrices(arg.src)
    if arg.prepare:
        save("inputs.json", receipt(x), arg.check)
        print("Planned", len(list(jobs(x))))
    elif arg.lock:
        print("Checked", lock(x, arg.check))
    else:
        run(x, arg.fold, arg.check)
