"""Pair six whole laboratory donors with prior independent study participant resamples."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_cultures as c
    from inhaler_cultures import HERE, PAIR, ROOT, e, old, publish, read, stamp
require_local(c, e, old)
OUT = ROOT / "resample.csv"
LOCK = ROOT / "resample.json"


def paired(x, y, w, z):
    if (
        x.shape[1] != y.shape[1]
        or w.shape[0] != z.shape[0]
        or w.shape[1] != len(x)
        or z.shape[1] != len(y)
    ):
        raise ValueError("Unpaired weights")
    a = x - x.mean(-1, keepdims=True)
    b = y - y.mean(-1, keepdims=True)

    def length(t, v):
        return np.sqrt(((v @ (t @ t.T)) * v).sum(-1))

    den = length(a, w) * length(b, z)
    if (den <= 1e-12).any() or not np.isfinite(den).all():
        raise ValueError("Invalid match")
    return (((w @ (a @ b.T)) * z).sum(-1)) / den


def row(x, w, refs, z):
    p = []
    for v in refs:
        p.append(paired(x, v, w, z))
    a, b = p
    return np.stack([a, b, a - b], axis=1)


def calculate(raw, samples, donors, cols, data):
    idx = pd.Index(raw[-1].gene)
    records = []
    r = read(ROOT / "trial.csv").set_index(["study", "profiles"], verify_integrity=True)
    arr = np.random.default_rng(c.SEED).integers(0, 6, (5000, 6))
    dw = np.vstack(
        [np.full((1, 6), 1 / 6), (1 - np.eye(6)) / 5, np.eye(6)[arr].mean(1)]
    )
    if len(np.unique(arr, axis=0)) < 4000:
        raise ValueError("Resampling lost variability")
    for study in ("DISARM", "Healthy"):
        t, weights, k = data[study]
        if k != old.MAIN or len(weights[1]) != 5000:
            raise ValueError("Unexpected comparison")
        g = idx.intersection(t.columns, sort=False)
        for source in ("donors", "BEAS 6h"):
            for panel in samples[source].values():
                g = g.intersection(panel.index, sort=False)
        x = t[g].to_numpy()
        for source in ("donors", "BEAS 6h"):
            for cond in ("single", "added"):
                key = source + " " + cond
                prev = r.loc[(study, key), :]
                if len(g) != prev.genes:
                    raise ValueError("Changed shared genes")
                if source == "donors":
                    ix = cols.get_indexer(g)
                    if (ix < 0).any():
                        raise ValueError("Unknown laboratory gene")
                    refs = [donors[cond][:, i, :][:, ix] for i in range(2)]
                    z = dw
                    w = np.vstack([np.tile(weights[0], (7, 1)), weights[1]])
                    n = 6
                else:
                    refs = [
                        samples[source][cond].loc[g, name].to_numpy()[None]
                        for name in PAIR
                    ]
                    z = np.ones((5001, 1))
                    w = np.vstack([weights[0], weights[1]])
                    n = 0
                v = row(x, w, refs, z)
                np.testing.assert_allclose(
                    v[0], [prev.bud, prev.form, prev.gap], rtol=0, atol=1e-11
                )
                lo, hi = np.quantile(v[n + 1 :], [0.025, 0.975], axis=0)
                if not n:
                    np.testing.assert_allclose(
                        [lo[2], hi[2]], [prev.low, prev.high], rtol=0, atol=2e-11
                    )
                stats = {
                    "study": study,
                    "profiles": key,
                    "donors": n,
                    "people": len(x),
                    "genes": len(g),
                    "draws": 5000,
                }
                for j, label in enumerate(("bud", "form", "gap")):
                    stats.update(
                        {
                            label: v[0, j],
                            label + "_low": lo[j],
                            label + "_high": hi[j],
                            label + "_positive": (v[n + 1 :, j] > 0).mean(),
                            label + "_worst_omit": np.min(v[1 : n + 1, j])
                            if n
                            else np.nan,
                        }
                    )
                records.append(dict(**stats, stable=lo[0] > 0 and lo[2] > 0))
    return pd.DataFrame(records)


def receipt():
    return {
        p.name: stamp(p)
        for p in [
            c.ARCHIVE,
            HERE / "INHALER_RESAMPLE.md",
            HERE / "inhaler_resample.py",
            OUT,
        ]
    }


def run(folder, disarm, src, check):
    if json.loads(c.ARCHIVE.read_text())["files"] != c.receipt():
        raise ValueError("Changed earlier comparison")
    if folder and disarm and src:
        raw = e.inputs()
        samples, _, donors, cols = c.assay(folder)
        output = calculate(raw, samples, donors, cols, old.contrasts(disarm, src))
        publish(OUT, output, check)
        publish(LOCK, receipt(), check)
    elif any([folder, disarm, src]) or not check:
        raise ValueError("All source folders required")
    if json.loads(LOCK.read_text()) != receipt():
        raise ValueError("Changed resampling archive")
    print(
        read(OUT)[
            [
                "study",
                "profiles",
                "bud_low",
                "bud_high",
                "gap_low",
                "gap_high",
                "stable",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    for k in ("folder", "disarm", "src"):
        a.add_argument(k, type=Path, nargs="?")
    a.add_argument("--check", action="store_true")
    run(**vars(a.parse_args()))
