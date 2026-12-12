"""Replay the independent v17 implementation for matched state differences and seed diagnostics."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch

import paired_model as m
import validate as v

# paired_model resolves the original local v17 modules.
from independent import retrieve

HERE = m.HERE


def mean_shift(support):
    assert support.shape == (2, 64, 8) and np.isfinite(support).all()
    return (support[1].astype(float) - support[0].astype(float)).mean(0)


def contrasts(model, seed, train):
    space = model.space
    arms = retrieve(HERE, space, seed, train)
    with np.load(m.state_path(space, seed)) as stored:
        assert stored["training_sha256"].item() == space.signature()
        m.v17.replay(stored)
        joint = {s: stored[f"support_{s}"] for s in m.v17.STEPS}
    return {
        f"{name}{s}": mean_shift(saved[s]) @ model.loadings
        for name, saved in (("separate", arms), ("conditional64", joint))
        for s in m.v17.STEPS
    }


def row(name, f, size, seed, model, vector, measurements):
    gap = measurements[len(m.SUBJECTS) :] - measurements[: len(m.SUBJECTS)]
    train = gap[model.train].mean(0)
    np.testing.assert_allclose(train, model.direct, atol=1e-10)
    test = gap[model.hold].mean(0)
    return {
        "model": name,
        "fold": f,
        "limit": size,
        "train_n": len(model.train),
        "seed": seed,
        "norm": v.norm(vector),
        "direct_norm": v.norm(train),
        "ratio": v.norm(vector) / v.norm(train),
        "cos_train": v.unit(train) @ v.unit(vector),
        "cos_test": v.unit(test) @ v.unit(vector),
        "mse_test": np.mean(np.square(gap[model.hold] - vector)),
    }


def run(folder, folds, train, write):
    torch.set_num_threads(1)
    m.v17.configuration()
    x = m.paired(folder)
    old = pd.read_csv(HERE / "axes.csv.gz", index_col="gene")
    assert old.index.equals(x.columns)
    output = {}
    rows = []
    for f in folds:
        for size in m.SIZES:
            model = m.build(x, f, size)
            prefix = f"pair{f}_size{size}_"
            runs = {s: contrasts(model, s, train) for s in m.v17.SEEDS}
            for name in runs[m.v17.SEEDS[0]]:
                a, b = [r[name] for r in runs.values()]
                mean = (a + b) * 0.5
                output[prefix + name] = mean
                if name.startswith("conditional"):
                    saved = old[
                        prefix + "pg" + name.removeprefix("conditional64")
                    ].to_numpy()
                    sensitivity = v.norm(mean - saved) / v.norm(mean)
                else:
                    sensitivity = np.nan
                r = row(name, f, size, "mean", model, mean, x.to_numpy())
                r["cos_between_seeds"] = v.unit(a) @ v.unit(b)
                r["float_discrepancy"] = sensitivity
                rows.append(r)
                for s, run in runs.items():
                    rows.append(row(name, f, size, s, model, run[name], x.to_numpy()))
    if list(folds) != list(range(4)):
        return
    added = pd.DataFrame(output, index=old.index)
    m.save("separate_axes.csv.gz", added.reset_index(), write)
    stats = pd.DataFrame(rows)
    m.save("seed_diagnostics.csv", stats, write)
    a = old.join(added)
    series = folder / "cilia"
    time, _ = v.trajectories(v.course(series), a)
    tests = pd.DataFrame(
        [*v.held(x, a), *time, *v.atlas(series, a), *v.atlas(series, a, "rustam")]
    )
    result = pd.DataFrame(v.summarize(tests))
    for filename, t in [
        ("separate_donors.csv", tests),
        ("separate_metrics.csv", result),
    ]:
        m.save(
            filename, t[t.method.str.startswith(("separate", "conditional64"))], write
        )
    z = result[
        (result["limit"] == 12)
        & (result.subset == "all")
        & (result.method == "separate3000")
    ]
    print(
        z[
            [
                "study",
                "n",
                "positive",
                "mse",
                "cosine",
                "delta_cos",
                "cos_low",
                "cos_high",
                "ordered",
            ]
        ]
        .round(5)
        .to_string(index=False)
    )
    s = stats[
        (stats["limit"] == 12)
        & (stats.seed == "mean")
        & stats.model.str.endswith("3000")
    ]
    print(
        s[
            [
                "model",
                "fold",
                "ratio",
                "cos_train",
                "cos_between_seeds",
                "float_discrepancy",
            ]
        ]
        .round(7)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument(
        "--folds", nargs="+", choices=range(4), type=int, default=list(range(4))
    )
    p.add_argument("--train", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.folds, a.train, a.write)
