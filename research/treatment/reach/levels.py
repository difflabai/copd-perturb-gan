"""Measure the original RNA directions at each observed dose. No model refit."""

import argparse
import hashlib
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CORE = HERE.parent / "mechanisms"
sys.path.insert(0, str(CORE))
# isort: off
from enrol import CACHE, CELL, MATRIX, catalogue, loaded, place, save
from responses import opposition, standard, select, verify
from forecast import threshold

COUNTS = {"copd": 1310, "osteo": 519, "alz": 462}
CACHED = CACHE / "reach-expression.npz"


def read(p, **kwargs):
    return pd.read_csv(p, float_precision="round_trip", **kwargs)


def registry():
    p = pd.concat(
        [loaded(d).assign(study=d, cell_iname=CELL[d]) for d in COUNTS],
        ignore_index=True,
    )
    if (
        p.groupby("study").size().to_dict() != COUNTS
        or p.duplicated(["study", "key"]).any()
        or p.groupby("key").inchikey.nunique().max() != 1
    ):
        raise ValueError("Changed cohort")
    return p


def records(q):
    library = catalogue.library().rename(columns={"key": "inchikey"})
    drugs = q[["study", "cell_iname", "key", "inchikey"]].merge(
        library, on="inchikey", validate="m:m"
    )
    info = catalogue.info()
    m = info[
        (info.qc_pass == 1)
        & (info.pert_time == 24)
        & info.cell_iname.isin(CELL.values())
        & info.pert_dose.gt(0)
        & info.pert_dose.le(10.0)
    ]
    t = m.merge(drugs, on=["pert_id", "cell_iname"], validate="m:1")
    cols = [
        "study",
        "key",
        "pert_id",
        "sig_id",
        "pert_dose",
        "nsample",
        "is_hiq",
        "tas",
    ]
    out = t[cols].sort_values("sig_id").reset_index(drop=True)
    if not out.sig_id.is_unique or len(out[["study", "key"]].drop_duplicates()) != len(
        q
    ):
        raise ValueError("Missing or double-counted experiment")
    return out


def digest(x):
    return hashlib.sha256(np.ascontiguousarray(x, dtype="<f4").tobytes()).hexdigest()


def extract(q, rebuild, write):
    genes = read(CORE / "direction.csv", keep_default_na=False).gene.to_numpy(dtype=str)
    path = HERE / "signatures.csv.gz"
    if rebuild:
        frame = records(q)
        print("Studies", frame.groupby("study").size().to_dict(), flush=True)
        verify(MATRIX)
        print("Verified source", flush=True)
        with h5py.File(MATRIX, "r") as h:
            labels = pd.Index(h["0/META/COL/id"][:].astype(str).ravel())
            symbols = pd.Index(h["0/META/ROW/id"][:].astype(str).ravel())
            if not labels.is_unique or not symbols.is_unique or len(set(genes)) != 978:
                raise ValueError("Ambiguous labels")
            pos = labels.get_indexer(frame.sig_id)
            j = symbols.get_indexer(genes)
            if (j < 0).any():
                raise ValueError("Missing landmarks")
            frame["in_matrix"] = pos >= 0
            use = pos[pos >= 0]
            order = np.argsort(use)
            x = select(h["0/DATA/0/matrix"], use[order])[:, j][np.argsort(order)]
        ids = frame.sig_id[frame.in_matrix].to_numpy(dtype=str)
        np.savez_compressed(CACHED, ids=ids, genes=genes, values=x)
        save(path, frame, write)
    frame = read(path)
    with np.load(CACHED, allow_pickle=False) as b:
        use = frame[frame.in_matrix]
        np.testing.assert_array_equal(use.sig_id, b["ids"])
        np.testing.assert_array_equal(genes, b["genes"])
        x = b["values"]
        if x.shape != (len(use), 978) or not np.isfinite(x).all():
            raise ValueError("Measurement missing")
        save(
            HERE / "hash.json",
            {
                "rows": len(use),
                "missing": int(sum(~frame.in_matrix)),
                "digest": digest(x),
            },
            write,
        )
        return frame, pd.DataFrame(x.astype(float), index=use.sig_id, columns=genes)


def levels(meta, values, d, q):
    a = meta[meta.study.eq(d)]
    index = ["key", "pert_dose"]
    direction = read(place(d) / "direction.csv").set_index(
        "gene", verify_integrity=True
    )
    np.testing.assert_array_equal(values.columns, direction.index)
    expected = read(place(d) / "signatures.csv")
    registered = set(expected.sig_id[expected.use.eq("target")])
    if registered != set(a.sig_id[a.pert_dose.eq(10)]):
        raise ValueError("Different 10 µM selection")
    all_rows = a.groupby(index).agg(
        records=("sig_id", "size"), observed=("in_matrix", "sum")
    )
    sample = a[a.in_matrix]
    v = values.loc[sample.sig_id].copy()
    v.index = pd.MultiIndex.from_frame(sample[index])
    y = v.groupby(level=[0, 1]).mean()
    axis = direction.direct.to_numpy()
    z = opposition(standard(y), axis)
    all_rows["score"] = pd.Series(z, index=y.index)
    all_rows.loc[all_rows.records.ne(all_rows.observed), "score"] = np.nan
    t = all_rows.reset_index().merge(
        q[q.study.eq(d)][["key", "name", "test", "study"]], on="key", validate="m:1"
    )
    main = t[t.pert_dose.eq(10)]
    cut = threshold(main.score[~main.test].to_numpy())
    prior = read(place(d) / "forecast.csv")
    np.testing.assert_allclose(
        cut, prior.threshold[prior.fraction.eq(1.0)], rtol=0, atol=1e-12
    )
    held = main[main.test].set_index("key", verify_integrity=True)
    reference = read(place(d) / "observed.csv").set_index("key", verify_integrity=True)
    if set(held.index) != set(reference.index):
        raise ValueError("Lost test cases")
    np.testing.assert_allclose(
        held.loc[reference.index, "score"], reference.target, rtol=0, atol=1e-12
    )
    t["threshold"] = cut
    t["pass_rna"] = np.where(
        t.score.isna(), "unknown", np.where(t.score.gt(cut), "pass", "fail")
    )
    print(
        d,
        len(main),
        "at 10",
        len(t),
        "total conditions",
        len(held),
        "matched",
        flush=True,
    )
    return t


def run(args):
    q = registry()
    frame, x = extract(q, args.source, args.write)
    t = pd.concat([levels(frame, x, d, q) for d in COUNTS], ignore_index=True)
    save(HERE / "levels.csv.gz", t, args.write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", action="store_true")
    p.add_argument("--write", action="store_true")
    run(p.parse_args())
