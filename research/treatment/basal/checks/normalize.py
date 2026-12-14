"""Contrast a change of preprocessing with a paired treatment and change tissue."""

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benchmark import unit
from cohort import split
from evaluate import experiment
from wider import METHODS, prepare

from orientation import profile_scale
from read_cel import save


def score_null(z, y):
    """Reference-label permutation, conditional on the two held treatment pairs."""
    assert z.shape[0] == 12 and y.shape == (2, z.shape[1])
    groups = np.full((924, 12), -1 / 6)
    ix = np.asarray(list(itertools.combinations(range(12), 6)))
    groups[np.arange(len(ix))[:, None], ix] = 1 / 6
    np.testing.assert_array_equal(groups[0], np.repeat([1 / 6, -1 / 6], 6))
    gram = z @ z.T
    norms = np.sqrt(np.sum((groups @ gram) * groups, axis=1))
    assert np.all(norms > 0)
    cos = groups @ (z @ unit(y).mean(axis=0)) / norms
    np.testing.assert_allclose(
        cos[0],
        unit(y) @ unit(z[:6].mean(0) - z[6:].mean(0)) @ np.ones(2) / 2,
        atol=1e-9,
    )
    return {
        "cosine": cos[0],
        "ceiling": cos.max(),
        "tail": (cos >= cos[0] - 1e-10).sum(),
        "p": (cos >= cos[0] - 1e-10).mean(),
        "total": len(cos),
    }


def directions(axes, neuron, bone):
    use = axes["pair0"].index
    other = {}
    for name, path in [("neuron", neuron), ("bone", bone)]:
        x = pd.read_csv(
            path / "research/treatment/current_v17/recon_vectors.csv.gz",
            index_col="gene",
        )
        assert x.index.is_unique and np.isfinite(x).all().all()
        use = use.intersection(x.index, sort=False)
        other[name] = pd.DataFrame(
            {m: x[[f"fold{i}-" + m for i in range(3)]].mean(axis=1) for m in METHODS}
        )
    assert len(use) > 5000
    return use, other


def compare(folder, neuron, bone):
    axes = prepare()
    common, other = directions(axes, neuron, bone)
    normal, case, v, q, shared, _ = experiment(folder)
    assert (
        shared.sum() == 7
        and v.columns.equals(q.columns)
        and case.columns.equals(v.columns)
    )
    null, dist, proj = [], [], []
    for scale, fn in [("published", lambda u: u), ("rank", profile_scale)]:
        a, b, c, d = [fn(table) for table in [normal, case, v, q]]
        assert (
            a.index.equals(b.index)
            and b.index.equals(c.index)
            and c.index.equals(d.index)
        )
        for fold, tr, te in split():
            w = axes[fold].loc[a.index]
            mean = a.iloc[:, tr].mean(axis=1).values
            direct = mean - b.iloc[:, tr].mean(axis=1).values
            if scale == "published":
                np.testing.assert_allclose(-w.direct.values, direct, atol=1e-6)
            z = np.r_[a.values[:, tr].T, b.values[:, tr].T]
            y = (d - c).values[:, te].T
            reprocessed = (c - b).values[:, te].T
            null.append({"scale": scale, "fold": fold, **score_null(z, y)})
            for i, donor in enumerate(te):
                u, r = y[i], reprocessed[i]
                v0 = c.iloc[:, donor].values - mean
                pre = np.linalg.norm(v0)
                post = np.linalg.norm(v0 + u)
                dist.append(
                    {
                        "scale": scale,
                        "same_file": shared[donor],
                        "shift": np.linalg.norm(u),
                        "renormalized": np.linalg.norm(r),
                        "cosine": unit(u) @ unit(r),
                        "length_ratio": np.linalg.norm(r) / np.linalg.norm(u),
                        "pre_gap": pre,
                        "post_gap": post,
                        "closer": post < pre,
                        "along": u @ unit(direct),
                        "renormalized_along": r @ unit(direct),
                    }
                )
            for panel, symbols, tissues in [
                ("all", a.index, {"airway": w}),
                ("common", common, {"airway": w, **other}),
            ]:
                for tissue, table in tissues.items():
                    ref = table.loc[symbols]
                    idx = a.index.get_indexer(symbols)
                    assert (idx >= 0).all()
                    for m in METHODS:
                        h = unit(-ref[m].values)
                        for label, vec in [
                            ("treatment", y),
                            ("preprocessing", reprocessed),
                        ]:
                            vec = vec[:, idx]
                            values = vec @ h
                            cos = unit(vec) @ h
                            for j, donor in enumerate(te):
                                if label == "preprocessing" and not shared[donor]:
                                    continue
                                proj.append(
                                    {
                                        "scale": scale,
                                        "panel": panel,
                                        "genes": len(idx),
                                        "tissue": tissue,
                                        "method": m,
                                        "change": label,
                                        "same_file": shared[donor],
                                        "projection": values[j],
                                        "cosine": cos[j],
                                        "positive": int(values[j] > 0),
                                    }
                                )
    rows = []
    for name, g in pd.DataFrame(dist).groupby("scale"):
        for subset, tbl in [("all", g), ("reused", g[g.same_file])]:
            stats = tbl.drop(columns=["scale", "same_file", "closer"]).mean().to_dict()
            rows.append(
                {
                    "scale": name,
                    "subset": subset,
                    "n": len(tbl),
                    "closer": int(tbl.closer.sum()),
                    "positive": int(tbl.along.gt(0).sum()),
                    **stats,
                }
            )
    z = pd.DataFrame(proj)
    by = ["scale", "panel", "genes", "tissue", "method", "change"]
    summary = []
    for name, g in [("all", z[z.change == "treatment"]), ("reused", z[z.same_file])]:
        summary.append(
            g.groupby(by)
            .agg(
                n=("projection", "size"),
                projection=("projection", "mean"),
                cosine=("cosine", "mean"),
                positive=("positive", "sum"),
            )
            .reset_index()
            .assign(subset=name)
        )
    return {
        "normalization.csv": pd.DataFrame(rows),
        "specificity.csv": pd.concat(summary, ignore_index=True),
        "null.csv": pd.DataFrame(null),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("folder", "neuron", "bone"):
        p.add_argument(key, type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, x in compare(args.folder, args.neuron, args.bone).items():
        save(name, x, args.write)
        if name != "specificity.csv":
            print(x.to_string(index=False))
