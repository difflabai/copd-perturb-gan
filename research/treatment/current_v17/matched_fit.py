"""Withhold a donor and every time point before fitting any part of a drug response."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import lung_fit as lf
import matched_data as d
from matched_data import ARM, KEYS, a, save, v17
from matched_data import ROOT as OUT


@dataclass
class Pairs:
    name: str
    genes: np.ndarray
    donor: np.ndarray
    time: np.ndarray
    control: np.ndarray
    active: np.ndarray

    def validate(self):
        n = len(self.donor)
        if (
            self.name not in KEYS
            or self.control.shape != self.active.shape
            or self.control.shape != (n, len(self.genes))
            or len(self.time) != n
        ):
            raise ValueError("Paired matrix shape")
        if (
            len(set(zip(self.donor, self.time, strict=True))) != n
            or not np.isfinite([self.control, self.active]).all()
            or len(set(self.genes)) != len(self.genes)
        ):
            raise ValueError("Duplicate or incomplete pairs")
        if self.name == d.AZM:
            expected = {(h, i) for h in (6, 24) for i in d.az_pairs(h)}
        else:
            expected = {(6, i) for i in range(1, 7)}
        if set(zip(self.time, self.donor, strict=True)) != expected:
            raise ValueError("Mismatched culture design")

    def delta(self):
        return self.active - self.control


@dataclass
class Fit:
    space: v17.Space
    loading: np.ndarray
    direct: np.ndarray
    projected: np.ndarray
    hold: int


def pairs(folder):
    z = d.load(folder, "hbe")
    people = np.arange(1, 7)
    for name, b, x in [(d.ADD, "form", "bud + form"), (d.BUD, "control", "bud")]:

        def values(key):
            return z.loc[[d.hbe_title(key, i) for i in people]].to_numpy()

        p = Pairs(
            name,
            np.asarray(z.columns, dtype=str),
            people.copy(),
            np.full(6, 6),
            values(b),
            values(x),
        )
        p.validate()
        yield p
    y = d.load(folder, "azithromycin")
    days = [(h, i) for h in [24, 6] for i in d.az_pairs(h)]
    hr, person = np.array(days).T

    def records(drug):
        return y.loc[[d.az_title(drug, h, i) for h, i in days]].to_numpy()

    p = Pairs(
        d.AZM,
        np.asarray(y.columns, dtype=str),
        person,
        hr,
        records("PBS"),
        records("AZIT"),
    )
    p.validate()
    yield p


def weights(people):
    _, index, n = np.unique(people, return_inverse=True, return_counts=True)
    v = 1.0 / (len(n) * n[index])
    np.testing.assert_allclose(np.bincount(index, weights=v), 1 / len(n), atol=1.0e-14)
    return v


def build(p, omit):
    p.validate()
    held = np.array([omit], int)
    train = np.unique(p.donor[p.donor != omit])
    if omit not in p.donor:
        raise ValueError("No such donor")
    keep = np.flatnonzero(p.donor != omit)
    n = len(p.donor)
    idx = np.r_[keep, keep + n]
    w = weights(p.donor[keep])
    v = np.tile(w, 2) / 2
    x = np.vstack([p.control, p.active])
    # Weight the two conditions equally, then people, then times within a person.
    train_x = x[idx]
    mean = v @ train_x
    y = train_x - mean
    var = v @ (y * y)
    which = np.argsort(-var, kind="stable")[:256]
    if len(which) != 256:
        raise ValueError("Less than 256 genes")
    corrected = 1.0 - v @ v
    _, s, vt = np.linalg.svd(
        y[:, which] * np.sqrt(v[:, None] / corrected), full_matrices=False
    )
    if s[v17.DIM - 1] < 1.0e-8:
        raise ValueError("Not enough training rank")
    dual = vt[: v17.DIM].T / s[: v17.DIM]
    z = (x[:, which] - mean[which]) @ dual
    u = z[idx]
    np.testing.assert_allclose(
        (u.T * v) @ u / corrected, np.eye(v17.DIM), rtol=0, atol=1.0e-10
    )
    beta = (u.T * v) @ y / corrected
    direct = w @ p.delta()[keep]
    projected = (w @ (z[n + keep] - z[keep])) @ beta
    sp = v17.Space(
        f"{p.name}-omit{omit}",
        z.astype(np.float32),
        np.repeat([0, 1], n),
        np.tile(p.donor, 2),
        train,
        held,
        p.genes[which],
        dual,
    )
    sp.validate()
    return Fit(sp, beta, direct, projected, int(omit))


def receipt(x):
    records = []
    for p in x:
        for person in np.unique(p.donor):
            f = build(p, person)
            sp = f.space
            records.append(
                {
                    "name": sp.name,
                    "training": sp.signature(),
                    "test": int(person),
                    "donors": len(sp.train),
                    "pairs": int((p.donor != person).sum()),
                }
            )
    files = [
        OUT / "cultures.json",
        a.HERE / "matched_fit.py",
        *[a.HERE / f for f in ("lung_fit.py", "label_fit.py", "balance.py", "v17.py")],
        a.ROOT / "formulation.json",
    ]
    if len(records) != 16:
        raise ValueError("Split count")
    return {
        "arm": ARM,
        "release": lf.VERSION,
        "wheel": lf.WHEEL_SHA256,
        "files": {p.name: a.cd.stamp(p) for p in files},
        "folds": records,
    }


def jobs(x):
    for p in x:
        for i in np.unique(p.donor):
            sp = build(p, i).space
            for j, seed in enumerate(a.SEEDS):
                yield (2 * (int(i) - 1) + j) % 4, sp, ARM, seed


def path(name, arm, s):
    return OUT / "models" / f"{name}-{arm}-{s}.npz"


def load(sp, arm, s):
    with np.load(path(sp.name, arm, s), allow_pickle=False) as t:
        status = lf.verify(t, arm, sp.name, s, sp.signature())
        if status != "completed":
            raise ValueError("Failed comparison")
        return {k: t[k] for k in t}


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
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--lock", action="store_true")
    group.add_argument("--fold", type=int, choices=range(4))
    args = p.parse_args()
    lf.eligible()
    x = list(pairs(args.folder))
    if args.prepare:
        save("inputs.json", receipt(x), args.check)
        print("Fits", len(list(jobs(x))))
    elif args.lock:
        print("Checked", lock(x, args.check))
    else:
        run(x, args.fold, args.check)
