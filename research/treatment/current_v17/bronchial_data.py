"""Freeze which cross-cell comparisons exist, retaining the exact plate and level."""

import h5py
import numpy as np
import pandas as pd

import airway_direction as d
from airway_direction import MAP, PG, RAW, a, unit

HERE = a.HERE
ROOT = a.ROOT
OUT = HERE / "bronchial"
ROUND = ROOT.parent / "rounds/2026-12-20-bronchial"
PIN = "ca113616caae7619c12b9acb0ed47c8abcd0867c3932f02b6316a83db32d2644"
TARGET = "HBEC"
SINGLE = "A549"
ALL = "Panel"
REST = "Other"
SOURCES = (ALL, SINGLE, REST)
CORE = (PG, RAW, MAP)
SEEDS = tuple(f"seed_{s}" for s in a.SEEDS)
QUANTITY = "Low counts"
MAIN = "log_library"
ALTS = (MAIN, "archive_library", "log_plate", "archive_plate")
KEY = ["series", "name", "dose_uM"]
REPS = [1, 2]
LABELS = KEY + ["id"]


def publish(f, x, check):
    a.cd.publish(OUT / f, x, check)


def field(v):
    if isinstance(v, h5py.Group):
        return np.asarray(
            pd.Categorical.from_codes(
                v["codes"][:], categories=v["categories"].asstr()[:]
            )
        )
    return v.asstr()[:] if v.dtype.kind == "O" else v[:]


def identify(x):
    q = x.copy()
    q["name"] = q.compound_name.str.lower()
    q["vehicle"] = q.name.eq("dmso")
    q["series"] = q.plate.str[:4]
    q["replicate"] = q.replicate.astype(int)
    q["archive_row"] = np.arange(len(q))
    lib = q.groupby("library_id")
    if (
        q.duplicated(["plate", "well"]).any()
        or not lib.vehicle.sum().eq(1).all()
        or not lib[["plate", "replicate", "cell_id"]].nunique().eq(1).all().all()
        or not q.groupby("plate").cell_id.nunique().eq(1).all()
        or set(q.replicate) != set(REPS)
        or q.loc[~q.vehicle, KEY].isna().any().any()
        or not q.timepoint_hr.eq(24).all()
    ):
        raise ValueError("Plate layout or vehicle mismatch")
    q["control"] = q.library_id.map(q[q.vehicle].set_index("library_id").archive_row)
    t = q[~q.vehicle]
    if not t.dose_uM.gt(0).all():
        raise ValueError("Unknown amount")
    ids = (
        t.groupby(KEY + ["cell_id"]).replicate.nunique().eq(2).unstack(fill_value=False)
    )
    ids = ids.loc[ids[TARGET]].reset_index()
    ids.insert(
        3,
        "id",
        [
            f"{series} {name} ({dose:g} uM)"
            for series, name, dose in ids[KEY].itertuples(index=False, name=None)
        ],
    )
    if not ids.id.is_unique:
        raise ValueError("Ambiguous amount")
    eligible = ids.melt(id_vars=LABELS, var_name="cell_id", value_name="eligible")
    q = q.merge(eligible, on=KEY + ["cell_id"], how="left", validate="many_to_one")
    if not np.array_equal(q.archive_row, np.arange(len(q))):
        raise ValueError("Order changed")
    q["eligible"] = q.eligible.eq(True)
    q["id"] = q.id.fillna("")
    return ids, q


def archive(path):
    if a.cd.stamp(path) != PIN:
        raise ValueError("Check GSE306429_combined_pseudobulk.h5ad")
    with h5py.File(path, "r") as f:
        obs = pd.DataFrame({k: field(v) for k, v in f["obs"].items()})
        genes = f["var/_index"].asstr()[:]
    ids, x = identify(obs)
    if (
        len(x) != 1737
        or len(genes) != 13290
        or not pd.Index(genes).is_unique
        or len(ids) != 81
        or ids.name.nunique() != 76
        or ids[SINGLE].sum() != 80
        or x.vehicle.sum() != 174
        or x.eligible[x.cell_id.eq(TARGET)].sum() != 164
    ):
        raise ValueError("Archive coverage changed")
    return ids, x, genes


def matrix(path, x, target=False):
    # During selection HDF5 reads only the non-bronchial subset.
    rows = np.flatnonzero(x.cell_id.eq(TARGET).to_numpy() == target)
    with h5py.File(path, "r") as f:
        raw = f["layers/counts"][rows, :].astype(float)
        norm = f["X"][rows, :].astype(float)
    t = x.iloc[rows].reset_index(drop=True)
    t["total"] = raw.sum(1)
    if (
        not np.isfinite(norm).all()
        or not np.all(raw >= 0)
        or not np.equal(raw, np.floor(raw)).all()
        or not t.total.gt(0).all()
    ):
        raise ValueError("Invalid counts")
    log = np.log2(1 + 1e6 * raw / t.total.to_numpy()[:, None])
    return t, {"log": log, "archive": norm}


def average_layout(t, ids, source):
    # Row ordering is condition, replicate, then source type. Multiple wells share one vote.
    k = ids if source != SINGLE else ids[ids[SINGLE]]
    q = t[t.eligible]
    if source == SINGLE:
        q = q[q.cell_id.eq(SINGLE)]
    elif source == REST:
        q = q[~q.cell_id.isin([TARGET, SINGLE])]
    elif source == TARGET:
        q = q[q.cell_id.eq(TARGET)]
    elif source == ALL:
        q = q[~q.cell_id.eq(TARGET)]
    else:
        raise ValueError(source)
    if not q.groupby(["id", "cell_id"]).replicate.nunique().eq(2).all():
        raise ValueError("Type missing on a repeat")
    group = q.groupby(["id", "replicate"])
    sizes = group.cell_id.transform("nunique") * q.groupby(
        ["id", "replicate", "cell_id"]
    ).cell_id.transform("size")
    j = pd.MultiIndex.from_product([k.id, REPS], names=["id", "replicate"])
    ix = j.get_indexer(pd.MultiIndex.from_frame(q[["id", "replicate"]]))
    weights = np.zeros((len(j), len(t)))
    weights[ix, q.index] = 1 / sizes
    if (ix < 0).any() or not np.allclose(weights.sum(1), 1):
        raise ValueError("Missing source")
    info = j.to_frame(index=False)
    info["types"] = group.cell_id.nunique().reindex(j).to_numpy()
    info["wells"] = group.size().reindex(j).to_numpy()
    return info, weights


def subtract(t, y, control):
    if control not in ["library", "plate"]:
        raise ValueError(control)
    col = "library_id" if control == "library" else "plate"
    k, labels = pd.factorize(t[col])
    idx = np.flatnonzero(t.vehicle)
    result = np.zeros((len(labels), y.shape[1]))
    np.add.at(result, k[idx], y[idx])
    result /= np.bincount(k[idx], minlength=len(labels))[:, None]
    if not np.isfinite(result).all():
        raise ValueError("No matched control")
    return y - result[k]


def axes(bank, genes):
    full = pd.Index(bank[0])
    common = full.intersection(genes, sort=False)
    refs = {m: d.decode(bank, m, "all", common) for m in d.METHODS}
    refs.update({f"{m}_half": d.decode(bank, m, "half", common) for m in CORE})
    refs.update(
        {
            f"{m}_{smoke}": d.decode(bank, m, "all", common, smoke)
            for smoke in d.SETS[1:]
            for m in CORE
        }
    )
    spaces = {}
    for m in CORE:
        groups = unit(bank[1][m, "all"][:, full.get_indexer(common)])
        _, s, vt = np.linalg.svd(groups, full_matrices=False)
        if len(s) != 6 or min(s) < 1e-8:
            raise ValueError("Check group rank")
        spaces[m + " span"] = vt.T
    return pd.DataFrame(refs, index=common), spaces


def detect(t, y, genes, ref):
    j = pd.Index(genes).get_indexer(ref.index)
    if (j < 0).any() or ref.index.has_duplicates:
        raise ValueError("Gene labels")
    v = np.zeros((len(t), len(j)))
    v[t.eligible] = unit(y[t.eligible][:, j])
    return v


def scores(info, weights, v, ref, counts):
    z = weights @ v
    frame = info.copy()
    frame[ref.columns] = z @ ref.to_numpy()
    frame[QUANTITY] = weights @ counts
    return frame, z


def depth(t):
    return -subtract(t, np.log2(t.total.to_numpy())[:, None], "library").ravel()


def profile(mats, t, mode):
    key, control = mode.split("_")
    return subtract(t, mats[key], control)
