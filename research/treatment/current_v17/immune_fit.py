"""Compare donor-held-out changes in public macrophage RNA on one platform."""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
import pandas as pd

import matched_fit as mf
import matched_sources as ms
from matched_fit import ARM, a, d, lf

ROOT = a.HERE / "immune"
SOURCE = "GSE100521_series_matrix.txt.gz"
PIN = "04b4fc534d71d069b956a861adebfae6d5897a3d6ac0ae45fe4debc5db44ed18"
ANNO = "GPL10558.annot.gz"
NAMES = "hgnc_complete_set.txt"
GROUPS = {"other": "non CF subject", "cf": "CF patient"}
DRUGS = {"mac": "azithromycin", "steroid": "methylprednisolone"}
N = 6
PEOPLE = np.arange(1, N + 1)


def save(name, t, check):
    a.cd.publish(ROOT / name, t, check)


def check_sources(folder, az, disarm):
    inputs = {
        folder / SOURCE: PIN,
        az / ANNO: a.PINS[ANNO],
        disarm / NAMES: ms.MANIFEST[NAMES],
    }
    for file, stamp in inputs.items():
        if a.cd.stamp(file) != stamp:
            raise ValueError(f"Wrong version of {file.name}")
    return {file.name: stamp for file, stamp in inputs.items()}


def mapped(az, disarm):
    with gzip.open(az / ANNO, "rt") as h:
        n = next(i for i, row in enumerate(h) if row.startswith("ID\t"))
    t = pd.read_csv(
        az / ANNO,
        sep="\t",
        skiprows=n,
        usecols=["ID", "Gene ID"],
        dtype=str,
        keep_default_na=False,
    )
    probe = t.loc[t["Gene ID"].str.fullmatch(r"\d+")].set_index(
        "ID", verify_integrity=True
    )["Gene ID"]
    return (probe + "_at").map(a.source.pp.symbols(disarm / NAMES)).dropna()


def name(group, drug, i):
    end = (
        "cultured in media alone"
        if drug == "control"
        else "stimulated with " + DRUGS[drug]
    )
    return f"MDM from {GROUPS[group]} {i} {end}"


def check_donors(meta):
    if len(meta) != 72:
        raise ValueError("Metadata length")
    for group, who in GROUPS.items():
        for i in PEOPLE:
            for key in ["control", *DRUGS]:
                donor = meta[name(group, key, i)]
                if donor.lower() != f"patient identification number: {who} {i}".lower():
                    raise ValueError("Donor mismatch")


def read(folder, az, disarm):
    check_sources(folder, az, disarm)
    with gzip.open(folder / SOURCE, "rt") as h:
        for r in csv.reader(h, delimiter="\t"):
            if not r:
                continue
            if r[0] == "!Sample_title":
                names = r[1:]
            if r[0] == "!Sample_characteristics_ch1" and r[1].startswith(
                "patient identification"
            ):
                check_donors(dict(zip(names, r[1:], strict=True)))
                break
        else:
            raise ValueError("Missing donor labels")
    select = [
        name(group, k, i)
        for group in GROUPS
        for k in ["control", *DRUGS]
        for i in PEOPLE
    ]
    x = d.matrix(folder / SOURCE, 72).loc[:, select]
    if x.shape != (47287, 36) or x.to_numpy().max() < 1000:
        raise ValueError("Input scale or coverage")
    return np.log2(x.clip(lower=1.0))


class Matched(mf.Pairs):
    def validate(self):
        if self.name not in {g + "-" + k for g in GROUPS for k in DRUGS}:
            raise ValueError("Invalid group or treatment")
        if not np.array_equal(self.donor, PEOPLE) or not np.array_equal(
            self.time, np.full(N, 24)
        ):
            raise ValueError("Paired donors")
        if self.active.shape != self.control.shape or self.active.shape != (
            N,
            len(self.genes),
        ):
            raise ValueError("Incomplete array")
        if (
            len(set(self.genes)) != len(self.genes)
            or not np.isfinite([self.active, self.control]).all()
        ):
            raise ValueError("Invalid values")


def pairs(table):
    for group in GROUPS:

        def values(k, group=group):
            return table.loc[[name(group, k, i) for i in PEOPLE]].to_numpy()

        for k in DRUGS:
            p = Matched(
                group + "-" + k,
                np.array(table.columns, dtype=str),
                PEOPLE.copy(),
                np.full(N, 24),
                values("control"),
                values(k),
            )
            p.validate()
            yield p


def receipt(x, info):
    records = []
    for p in x:
        for uid in PEOPLE:
            sp = mf.build(p, uid).space
            records.append(
                {
                    "name": sp.name,
                    "signature": sp.signature(),
                    "test": int(uid),
                    "training": len(sp.train),
                }
            )
    if len(records) != 24 or len({t["name"] for t in records}) != 24:
        raise ValueError("Fold count")
    files = [
        a.ROOT / "formulation.json",
        *[
            a.HERE / f
            for f in (
                "IMMUNE_PLAN.md",
                "immune_fit.py",
                "matched_data.py",
                "matched_fit.py",
                "matched_sources.py",
                "lung_fit.py",
                "label_fit.py",
                "balance.py",
                "v17.py",
                "airway_data.py",
                "context_data.py",
            )
        ],
    ]
    return {
        "study": info,
        "arm": ARM,
        "release": lf.VERSION,
        "wheel": lf.WHEEL_SHA256,
        "files": {p.name: a.cd.stamp(p) for p in files},
        "folds": records,
    }


def paths(folder, az, disarm):
    info = check_sources(folder, az, disarm)
    raw = read(folder, az, disarm)
    tab, m = d.collapse(raw, mapped(az, disarm))
    data = {
        "pins": info,
        "shape": list(raw.shape),
        "mapped": m,
        "genes": len(tab.columns),
        "hash": d.digest(tab),
    }
    return list(pairs(tab)), data


def path(name, arm, s):
    return ROOT / "models" / f"{name}-{arm}-{s}.npz"


def load(sp, arm, s):
    with np.load(path(sp.name, arm, s), allow_pickle=False) as t:
        status = lf.verify(t, arm, sp.name, s, sp.signature())
        if status != "completed":
            raise ValueError("Failed comparison")
        return {k: t[k] for k in t}


def run(x, fold, check):
    (ROOT / "models").mkdir(parents=True, exist_ok=True)
    for k, sp, arm, s in mf.jobs(x):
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
    records = {}
    for k, sp, arm, s in mf.jobs(x):
        load(sp, arm, s)
        p = path(sp.name, arm, s)
        records[p.name] = a.cd.stamp(p)
    if set(records) != {p.name for p in (ROOT / "models").glob("*.npz")}:
        raise ValueError("Unexpected files")
    save(
        "models.json",
        {"inputs": a.cd.stamp(ROOT / "inputs.json"), "fits": records},
        check,
    )
    return len(records)


def prepare(folder, az, disarm, check=True):
    x, info = paths(folder, az, disarm)
    save("inputs.json", receipt(x, info), check)
    return x


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name_ in ["folder", "az", "disarm"]:
        p.add_argument(name_, type=Path)
    p.add_argument("--check", action="store_true")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--lock", action="store_true")
    group.add_argument("--fold", type=int, choices=range(4))
    args = p.parse_args()
    lf.eligible()
    x = prepare(args.folder, args.az, args.disarm, args.check or not args.prepare)
    if args.prepare:
        print("Fits", len(list(mf.jobs(x))))
    elif args.lock:
        print("Checked", lock(x, args.check))
    else:
        run(x, args.fold, args.check)
