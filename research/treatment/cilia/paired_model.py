"""Learn basal vs differentiated cell identity on paired training donors only."""

import argparse
import gzip
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "basal"))
import cohort
import v17

HOLD = (
    ("N4", "C6", "C10"),
    ("N19",),
    ("N20", "N22", "C14", "C15"),
    ("N24", "N27", "C18", "C19"),
)
SUBJECTS = (
    "N4",
    "N19",
    "N20",
    "N22",
    "N24",
    "N27",
    "C6",
    "C10",
    "C14",
    "C15",
    "C18",
    "C19",
)
SIZES = (6, 8, 12)


def paired(folder):
    accessions, genes, _ = cohort.matrix(folder, cohort.BASAL, cohort.BASAL_HASH)
    columns = []
    for stage in ["Basal", "Differentiated"]:
        for donor in SUBJECTS:
            diagnosis = "Normal" if donor[0] == "N" else "COPD"
            subject = donor if stage == "Basal" else donor + "_D"
            columns.append(f"{stage} cells - {diagnosis} [{subject}]")
    ids = accessions.loc[columns]
    assert (
        len(ids) == ids.nunique() == 24
        and len(genes.columns) == 28
        and set(sum(HOLD, ())) == set(SUBJECTS)
    )
    data = genes[columns].T
    data.index = pd.Index(ids.to_numpy(), name="array")
    return data


def split(fold, size):
    test = np.flatnonzero(np.isin(SUBJECTS, HOLD[fold]))
    possible = np.setdiff1d(np.arange(len(SUBJECTS)), test)
    normal = possible[possible < 6]
    disease = possible[possible >= 6]
    if size == 12:
        return possible, test
    # Nested subsets in numeric subject order within each diagnosis.
    assert size in (6, 8) and min(len(normal), len(disease)) >= size // 2
    return np.r_[normal[: size // 2], disease[: size // 2]], test


@dataclass
class Fitted:
    train: np.ndarray
    hold: np.ndarray
    space: v17.Space
    features: np.ndarray
    loadings: np.ndarray
    direct: np.ndarray
    mean: np.ndarray
    ridge: np.ndarray
    marker: np.ndarray


def build(x, fold, size):
    """Unused donors stay outside the fit, including the additional learning-curve omissions."""
    n = len(SUBJECTS)
    train, hold = split(fold, size)
    fit_idx = np.r_[train, n + train]
    features = (
        x.iloc[fit_idx]
        .var(axis=0)
        .sort_values(ascending=False, kind="stable")
        .index[:256]
    )
    xx = x.loc[:, features].to_numpy()
    center = xx[fit_idx].mean(0)
    _, s, vt = np.linalg.svd(xx[fit_idx] - center, full_matrices=False)
    scale = s[: v17.DIM] / np.sqrt(len(fit_idx) - 1)
    assert np.all(scale > 1e-9)
    dual = vt[: v17.DIM].T / scale
    coord = (xx - center) @ dual
    u = coord[fit_idx]
    np.testing.assert_allclose(np.cov(u.T), np.eye(v17.DIM), atol=1e-7)
    name = f"pair{fold}-n{len(train)}"
    space = v17.Space(
        name,
        coord.astype(np.float32),
        np.repeat([0, 1], n),
        np.tile(np.arange(n), 2),
        train,
        np.setdiff1d(np.arange(n), train),
        np.asarray(features, dtype=str),
        dual,
    )
    space.validate()
    arr = x.to_numpy()
    maps = np.linalg.lstsq(u, arr[fit_idx] - arr[fit_idx].mean(0), rcond=None)[0]
    direct = (arr[n + train] - arr[train]).mean(0)
    mean = (coord[n + train] - coord[train]).mean(0) @ maps
    # Use all genes with a training intercept for the ridge direction.
    center_x = arr[fit_idx] - arr[fit_idx].mean(0)
    labels = space.labels[fit_idx] - 0.5
    ridge = center_x.T @ np.linalg.solve(
        center_x @ center_x.T + np.eye(len(center_x)), labels
    )
    marker = (x.columns == "FOXJ1").astype(float)
    assert marker.sum() == 1
    return Fitted(
        train, hold, space, np.asarray(features), maps, direct, mean, ridge, marker
    )


def state_path(space, seed):
    return HERE / "fit" / f"{space.name}-{seed}.npz"


def fit_one(space, seed, train):
    path = state_path(space, seed)
    if train and not path.exists():
        a = v17.fit(space, seed)
        v17.replay(a)
        path.parent.mkdir(exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f, **a)
        tmp.replace(path)
    with np.load(path) as saved:
        assert saved["training_sha256"].item() == space.signature()
        assert int(saved["seed"]) == seed
        v17.replay(saved)
        return {
            step: saved[f"support_{step}"].mean(1).astype(float) for step in v17.STEPS
        }


def estimates(fitted, train):
    runs = [fit_one(fitted.space, s, train) for s in v17.SEEDS]
    methods = {
        "zero": np.zeros_like(fitted.direct),
        "direct": fitted.direct,
        "projected": fitted.mean,
        "ridge": fitted.ridge,
        "foxj1": fitted.marker,
    }
    for step in v17.STEPS:
        diff = np.mean([v[step][1] - v[step][0] for v in runs], axis=0)
        methods[f"pg{step}"] = diff @ fitted.loadings
    return methods


def save(name, df, write):
    path = HERE / name
    data = df.to_csv(index=False, float_format="%.12g").encode()
    if write:
        path.write_bytes(gzip.compress(data, mtime=0) if name.endswith(".gz") else data)
    elif name.endswith(".gz"):
        assert gzip.decompress(path.read_bytes()) == data, path
    else:
        assert path.read_bytes() == data, path


def run(folder, folds, train, write):
    v17.configuration()
    x = paired(folder)
    result, splits = {}, []
    n = len(SUBJECTS)
    for f in folds:
        for size in SIZES:
            fitted = build(x, f, size)
            methods = estimates(fitted, train)
            for method, v in methods.items():
                result[f"pair{f}_size{size}_{method}"] = v
            for i, d in enumerate(SUBJECTS):
                role = (
                    "train"
                    if i in fitted.train
                    else "test"
                    if i in fitted.hold
                    else "omit"
                )
                splits.append(
                    (
                        f,
                        size,
                        len(fitted.train),
                        d,
                        x.index[i],
                        x.index[i + n],
                        role,
                        fitted.space.signature(),
                    )
                )
    if list(folds) == list(range(4)):
        save(
            "axes.csv.gz",
            pd.DataFrame(result, index=x.columns).rename_axis("gene").reset_index(),
            write,
        )
        save(
            "folds.csv",
            pd.DataFrame(
                splits,
                columns=[
                    "fold",
                    "limit",
                    "n",
                    "donor",
                    "basal",
                    "diff",
                    "role",
                    "training_hash",
                ],
            ),
            write,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument(
        "--folds", nargs="+", type=int, choices=range(4), default=list(range(4))
    )
    p.add_argument("--train", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.folds, a.train, a.write)
