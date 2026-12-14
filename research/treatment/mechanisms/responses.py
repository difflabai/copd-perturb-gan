"""Only read treatment responses for the partition being evaluated."""

import argparse
import json

import h5py
import numpy as np
import pandas as pd

from enrol import CACHE, CELL, MATRIX, OTHER, PROJECTS, catalogue, loaded, place

# isort: off
from extract import select, verify
from trial_rank import model_tables
from resources import save
# isort: on

ROUND = "2026-12-12-family-transfer"


def area(s):
    return place(s).parents[1] / "rounds" / ROUND


def partitions():
    owners = {}
    groups = {}
    ids = {}
    cohorts = {}
    used = set()
    for s in PROJECTS:
        path = place(s)
        t = loaded(s)
        if not t.key.is_unique or t.test.dtype != bool:
            raise ValueError("Structure index")
        for r in t.itertuples():
            if r.test and (r.seen or r.prior_tau or r.prior_rna):
                raise ValueError("Prior exposure")
            for index, key in [(owners, r.key), (groups, r.family)]:
                if index.setdefault(key, r.test) != r.test:
                    raise ValueError("Overlap across projects")
        used.update(
            pd.read_csv(
                path.parent / "lincs/signatures.csv", keep_default_na=False
            ).sig_id
        )
        scans = pd.read_csv(path / "signatures.csv", keep_default_na=False)
        joined = scans.merge(t[["key", "test"]], on="key", validate="m:1")
        if len(joined) != len(scans) or set(t.key) != set(
            joined.loc[joined.use.eq("target"), "key"]
        ):
            raise ValueError("Invalid signature joins")
        valid = (
            joined.use.isin(["target", "lower"]) & joined.cell_iname.eq(CELL[s])
        ) | (joined.use.eq("other") & joined.cell_iname.eq(OTHER))
        dose = np.where(
            joined.use.eq("lower"),
            joined.pert_dose.between(1, 1.2),
            joined.pert_dose.eq(10),
        )
        if not (valid & dose & joined.pert_time.eq(24)).all():
            raise ValueError("Assay mismatch")
        for r in joined.itertuples():
            tag = (r.key, r.test)
            if ids.setdefault(r.sig_id, tag) != tag:
                raise ValueError("Overlapping measurements")
        cohorts[s] = joined
    if used.intersection(sid for sid, (_, test) in ids.items() if test):
        raise ValueError("Earlier RNA comparison included reserved data")
    return cohorts


def require_predictions(s, d):
    """Check coverage against the saved rankings in every project before evaluation."""
    path = area(s)
    meta = json.loads((path / "round.json").read_text())
    if meta["source"] != "research/treatment/mechanisms/PROTOCOL.md":
        raise ValueError("Missing protocol")
    picks = json.loads((path / "picks.json").read_text())
    rank = pd.read_csv(place(s) / "ranking.csv", float_precision="round_trip")
    if not rank.key.is_unique or set(rank.key) != set(d.loc[d.test, "key"]):
        raise ValueError("Holdout changed")
    if not set(picks) or set(picks) != set(rank.columns) - {"key", "family", "name"}:
        raise ValueError("Incomplete predictions")
    for name, keys in picks.items():
        top = (
            rank.sort_values([name, "key"], ascending=[False, True])
            .key.head(10)
            .tolist()
        )
        if keys != top:
            raise ValueError("Lists changed")


def partition(held):
    f = partitions()
    if held:
        for s, t in f.items():
            require_predictions(s, t)
    return {
        s: t.loc[t.test.eq(held) & (held | t.use.eq("target"))].copy()
        for s, t in f.items()
    }


def download_rows(held):
    frames = partition(held)
    want = sorted(set().union(*(set(m.sig_id) for m in frames.values())))
    verify(MATRIX)
    lm = catalogue.read("geneinfo_beta.txt")
    names = lm.loc[lm.feature_space.eq("landmark"), "gene_symbol"]
    with h5py.File(MATRIX, "r") as h:
        ids = pd.Index(h["0/META/COL/id"][:].astype(str).ravel())
        genes = pd.Index(h["0/META/ROW/id"][:].astype(str).ravel())
        if not (
            genes.is_unique and ids.is_unique and len(names) == names.nunique() == 978
        ):
            raise ValueError("Ambiguous labels")
        js = genes.get_indexer(names)
        take = ids.get_indexer(want)
        if min(take) < 0 or min(js) < 0:
            raise ValueError("Missing matrix values")
        order = np.argsort(take)
        values = select(h["0/DATA/0/matrix"], take[order])[:, js]
        result = values[np.argsort(order)]
        print(
            "held" if held else "training",
            "unique signature rows",
            len(result),
            flush=True,
        )
    np.savez_compressed(
        response_file(held),
        values=result,
        ids=np.asarray(want),
        genes=names.to_numpy(dtype=str),
    )


def response_file(held):
    return CACHE / ("held.npz" if held else "train.npz")


def norm(x):
    a = np.array(x, dtype=np.float64)
    denom = np.linalg.norm(a, axis=1, keepdims=True)
    return np.divide(a, denom, out=np.zeros_like(a), where=denom != 0)


def standard(x):
    a = np.asarray(x, dtype=np.float64)
    return norm(a - a.mean(axis=1, keepdims=True))


def raw(held):
    d = partition(held)
    want = sorted(set().union(*(set(m.sig_id) for m in d.values())))
    with np.load(response_file(held), allow_pickle=False) as y:
        np.testing.assert_array_equal(want, y["ids"])
        g, x = y["genes"], y["values"]
    if x.shape != (len(want), 978) or len(set(g)) != 978:
        raise ValueError("Invalid landmark matrix")
    return d, pd.DataFrame(x.astype(float), index=want, columns=g)


def average(x, info, keys, use):
    subset = info[info.use.eq(use)]
    if not subset.sig_id.is_unique:
        raise ValueError("Signature double-counting")
    v = x.loc[subset.sig_id].copy()
    failed = ~np.isfinite(v.to_numpy()).all(axis=1)
    v.index = subset.key
    y = v.groupby(level=0).mean().reindex(keys)
    y.loc[y.index.isin(v.index[failed])] = np.nan
    r = standard(y)
    r[(np.linalg.norm(r, axis=1) == 0)] = np.nan
    return r


def score_dir(s, genes, write=False):
    full, _ = model_tables(s)
    measured = full["direct"].reindex(genes)
    shared = measured.notna().to_numpy()
    if (
        shared.sum() != {"copd": 899, "osteo": 975, "alz": 940}[s]
        or measured.dropna().std() <= 0
    ):
        raise ValueError("Different contrast")
    save(
        place(s) / "direction.csv",
        pd.DataFrame({"gene": genes, "direct": measured.to_numpy()}),
        write,
    )
    return measured.to_numpy()


def opposition(y, direction):
    use = np.isfinite(direction)
    r = standard(y[:, use])
    axis = standard(direction[None, use])[0]
    return -(r @ axis)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--held",
        action="store_true",
        help="Read reserved responses after committing all lists",
    )
    download_rows(cli.parse_args().held)
