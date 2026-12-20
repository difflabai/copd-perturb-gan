"""Prepare smoking-matched comparisons without opening either new treatment matrix."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

import context_data as cd
import lung_data as ld
from v17 import HERE, SEEDS, STEPS

ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cessation"))
import replication as rep
import smoke_inputs as source

FIRST = "GSE37147"
GROUPS = (
    "followup_former",
    "followup_current",
    "excluded_former",
    "excluded_current",
    "small_current_current",
    "small_former_former",
)
SITES = (FIRST, FIRST, FIRST, FIRST, "GSE11784", "GSE56341")
FOLD = 3
SEED = 20261220
SIZES = ("half", "all")
OUT = HERE / "airway"
PROTOCOL = "7411e1f2b436d79240a15428cc53b4e7b35642e8"
PINS = {
    "GSE119314_series_matrix.txt.gz": "9dec3a90b7ae6e598c5d83cc3a72d152bfb298529d78e5ce82fe6bb16cb844b8",
    "GPL10558.annot.gz": "c914fdbe1130906ce3b9c97f5a75280591c89c617c168fb687c641f683e76b45",
}
PANEL = "861"
LARGE = "shared"
ARM = "v21-mixed"


def save(f, t, check):
    cd.publish(OUT / f, t, check)


def read(f):
    return cd.read(OUT / f)


def inputs(data):
    source.validate(data, rep.OTHER)
    if cd.stamp(ROOT / "decline/mapping.csv") != source.WEIGHTS["decline/mapping.csv"]:
        raise ValueError("Changed probe dictionary")
    a, b = rep.same_study(data)
    blocks = {
        "small_current": rep.small_current(data),
        "small_former": rep.small_former(data),
    }
    key = rep.symbols(data, blocks, False)
    samples = [("followup", *a), ("excluded", *b)]
    for prefix, (meta, x, ids) in blocks.items():
        value = np.log2(x.clip(lower=1)) if prefix == "small_current" else x
        y = source.mapped(value, ids.map(key))
        samples.append((prefix, meta, y))
    v = {}
    for name, meta, t in samples:
        if (
            not meta.index.equals(t.index)
            or not meta.index.is_unique
            or not t.columns.is_unique
        ):
            raise ValueError("Bad study order")
        for k, status in enumerate(("former", "current")):
            if name == "small_current" and k == 0 or name == "small_former" and k == 1:
                continue
            ok = meta.current.eq(k)
            v[name + "_" + status] = (meta.loc[ok].copy(), t.loc[ok].copy())
    if (
        tuple(v) != GROUPS
        or not pd.Index([i for m, _ in v.values() for i in m.index]).is_unique
    ):
        raise ValueError("Group order or duplicate sample")
    return v


def groups(archive):
    shared = sorted(set.intersection(*(set(x.columns) for _, x in archive.values())))
    old = (
        cd.read(ROOT / "repurpose/contrasts.csv.gz")
        .set_index("gene")
        .replace("", np.nan)
        .astype(float)
    )
    panel = (
        cd.read(ROOT / "tissue_check/trial_effects.csv.gz")
        .gene.drop_duplicates()
        .to_list()
    )
    if len(panel) != 861 or not set(panel) <= set(shared):
        raise ValueError("Missing primary genes")
    for name, (t, v) in archive.items():
        delta = v[t.copd == 1].mean(0) - v[t.copd == 0].mean(0)
        np.testing.assert_allclose(
            delta.reindex(old.index),
            old[name],
            rtol=2e-10,
            atol=1.0e-10,
            equal_nan=True,
        )
    return np.asarray(shared, dtype=str), np.asarray(panel, dtype=str)


def partitions(y):
    cv = StratifiedKFold(FOLD, shuffle=True, random_state=SEED)
    for f, (train, test) in enumerate(cv.split(np.arange(len(y)), y)):
        rng = np.random.default_rng(SEED + 100 + f)
        keep = []
        for k in (0, 1):
            which = train[y[train] == k]
            keep.extend(rng.permutation(which)[: max(5, (len(which) + 1) // 2)])
        yield f, train, test, np.sort(keep).astype(int) if len(keep) >= 10 else train


def build(payload, g, f, size):
    x = payload["data"]
    y = payload["labels"]
    train = payload[f"{size}_{f}"]
    held = payload[f"test_{f}"]
    # Omitted training people never enter the fit or the reserved comparison.
    rows = np.r_[train, held]
    n = len(train)
    if np.unique(rows).size != len(rows):
        raise ValueError("Repeated participant")
    sp, mean, panel = ld.create(
        x[rows],
        y[rows],
        np.arange(n),
        np.arange(n, len(rows)),
        payload["genes"],
        f"air{g}-{f}-{size}",
    )
    return sp, x[rows], mean, panel


def summary(g, t):
    out = []
    for k in (0, 1):
        z = t[t.copd.eq(k)]
        row = {
            "series": SITES[g],
            "stratum": GROUPS[g],
            "copd": k,
            "n": len(z),
            "men": int(z.male.sum()),
        }
        for col in ["age", "fev1_pct", "pack_years", "years_quit"]:
            v = z[col] if col in z else pd.Series(dtype=float)
            row[col + "_n"] = int(v.count())
            row[col] = v.median() if v.count() > 0 else np.nan
        out.append(row)
    return out


def cache(folder, g):
    data = json.loads((OUT / "inputs.json").read_text())
    with np.load(folder / f"air-{g}.npz", allow_pickle=False) as z:
        p = {k: z[k] for k in z}
    if data["data"][GROUPS[g]] != {k: ld.digest(a) for k, a in p.items()}:
        raise ValueError("Changed private inputs")
    return p


def manifest():
    t = json.loads((OUT / "inputs.json").read_text())
    if t["protocol"] != PROTOCOL or any(
        cd.stamp(ROOT / k) != v for k, v in t["files"].items()
    ):
        raise ValueError("Training change")
    return t


def prepare(data, folder, check):
    if not __debug__:
        raise ValueError("Assertions required")
    ld.check_folder(folder)
    archive = inputs(data)
    genes, panel = groups(archive)
    record = {
        "protocol": PROTOCOL,
        "training": {},
        "data": {},
        "series": rep.OTHER,
        "test_sources": PINS,
        "panel": len(panel),
        "genes": len(genes),
        "seeds": list(SEEDS),
        "checkpoints": list(STEPS),
    }
    summary_rows = []
    fits = []
    for g, name in enumerate(GROUPS):
        m, t = archive[name]
        summary_rows.extend(summary(g, m))
        x = t[genes].to_numpy(float)
        y = m.copd.to_numpy(np.int64)
        z = {"genes": genes, "panel": panel, "labels": y, "data": x}
        for f, tr, te, half in partitions(y):
            z[f"half_{f}"] = half
            z[f"all_{f}"] = tr
            z[f"test_{f}"] = te
            for size in SIZES:
                sp, _, _, _ = build(z, g, f, size)
                record["training"][sp.name] = sp.signature()
                fits.append(
                    {
                        "name": sp.name,
                        "stratum": name,
                        "size": size,
                        "fold": f,
                        "n": len(sp.train),
                        "test": len(sp.test),
                        "all_n": len(tr),
                        "same": np.array_equal(half, tr),
                        "cases": int(sp.labels[sp.train].sum()),
                        "held_cases": int(sp.labels[sp.test].sum()),
                    }
                )
        record["data"][name] = {k: ld.digest(u) for k, u in z.items()}
        np.savez_compressed(folder / f"air-{g}.npz", **z)
    save("people.csv", pd.DataFrame(summary_rows), check)
    save("folds.csv", pd.DataFrame(fits), check)
    save(
        "symbols.csv",
        pd.DataFrame({"gene": genes, "primary": np.isin(genes, panel)}),
        check,
    )
    record["files"] = {
        str(f.relative_to(ROOT)): cd.stamp(f)
        for f in [
            HERE / "AIRWAY_PLAN.md",
            HERE / "airway_data.py",
            HERE / "lung_data.py",
            HERE / "lung_fit.py",
            HERE / "v17.py",
            HERE / "label_fit.py",
            ROOT / "cessation/replication.py",
            ROOT / "cessation/smoke_inputs.py",
            ROOT / "cessation/small_map.csv",
            ROOT / "decline/mapping.csv",
            ROOT / "repurpose/contrasts.csv.gz",
            OUT / "people.csv",
            OUT / "folds.csv",
            OUT / "symbols.csv",
        ]
    }
    save("inputs.json", record, check)
    manifest()
    for g in range(len(GROUPS)):
        cache(folder, g)
    print(
        "six strata",
        sum(len(m) for m, _ in archive.values()),
        len(genes),
        len(panel),
        len(record["training"]),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    prepare(a.data, a.folder, a.check)
