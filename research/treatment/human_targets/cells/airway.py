"""Separate, conditional, measured and zero checks for the two lung tissues."""

import argparse
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "basal"))
sys.path.insert(0, str(ROOT / "trial_effects"))
from alveolar import (
    KEYS,
    basis,
    class_means,
    empirical,
    expression,
    gene_matrix,
    predict,
    spaces,
)
from evaluate import experiment
from reconstruct import coefficient, estimates, setups
from v17 import STEPS, configuration

FOUR = ("ALDH2", "RARB", "MAPKAPK5", "TGFB2")
GENES = FOUR + ("HDAC6", "PTGDR2", "GSK3B")
METHODS = KEYS + ["zero"]


def observed(cell, fold, source, group, truth, genes, pred, boots=False):
    a, b = truth
    assert len(a) and len(b) and set(a.index).isdisjoint(b.index)
    assert a.index.is_unique and b.index.is_unique
    raw = empirical(truth)
    cuts = np.full((2, len(raw)), np.nan)
    if boots:
        rng = np.random.default_rng(20261212)
        first, second = [
            x.to_numpy()[rng.integers(len(x), size=(5000, len(x)))].mean(1)
            for x in (a, b)
        ]
        cuts = np.quantile(second - first, [0.025, 0.975], axis=0)
    q = pd.DataFrame(
        {
            "cell": cell,
            "fold": fold,
            "source": source,
            "group": group,
            "gene": genes,
            "n_control": len(a),
            "n_copd": len(b),
            "control": a.mean().to_numpy(),
            "copd": b.mean().to_numpy(),
            "delta": raw,
            "low": cuts[0],
            "high": cuts[1],
        }
    )
    for key in KEYS:
        q[key] = pred.loc[genes, key].to_numpy()
    q["zero"] = 0.0
    q["stable"] = q.gene.isin(FOUR)
    assert q.gene.is_unique and np.isfinite(q[METHODS + ["delta"]].to_numpy()).all()
    return q


def held_basal(data):
    archive = pd.read_csv(ROOT / "current_v17/recon_vectors.csv.gz", index_col="gene")
    rows = []
    for s, x, z, mask, idx in setups(data):
        np.testing.assert_allclose(s.coord, z[idx], rtol=1e-5, atol=1e-5)
        genes = pd.Index([g for g in GENES if g in x.columns])
        xy = x.loc[:, genes].to_numpy(float)
        beta = coefficient(z[mask], xy[mask])
        pred = pd.DataFrame(index=genes)
        for key, step, v, _ in estimates(s, beta, xy[idx]):
            if key in KEYS and step in (0, STEPS[-1]):
                np.testing.assert_allclose(
                    v, archive.loc[genes, s.name + "-" + key], atol=1e-9, rtol=1e-7
                )
                pred[key] = v
        hold = ~mask[idx]
        truth = class_means(xy[idx][hold], s.labels[hold], s.donor[hold])
        rows.append(observed("Basal", s.name, "GSE137557", "held", truth, genes, pred))
    return pd.concat(rows, ignore_index=True)


def at2(folder):
    links = pd.DataFrame({"gene": GENES, "unique_symbol": True})
    x, genes, donors = gene_matrix(folder, links)
    rows = []
    seen = set()
    for i, s in enumerate(spaces(folder)):
        with basis(i) as b:
            p = predict(s, b["selected_rows"], x, donors, genes).set_index("gene")
        assert not set(s.test) & seen
        seen.update(s.test)
        mask = np.isin(donors, s.test)
        truth = class_means(x[mask], s.labels[mask], donors[mask])
        rows.append(observed("AT2", s.name, "training_atlas", "held", truth, genes, p))
    full = pd.concat(rows, ignore_index=True)
    assert len(seen) == 12
    pred = full.groupby("gene")[KEYS].mean()
    ext, names, cells = expression(folder, "GSE171541_")
    ids = cells.donor.to_numpy(str)
    assert not seen.intersection(ids)
    assert (
        cells.copd.dtype == np.dtype(bool)
        and cells.groupby("donor").copd.nunique().max() == 1
    )
    matched = genes.intersection(names)
    sel = ext[:, names.get_indexer(matched)].toarray().astype(float)
    truth = class_means(sel, cells.copd.to_numpy(int), ids)
    assert all(len(x) == 2 for x in truth)
    return full, observed("AT2", "mean", "GSE171541", "all", truth, matched, pred)


def atlas(folder, pred):
    paths = [
        folder / k
        for k in ("atlas_counts.csv.gz", "atlas_scores.csv.gz", "atlas_subjects.csv")
    ]
    files = pd.DataFrame(
        [
            {
                "filename": p.name,
                "uncompressed_sha256": hashlib.sha256(
                    gzip.decompress(p.read_bytes())
                    if p.suffix == ".gz"
                    else p.read_bytes()
                ).hexdigest(),
            }
            for p in paths
        ]
    )
    counts = pd.read_csv(paths[0], index_col="gene")
    x = pd.read_csv(paths[1], index_col="gene")
    meta = pd.read_csv(paths[2], dtype={"donor": str})
    pd.testing.assert_frame_equal(
        meta, pd.read_csv(ROOT / "cilia/atlas_subjects.csv", dtype={"donor": str})
    )
    assert meta.donor.is_unique
    assert (
        counts.index.is_unique
        and counts.index.equals(x.index)
        and x.columns.equals(counts.columns)
    )
    np.testing.assert_allclose(
        np.log1p(counts * 10000 / counts.sum(axis=0)), x, rtol=1e-9, atol=1e-10
    )
    genes = pred.index.intersection(x.index)
    frames = []
    counts_by_cell = []
    for cell in ("Basal", "Ciliated", "Club"):
        for group in ("smoking_history", "all"):
            m = meta.loc[meta.primary & (meta[cell] >= 5)]
            if group == "smoking_history":
                m = m[m.smoking_history.eq("yes")]
            keys = m.donor + "_" + cell
            y = m.group.eq("COPD").to_numpy(int)
            counts_by_cell.append(
                {
                    "cell": cell,
                    "group": group,
                    "n_copd": int(y.sum()),
                    "n_control": int((1 - y).sum()),
                    "estimable": set(y) == {0, 1},
                }
            )
            if not len(m) or set(y) != {0, 1}:
                continue
            values = x.loc[genes, keys].T.to_numpy(float)
            truth = class_means(values, y, m.donor.values)
            frames.append(
                observed(
                    cell, "mean", "GSE136831", group, truth, genes, pred, boots=True
                )
            )
    return pd.concat(frames, ignore_index=True), files, pd.DataFrame(counts_by_cell)


def treatment(data):
    old, _, v, q, shared, _ = experiment(data)
    assert shared.sum() == 7
    genes = v.index.intersection(GENES)
    assert q.shape[1] == 8 and q.columns.equals(v.columns)
    delta = q.loc[genes] - v.loc[genes]
    control = old.loc[genes].mean(1)
    gap = v.loc[genes].mean(1) - control
    treated = q.loc[genes].mean(1) - control
    out = pd.DataFrame(
        {
            "n_pairs": 8,
            "vehicle_gap": gap,
            "change": delta.mean(1),
            "treated_gap": treated,
            "increased": (delta > 0).sum(1),
            "decreased": (delta < 0).sum(1),
            "closer": treated.abs() < gap.abs(),
        }
    )
    for cap, sub in ((320, ""), (8192, "extended")):
        z = pd.read_csv(ROOT / "basal" / sub / "predicted.csv.gz", index_col="gene")
        names = [f"pair{i}_quercetin" for i in range(4)]
        a = z[names].reindex(genes)
        out[f"cap{cap}"] = a.mean(1)
        out[f"positive{cap}"] = (a > 0).sum(1).where(a.notna().all(1))
        out[f"negative{cap}"] = (a < 0).sum(1).where(a.notna().all(1))
    return out.rename_axis("gene").reset_index()


def score(p):
    rows = []
    group = ["cell", "source", "group"]
    for cols, v in p[p.stable].groupby(group):
        for k in METHODS:
            prod = v[k] * v.delta
            g = v[v.gene == "ALDH2"]
            rows.append(
                dict(zip(group, cols, strict=True))
                | {
                    "method": k,
                    "n": len(v),
                    "same": int((prod > 0).sum()),
                    "opposite": int((prod < 0).sum()),
                    "zero": int((prod == 0).sum()),
                    "aldh2": int((g[k] * g.delta > 0).sum()),
                    "mse": np.mean((v[k] - v.delta) ** 2)
                    if cols[1] != "GSE136831"
                    else np.nan,
                }
            )
    return pd.DataFrame(rows)


def decision(p, report):
    main = p[p.gene == "ALDH2"]
    train = main[(main.cell == "Basal") & (main.group == "held")]
    smoke = main[(main.cell == "Basal") & (main.group == "smoking_history")]
    at = main[main.source == "GSE171541"]
    c = {
        "basal": len(train) == 4 and (train.delta < 0).all(),
        "smokers": len(smoke) == 1
        and min(smoke.iloc[0].n_copd, smoke.iloc[0].n_control) >= 3
        and smoke.high.iloc[0] < 0,
        "at2": len(at) == 1 and at.delta.iloc[0] < 0,
    }
    c["consistent"] = all(c.values())
    decisions = []
    for cell, group in (("Basal", "smoking_history"), ("AT2", "all")):
        block = report[report.cell == cell]
        test = block[block.group == group].set_index("method")
        hold = block[block.group == "held"].set_index("method")
        complete = (
            len(test) > 0
            and test.loc["separate", "n"] == 4
            and hold.loc["separate", "n"] == (16 if cell == "Basal" else 12)
        )
        sign = complete and test.loc["separate", "aldh2"] == 1
        wins = (
            complete
            and test.loc["separate", "same"]
            > test.loc[["direct", "empirical"], "same"].max()
        )
        lower = (
            hold.loc["separate", "mse"]
            < hold.loc[["direct", "empirical", "zero"], "mse"].min()
        )
        decisions.append(
            dict(
                tissue=cell,
                covered=complete,
                sign=sign,
                wins=wins,
                lower=lower,
                passes=sign and wins and lower,
                **c,
            )
        )
    return pd.DataFrame(decisions)


def main(data, folder, write):
    configuration()
    torch.set_num_threads(1)
    frozen = pd.read_csv(HERE.parent / "two_releases.csv.gz")
    assert set(frozen.loc[frozen.both_5, "gene"]) == set(FOUR)
    b = held_basal(data)
    a, external = at2(folder)
    other, files, counts = atlas(data / "cilia", b.groupby("gene")[KEYS].mean())
    t = treatment(data)
    p = pd.concat([b, a, external, other], ignore_index=True)
    scores = score(p)
    verdict = decision(p, scores)
    avail = []
    for (cell, source), frame in p.groupby(["cell", "source"]):
        for g in GENES:
            avail.append(
                {
                    "cell": cell,
                    "source": source,
                    "gene": g,
                    "available": g in set(frame.gene),
                }
            )
    for name, df in {
        "by_gene": p,
        "checks": scores,
        "decision": verdict,
        "pairs": t,
        "inputs_sha": files,
        "atlas_eligibility": counts,
        "coverage": pd.DataFrame(avail),
    }.items():
        path = HERE / (name + ".csv")
        body = df.to_csv(index=False, float_format="%.12g")
        if write:
            path.write_text(body)
        assert body == path.read_text()
    print(verdict.to_string(index=False))
    print(p[(p.gene == "ALDH2")].round(5).to_string(index=False))
    print(t[t.gene == "ALDH2"].round(7).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("processed", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    main(a.data, a.processed, a.write)
