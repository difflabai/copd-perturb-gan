"""Read only enrolled LINCS profiles. Local raw cache is separate from the report."""

import argparse
import hashlib
import os
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from catalogue import info, paths, read, save

NBYTES = 36084518760
ETAG = "23b8c0e7d2cdafc12c0f76c38904ab9b-4302"
FIELDS = [
    "key",
    "sig_id",
    "pert_id",
    "cell_iname",
    "pert_dose",
    "pert_time",
    "nsample",
    "tas",
    "is_hiq",
    "qc_pass",
    "available",
]


def verify(f):
    assert f.stat().st_size == NBYTES
    tag = hashlib.md5()
    n = 0
    with f.open("rb") as h:
        while buf := h.read(8388608):
            tag.update(hashlib.md5(buf).digest())
            n += 1
    assert tag.hexdigest() + "-" + str(n) == ETAG


def metadata(genes, ids, write):
    r = read("geneinfo_beta.txt")
    lm = r[r.feature_space == "landmark"].gene_symbol
    assert len(lm) == lm.nunique() == 978 and lm.isin(genes).all()
    assert len(genes) == len(set(genes)) == 12327
    assert len(ids) == len(set(ids)) == 718157
    m = info()
    use = m[
        (m.pert_time == 24) & (m.qc_pass == 1) & m.pert_dose.between(0.1, 20)
    ].copy()
    idx = pd.Index(ids)
    use["col"] = idx.get_indexer(use.sig_id)
    combined = []
    for disease, root in paths().items():
        b = pd.read_csv(
            root / "links.csv", keep_default_na=False, dtype={"number": str}
        )
        b = b[b.qc > 0].drop_duplicates("key").copy()
        b["pert_id"] = b.pert_ids.str.split("|", regex=False)
        table = use.merge(
            b[["key", "pert_id"]].explode("pert_id"), on="pert_id", validate="m:1"
        )
        table["available"] = table.col >= 0
        table = table.sort_values(["key", "sig_id"]).reset_index(drop=True)
        assert table.sig_id.is_unique
        save(root / "signatures.csv", table[FIELDS], write)
        known = table[table.available]
        combined.extend(known.col.tolist())
        print(
            disease,
            "mapped",
            len(known),
            "absent",
            len(table) - len(known),
            "parents",
            known.key.nunique(),
            flush=True,
        )
    return np.isin(genes, lm), np.unique(combined)


def select(matrix, idx):
    """One read per aligned HDF5 row block. Never expand the whole matrix in RAM."""
    assert np.array_equal(np.unique(idx), idx) and idx[0] >= 0 and idx[-1] < len(matrix)
    y = np.empty((len(idx), matrix.shape[1]), np.float32)
    size = matrix.chunks[0] if matrix.chunks else 1024
    for block in np.unique(idx // size):
        i = block * size
        j = min(i + size, len(matrix))
        lo, hi = np.searchsorted(idx, [i, j])
        y[lo:hi] = matrix[i:j][idx[lo:hi] - i]
    return y


def run(write, cache_only=False):
    folder = Path(os.environ["LINCS"])
    target = folder / "enrolled.npz"
    if cache_only:
        with np.load(target) as p:
            lm, rows = metadata(p["genes"], p["all_ids"], write)
            np.testing.assert_array_equal(rows, p["rows"])
            np.testing.assert_array_equal(lm, p["landmarks"])
        return
    f = folder / "cp_coeff_mat.gctx"
    verify(f)
    with h5py.File(f, "r") as h:
        ids = h["0/META/COL/id"][:].astype(str).ravel()
        genes = h["0/META/ROW/id"][:].astype(str).ravel()
        lm, rows = metadata(genes, ids, write)
        matrix = h["0/DATA/0/matrix"]
        assert matrix.shape == (len(ids), len(genes))
        x = select(matrix, rows)
    print(
        "rows",
        len(x),
        "nonfinite",
        np.sum(~np.isfinite(x).all(1)),
        "zeros",
        np.sum(np.linalg.norm(x[:, lm], axis=1) == 0),
        flush=True,
    )
    np.savez(target, all_ids=ids, genes=genes, landmarks=lm, rows=rows, values=x)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--cache-only", action="store_true")
    a = p.parse_args()
    run(a.write, a.cache_only)
