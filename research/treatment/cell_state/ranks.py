"""Compare estimated and observed changes in what actually enters each prompt."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from states import transfer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate import ranked, snapshot


def scores(profile):
    genes = ranked(profile).split()
    assert profile.index.is_unique and len(genes) == len(set(genes)) == 1000
    out = pd.Series(0.0, index=profile.index)
    out.loc[genes] = np.arange(1000, 0, -1, dtype=float)
    return out


def compare(r0, r1, h0, h1):
    for x in (r1, h0, h1):
        assert x.index.equals(r0.index)
    pred = (r1 - r0).to_numpy()
    observed = (h1 - h0).to_numpy()
    size = np.linalg.norm(observed)
    magnitude = np.linalg.norm(pred)
    assert size > 0
    a = (r0 == 0) & (r1 > 0)
    b = (h0 == 0) & (h1 > 0)
    return {
        "predicted": int(a.sum()),
        "observed": int(b.sum()),
        "shared": int((a & b).sum()),
        "relative_norm": magnitude / size,
        "cosine": (observed @ pred) / (magnitude * size) if magnitude else np.nan,
        "relative_mse": np.sum((pred - observed) ** 2) / np.sum(observed**2),
    }


def report(root, folder, write):
    torch.set_num_threads(1)
    area = root.resolve() / "research/treatment"
    sys.path.insert(0, str(area / "current_v17"))
    from reconstruct import (
        STEPS,
        class_means,
        coefficient,
        configuration,
        estimates,
        setups,
    )

    configuration()
    shift = pd.Series(
        json.loads((snapshot() / "decoders/tahoe/mean_delta_global.json").read_text())
    )
    check = set()
    out = []
    for space, x, z, mask, idx in setups(folder):
        space.validate()
        assert not check.intersection(space.test)
        check.update(space.test)
        assert x.columns.is_unique
        np.testing.assert_allclose(z[idx], space.coord, atol=1e-5, rtol=1e-5)
        tr = mask[idx]
        np.testing.assert_array_equal(tr, np.isin(space.donor, space.train))
        xy = x.to_numpy(dtype=float)
        sub = xy[idx]
        train = class_means(sub[tr], space.labels[tr], space.donor[tr])
        held = class_means(sub[~tr], space.labels[~tr], space.donor[~tr])
        ref = train[0].mean().to_numpy()
        beta = coefficient(z[mask], xy[mask])
        means = {
            "base": ref,
            "held_base": held[0].mean().values,
            "held_case": held[1].mean().values,
        }
        methods = []
        for name, step, delta, _ in estimates(space, beta, sub):
            if step in (0, STEPS[-1]):
                assert name not in means
                means[name] = ref + delta
                methods.append(name)
        assert len(methods) == 7
        np.testing.assert_allclose(means["direct"], train[1].mean().values, atol=1e-10)
        states = pd.DataFrame(means, index=x.columns)
        if (area / "basal/cohort.py").exists():
            reference = pd.read_csv(area / "profiles.csv.gz", index_col="gene").mean(
                axis=1
            )
            states = transfer(reference, states)
        states = states.clip(lower=0).sort_index()
        states = states.loc[states.index.intersection(shift.index)]
        assert np.isfinite(states.to_numpy()).all()
        avg = states.add(shift.loc[states.index], axis=0).clip(lower=0)
        for source, values in [("source", states), ("mean", avg)]:
            v = {s: scores(values[s]) for s in values}
            for name in methods:
                out.append(
                    {
                        "fold": space.name,
                        "training": len(space.train),
                        "held": len(space.test),
                        "reference": len(held[0]),
                        "case": len(held[1]),
                        "genes": len(states),
                        "list": source,
                        "method": name,
                        **compare(v["base"], v[name], v["held_base"], v["held_case"]),
                    }
                )
    rows = pd.DataFrame(out)
    assert rows.loc[rows.method.eq("zero"), "relative_mse"].eq(1).all()
    assert not rows.duplicated(["fold", "list", "method"]).any()
    target = area / "cell_state/ranks.csv"
    text = rows.to_csv(index=False, float_format="%.12g")
    if write:
        target.write_text(text)
    else:
        assert target.read_text() == text
    print(area, len(check), "unique held contributors")
    print(
        rows.groupby(["list", "method"])[
            [
                "predicted",
                "observed",
                "shared",
                "relative_norm",
                "cosine",
                "relative_mse",
            ]
        ]
        .mean()
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    report(a.root, a.data, a.write)
