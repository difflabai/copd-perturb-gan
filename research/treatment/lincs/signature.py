"""Build equal-line drug signatures, retaining the acquired levels and projections."""

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from catalogue import HERE, paths, save

sys.path.insert(0, str(HERE.parent / "morphology"))
from profiles import write_or_check

NINE = ("A375", "A549", "HCC515", "HA1E", "HT29", "MCF7", "PC3", "VCAP", "HEPG2")
ANCHORS = {"copd": [0.5, 5.0], "osteo": [3.0], "alz": [1.0]}
AXES = ("empirical", "v17", "separate")


def unit(a):
    x = np.asarray(a, float)
    nz = np.linalg.norm(x, axis=-1, keepdims=True)
    return np.divide(x, nz, out=np.zeros_like(x), where=nz > 0)


def nearest(table, anchor):
    t = table.copy()
    assert (t.pert_dose > 0).all() and t.sig_id.is_unique
    t["distance"] = abs(np.log2(t.pert_dose / anchor)).round(11)
    pair = ["key", "cell_iname"]
    first = t.sort_values(pair + ["distance", "pert_dose"]).drop_duplicates(pair)
    return t.merge(
        first[pair + ["pert_dose"]],
        on=pair + ["pert_dose"],
        how="inner",
        validate="m:1",
    ).sort_values(pair + ["sig_id"])


def mean_lines(x, codes):
    vals = np.asarray(x, float)
    q = np.zeros((max(codes) + 1, x.shape[1]), float)
    np.add.at(q, codes, vals)
    return (q / np.bincount(codes)[:, None]).mean(0)


def directions(root, genes):
    base = root.parent / "current_v17"
    joint = pd.read_csv(base / "directions.csv", index_col="gene")
    sep = pd.read_csv(base / "independent_directions.csv", index_col="gene")
    assert joint.index.is_unique and sep.index.is_unique
    empir = joint.filter(regex="-empirical$")
    train = joint.drop(columns=empir.columns)
    assert len(train.columns) == len(sep.columns) == 2 * len(empir.columns)
    axes = {}
    masks = {}
    for name, mat in zip(AXES, [empir, train, sep]):
        means = mat.mean(axis=1)
        ok = np.isin(genes, means.index)
        w = means.reindex(genes[ok]).to_numpy()
        masks[name] = ok
        axes[name] = -unit(w)
    return masks, axes


def readouts(root, genes, lm):
    out = {}
    counts = []
    for space, mask in [("landmark", lm), ("expanded", np.ones_like(lm))]:
        masks, axes = directions(root, genes[mask])
        out[space] = (masks, axes)
        for name, v in axes.items():
            counts.append(
                (space, name, int(mask.sum()), len(v), int(np.count_nonzero(v)))
            )
    return out, pd.DataFrame(
        counts, columns=["space", "reference", "total", "common", "weighted"]
    )


def summarize(t, x, genes, lm, anchor, axes):
    # Normalize each signature before averaging so that one cell line,
    # one extra level or a duplicated experiment cannot set the scale.
    rows = []
    vectors = {}
    for key, z in t.groupby("key", sort=True):
        code, lines = pd.factorize(z.cell_iname, sort=True)
        sample = x[z.row.to_numpy()]
        line = z.drop_duplicates("cell_iname")
        results = {
            "key": key,
            "anchor": anchor,
            "signatures": len(z),
            "lines": len(lines),
            "min_um": line.pert_dose.min(),
            "median_um": line.pert_dose.median(),
            "max_um": line.pert_dose.max(),
            "nearest_factor": 2 ** line.distance.min(),
            "within_two": int((line.distance <= 1).sum()),
            "exact_um": int((line.distance == 0).sum()),
        }
        for space, data in [("landmark", sample[:, lm]), ("expanded", sample)]:
            direction = mean_lines(unit(data), code)
            masks, basis = axes[space]
            if space == "landmark":
                assert np.linalg.norm(direction) > 0
                vectors[key] = unit(direction)
                results["agreement"] = np.linalg.norm(direction)
            for name, w in basis.items():
                results[space + "_" + name] = unit(direction[masks[name]]) @ w
        rows.append(results)
    data = (
        pd.DataFrame.from_dict(vectors, orient="index", columns=genes[lm])
        .rename_axis("key")
        .reset_index()
    )
    data.insert(1, "anchor", anchor)
    return pd.DataFrame(rows), data


def transform(d, root, ids, x, genes, lm, write):
    z = pd.read_csv(root / "signatures.csv")
    z = z[z.available].copy()
    z["row"] = pd.Index(ids).get_indexer(z.sig_id)
    assert z.row.min() >= 0 and z.row.is_unique
    z["ok"] = np.isfinite(x[z.row]).all(1) & (
        np.linalg.norm(x[z.row][:, lm], axis=1) > 0
    )
    write_or_check(root / "invalid.csv", z[~z.ok][["key", "sig_id"]], write)
    z = z[z.ok]
    axes, counts = readouts(root, genes, lm)
    save(root / "axes.csv", counts, write)
    choices = []
    vectors = []
    summary = []
    for anchor in ANCHORS[d]:
        t = nearest(z, anchor)
        choices.append(t.assign(anchor=anchor))
        for group, u in [("full", t), ("nine", t[t.cell_iname.isin(NINE)])]:
            q, v = summarize(u, x, genes, lm, anchor, axes)
            summary.append(q.assign(pool=group))
            vectors.append(v.assign(pool=group))
    choices = pd.concat(choices, ignore_index=True)
    summary = pd.concat(summary, ignore_index=True)
    vectors = pd.concat(vectors, ignore_index=True)
    write_or_check(
        root / "selected_levels.csv.gz",
        choices[["key", "anchor", "cell_iname", "pert_dose", "sig_id"]],
        write,
    )
    write_or_check(root / "summary.csv", summary, write)
    write_or_check(root / "vectors.csv.gz", vectors, write)
    print(
        d,
        summary.groupby("pool").key.nunique().to_dict(),
        "with a dose within twofold for every anchor",
        summary.query("pool=='full'").groupby("key").within_two.min().gt(0).sum(),
        flush=True,
    )
    if d == "copd":
        v = (
            vectors[vectors.pool == "full"]
            .set_index(["key", "anchor"])
            .drop(columns="pool")
        )
        a = v.xs(0.5, level=1)
        b = v.xs(5.0, level=1).loc[a.index]
        doses = (
            choices.groupby(["key", "anchor", "cell_iname"])
            .pert_dose.first()
            .unstack("anchor")
        )
        assert doses.notna().all().all()
        change = (doses[0.5] != doses[5.0]).groupby("key").sum()
        equal = pd.DataFrame(
            {"cosine": (a * b).sum(1), "changed_lines": change}
        ).reset_index()
        write_or_check(root / "dose.csv", equal, write)


def main(write):
    with np.load(Path(os.environ["LINCS"]) / "enrolled.npz") as p:
        ids = p["all_ids"][p["rows"]]
        x = p["values"]
        genes = p["genes"]
        lm = p["landmarks"]
    for d, root in paths().items():
        transform(d, root, ids, x, genes, lm, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)
