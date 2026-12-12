"""Describe held A549 RNA hits using distinct human changes, with no reranking."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cessation import paired
from smoke_inputs import HERE, directions, load_data, save, training_smoke


def cosine(compounds, v):
    if not v.index.is_unique or not compounds.columns.is_unique:
        raise ValueError("Repeated symbols")
    genes = v.index.intersection(compounds.columns)
    if len(genes) < 2:
        raise ValueError("No gene intersection")
    x = compounds[genes].to_numpy(float, copy=True)
    y = v.loc[genes].to_numpy(float, copy=True)
    x -= x.mean(axis=1, keepdims=True)
    y -= y.mean()
    s = np.linalg.norm(x, axis=1) * np.linalg.norm(y)
    return np.divide(x @ y, s, out=np.full(len(x), np.nan), where=s > 1e-12), len(genes)


def human(data):
    d = load_data(data)
    n, x = d["nasal"]
    quit_change = paired(n, x, "average").mean(axis=0)
    c, s = d["copd"]
    smoke = training_smoke(s, c)
    axes = {"align_quitting": quit_change, "oppose_smoking": -smoke}
    for k, key in [(1, "current"), (0, "former")]:
        subset = s[c.current.eq(k)]
        case = c.loc[subset.index, "copd"].eq(1)
        axes["oppose_copd_" + key] = subset.loc[~case].mean() - subset.loc[case].mean()
    return axes


def remove_component(a, b):
    if not a.index.equals(b.index) or not a.index.is_unique:
        raise ValueError("Different gene sets")
    a = a - a.mean()
    b = b - b.mean()
    if np.linalg.norm(b) < 1e-12:
        raise ValueError("Degenerate control")
    r = a - b * ((a @ b) / (b @ b))
    np.testing.assert_allclose(r @ b, 0, atol=1e-10)
    return r


def compute(hits, x, axes):
    full, land = directions()
    if not x.index.equals(hits.index) or not hits.index.is_unique:
        raise ValueError("Hit order mismatch")
    score, ng = cosine(x, -full.direct.reindex(land))
    np.testing.assert_allclose(score, hits.target, atol=1e-11, rtol=1e-11)
    if ng != 899:
        raise ValueError("Panel changed")
    r = hits[["name", "target", "lower_outcome", "check_first"]].copy()
    smoke = axes["oppose_smoking"]
    shared = land.intersection(smoke.index)
    v = remove_component(full.direct.loc[shared], -smoke.loc[shared])
    for key, ref in {**axes, "oppose_residual_basal": -v}.items():
        r[key], r[key + "_n"] = cosine(x, ref.loc[ref.index.intersection(land)])
    return r.reset_index()


def run(data, write):
    # Only read held responses once the existing trial's adjudicated outputs exist.
    here = HERE.parent / "mechanisms"
    sys.path.insert(0, str(here))
    from responses import PROJECTS, area, average, raw

    if not all((area(d) / "outcomes.csv").exists() for d in PROJECTS):
        raise ValueError("Await all drug comparisons")
    hits = pd.read_csv(
        here / "hits.csv", keep_default_na=False, float_precision="round_trip"
    ).set_index("key", verify_integrity=True)
    t = pd.read_csv(here / "observed.csv", keep_default_na=False)
    if not hits.target_outcome.eq("pass").all() or set(hits.index) != set(
        t.key[t.target_outcome.eq("pass")]
    ):
        raise ValueError("Incomplete hits")
    info, assay = raw(True)
    y = average(assay, info["copd"], hits.index, "target")
    x = pd.DataFrame(y, index=hits.index, columns=assay.columns)
    r = compute(hits, x, human(data))
    save("contexts.csv", r, write)
    print(r.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.data, a.write)
