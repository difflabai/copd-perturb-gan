"""Read the declared 24 h curves and nominal-dose sensitivity, SHA-checked."""

import argparse
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

# isort: off
from evaluate import d
from airway_input import HERE, CORE, save
from enrol import CACHE, MATRIX, loaded, catalogue
from responses import select, verify, average, opposition
from forecast import tensor_digest
import dose
# isort: on

ALVE = "CHEMBL3617964"
SERIES = d.TARGETS | {ALVE}
CACHE_FILE = CACHE / "airway_curve.npz"
# Also collect nominal 1 µM rows that fell just below numeric 1.
START = 0.99


def panel():
    q = loaded("copd")
    q = q[q.test | q.key.isin(SERIES)].copy()
    if (
        len(q) != 260
        or q.test.sum() != 256
        or not SERIES <= set(q.key)
        or not q.inchikey.is_unique
    ):
        raise ValueError("Panel")
    return q


def selected(q, extra=False):
    lib = catalogue.library().rename(columns={"key": "inchikey"})
    ids = q[["key", "name", "inchikey"]].merge(lib, on="inchikey", validate="1:m")
    a = catalogue.info()
    a = a[
        (a.qc_pass == 1)
        & (a.pert_time == 24)
        & a.cell_iname.eq("A549")
        & a.pert_dose.gt(0)
        & a.pert_dose.le(3.36 if extra else 1.2)
    ]
    b = a.merge(ids, on="pert_id", validate="m:1")
    if extra == "windows":
        part = b[b.pert_dose.between(0.040, 0.042) | b.pert_dose.between(0.120, 0.125)]
    elif extra:
        part = b[b.pert_dose.between(0.36, 0.38) | b.pert_dose.between(3.30, 3.36)]
    else:
        part = b[b.key.isin(SERIES) | b.pert_dose.ge(START)]
    return (
        part[
            [
                "key",
                "name",
                "pert_id",
                "sig_id",
                "pert_dose",
                "nsample",
                "is_hiq",
                "tas",
            ]
        ]
        .sort_values("sig_id")
        .reset_index(drop=True)
    )


def raw_curve(q, rebuild, write, extra=False):
    tag, cached = {
        False: ("curve", CACHE_FILE),
        True: ("additional", CACHE / "harmine_extra.npz"),
        "windows": ("windows", CACHE / "airway_windows.npz"),
    }[extra]
    genes = pd.read_csv(CORE / "direction.csv", keep_default_na=False).gene
    if rebuild:
        frame = selected(q, extra)
        verify(MATRIX)
        with h5py.File(MATRIX, "r") as h:
            ids = pd.Index(h["0/META/COL/id"][:].astype(str).ravel())
            cols = pd.Index(h["0/META/ROW/id"][:].astype(str).ravel())
            if not ids.is_unique or not cols.is_unique:
                raise ValueError("Matrix index")
            pos = ids.get_indexer(frame.sig_id)
            j = cols.get_indexer(genes)
            print(
                "Signatures",
                len(pos),
                "absent from matrix",
                int((pos < 0).sum()),
                flush=True,
            )
            frame["in_matrix"] = pos >= 0
            take = pos[pos >= 0]
            order = np.argsort(take)
            if min(j) < 0 or len(take) < (2 if extra else 150):
                raise ValueError("Matrix coverage")
            arr = select(h["0/DATA/0/matrix"], take[order])[:, j][np.argsort(order)]
        save(HERE / (tag + "_source.csv"), frame, write)
        np.savez_compressed(
            cached,
            ids=np.asarray(frame.sig_id[frame.in_matrix], dtype=str),
            genes=np.asarray(genes, dtype=str),
            values=arr,
        )
    frame = pd.read_csv(HERE / (tag + "_source.csv"), float_precision="round_trip")
    f = frame[frame.in_matrix].copy()
    with np.load(cached, allow_pickle=False) as a:
        np.testing.assert_array_equal(f.sig_id, a["ids"])
        np.testing.assert_array_equal(genes, a["genes"])
        x = pd.DataFrame(a["values"].astype(float), index=f.sig_id, columns=genes)
    if not f.sig_id.is_unique or len(genes) != 978 or not np.isfinite(x).all().all():
        raise ValueError("Bad profiles")
    save(
        HERE / (tag + "_hash.json"),
        {"signatures": len(x), "sha256": tensor_digest(x.values)},
        write,
    )
    return f, x


def rounded(f, x, q, write):
    prior = pd.read_csv(CORE / "observed.csv", float_precision="round_trip").set_index(
        "key"
    )
    want = prior.index
    y = pd.read_csv(
        CORE / "direction.csv", float_precision="round_trip"
    ).direct.to_numpy()
    (cut,) = (
        pd.read_csv(CORE / "forecast.csv", float_precision="round_trip")
        .query("fraction==1")
        .threshold.unique()
    )
    t = prior[["name", "target", "lower", "supported"]].copy()
    for a, name in [(1, "unchanged"), (START, "rounded")]:
        use = f[f.key.isin(want) & f.pert_dose.ge(a)].copy()
        use["use"] = "adjusted"
        t[name + "_n"] = use.groupby("key").size().reindex(want, fill_value=0)
        t[name] = opposition(average(x, use, want, "adjusted"), y)
    np.testing.assert_allclose(t.lower, t.unchanged, atol=1e-12, equal_nan=True)
    t["support_rounded"] = t.target.gt(cut) & t["rounded"].gt(cut)
    t["changed"] = t.unchanged_n.ne(t.rounded_n)
    print(
        "original vs rounded",
        t.lower.count(),
        t["rounded"].count(),
        t.supported.sum(),
        t.support_rounded.sum(),
        "changed",
        t.changed.sum(),
        flush=True,
    )
    save(HERE / "rounded.csv", t.reset_index(), write)


def growth(root, q, write):
    dose.verify(root, False)
    parents = q.loc[q.key.isin(SERIES), ["key", "inchikey"]]
    # Different plates reach different minima. The repeat grid is offset.
    meta = pd.read_csv(root / "20237763", keep_default_na=False)
    exact = dose.attach(dose.structures(meta, "smiles"), parents).query(
        "identity == 'full'"
    )
    old = dose.PRISM
    dose.PRISM = (0.0000381, 0.000153) + tuple(
        10.0 / (4**i) for i in reversed(range(8))
    )
    try:
        links, rows = dose.prism(root, parents)
    finally:
        dose.PRISM = old
    v = pd.DataFrame(rows)
    if (
        not v.identity.eq("full").all()
        or links.column_name.duplicated().any()
        or set(links.column_name) != set(exact.column_name)
        or v.duplicated(["key", "screen", "anchor"]).any()
    ):
        raise ValueError("Check concentration grids")
    prev = pd.read_csv(CORE / "dose/measured.csv", float_precision="round_trip")
    known = prev[
        prev.key.isin(SERIES)
        & prev.screen.str.startswith("PRISM ")
        & prev.screen.ne("PRISM primary")
    ]
    other = known.merge(v, on=["key", "screen", "anchor"], validate="1:1")
    if len(other) != len(known) or len(other) < 8:
        raise ValueError("Missing points")
    for col in ["panel", "A549"]:
        np.testing.assert_allclose(
            other[col + "_x"], other[col + "_y"], atol=1e-12, equal_nan=True
        )
    save(HERE / "curve_links.csv", links, write)
    save(HERE / "curve_growth.csv", v, write)
    return v


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--source", action="store_true")
    p.add_argument("--write", action="store_true")
    subset = p.add_mutually_exclusive_group()
    subset.add_argument("--additional", action="store_true")
    subset.add_argument("--windows", action="store_true")
    args = p.parse_args()
    main = panel()
    if args.additional or args.windows:
        raw_curve(main, args.source, args.write, "windows" if args.windows else True)
        raise SystemExit(0)
    growth(args.root / "independent", main, args.write)
    info, values = raw_curve(main, args.source, args.write)
    rounded(info, values, main, args.write)
