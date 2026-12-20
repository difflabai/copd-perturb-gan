"""Lock group-level airway directions before joining any treatment or follow-up."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import airway_data as a
import airway_fit as af
from reconstruct import coefficient

PG = "ParticleGAN"
RAW = "direct"
MAP = "compressed"
EVERYONE = "complete"
METHODS = (
    RAW,
    MAP,
    PG,
    *(f"step_{k}" for k in a.STEPS[:-1]),
    *(f"seed_{s}" for s in a.SEEDS),
)
SETS = ("both", "former", "current")
LOCK = "directions.json"
ITEMS = [
    "fold_auc.csv",
    "transfer_auc.csv",
    *(f"direction{g}.npz" for g in range(len(a.GROUPS))),
]
PREDICTORS = [(EVERYONE, "all"), *((m, size) for size in a.SIZES for m in METHODS)]


def unit(x):
    v = np.asarray(x, dtype=float)
    v = v - v.mean(-1, keepdims=True)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    if not np.isfinite(n).all() or np.any(n < 1.0e-12):
        raise ValueError("Invalid direction")
    return v / n


def contrast(y, x):
    if set(np.unique(y)) != {0, 1}:
        raise ValueError("Both groups required")
    return x[y == 0].mean(0) - x[y == 1].mean(0)


def direction(z, states, beta, raw, y):
    out = {RAW: contrast(y, raw), MAP: contrast(y, np.asarray(z, float)) @ beta}
    for step in a.STEPS:
        preds = []
        for s, state in zip(a.SEEDS, states, strict=True):
            support = state[f"support_{step}"].astype(float)
            if support.shape != (2, 64, 8):
                raise ValueError("Support shape")
            v = (support[0].mean(0) - support[1].mean(0)) @ beta
            if step == a.STEPS[-1]:
                out[f"seed_{s}"] = v
            preds.append(v)
        out[PG if step == a.STEPS[-1] else f"step_{step}"] = np.mean(preds, axis=0)
    if set(out) != set(METHODS):
        raise ValueError("Wrong methods")
    return out


def combine(groups, mask=None):
    q = np.asarray(groups, dtype=float)
    if mask is not None:
        q = q[:, mask]
    if q.ndim != 2 or not q.shape[0]:
        raise ValueError("Need group directions")
    return unit(unit(q).mean(0))


def sources(exclude=None, smoke="both"):
    if smoke not in SETS:
        raise ValueError(smoke)
    return [
        i
        for i, (name, site) in enumerate(zip(a.GROUPS, a.SITES, strict=True))
        if site != exclude and (smoke == "both" or name.endswith("_" + smoke))
    ]


def decode(direction_bank, method, size, genes, smoke="both", exclude=None):
    common, d = direction_bank
    j = pd.Index(common).get_indexer(genes)
    if min(j) < 0 or not pd.Index(genes).is_unique:
        raise ValueError("Gene mismatch")
    return combine(d[method, size][sources(exclude, smoke)], j)


def metrics(x, y, d):
    # Positive score denotes COPD. The direction used for treatment points away from it.
    z = -x @ unit(d)
    return {
        "n": len(y),
        "cases": int(y.sum()),
        "auc": roc_auc_score(y, z),
        "gap": z[y == 1].mean() - z[y == 0].mean(),
    }


def panels(t):
    return (
        (a.PANEL, np.isin(t["genes"], t["panel"])),
        (a.LARGE, np.ones(len(t["genes"]), bool)),
    )


def folds(folder, g):
    t = a.cache(folder, g)
    gene = t["genes"]
    raw = contrast(t["labels"], t["data"])
    ref = a.cd.read(a.ROOT / "repurpose/contrasts.csv.gz").set_index("gene")
    np.testing.assert_allclose(
        raw[np.isin(gene, t["panel"])],
        -ref.loc[gene[np.isin(gene, t["panel"])], a.GROUPS[g]].astype(float),
        atol=1.0e-10,
        rtol=2.0e-10,
    )
    held = []
    values = {key: [] for key in PREDICTORS}
    values[EVERYONE, "all"].append(raw)
    for n in range(a.FOLD):
        for size in a.SIZES:
            sp, x, _, _ = a.build(t, g, n, size)
            tr = sp.train
            y = sp.labels
            beta = coefficient(sp.coord[tr], x[tr])
            states = [af.model(g, n, size, k)[1] for k in a.SEEDS]
            d = direction(sp.coord[tr], states, beta, x[tr], y[tr])
            for m, v in d.items():
                values[m, size].append(v)
                for part, ix in [("train", tr), ("held", sp.test)]:
                    for panel, k in panels(t):
                        out = metrics(x[ix][:, k], y[ix], v[k])
                        held.append(
                            dict(
                                stratum=a.GROUPS[g],
                                fold=n,
                                size=size,
                                method=m,
                                part=part,
                                panel=panel,
                                **out,
                            )
                        )
    return pd.DataFrame(held), np.stack(
        [np.mean(np.stack(values[key]), axis=0) for key in PREDICTORS]
    )


def transfer(folder, bank):
    rows = []
    for g, stratum in enumerate(a.GROUPS):
        t = a.cache(folder, g)
        if not np.array_equal(bank[0], t["genes"]):
            raise ValueError("Incorrect genes")
        for panel, k in panels(t):
            for m, size in PREDICTORS:
                cols = sources(a.SITES[g])
                u = combine(bank[1][m, size][cols], k)
                out = metrics(t["data"][:, k], t["labels"], u)
                rows.append(
                    dict(
                        stratum=stratum,
                        excluded=a.SITES[g],
                        used=len(cols),
                        method=m,
                        size=size,
                        panel=panel,
                        **out,
                    )
                )
    return pd.DataFrame(rows)


def matrix():
    genes = a.read("symbols.csv").gene.to_numpy(dtype=str)
    dirs = []
    for g in range(len(a.GROUPS)):
        with np.load(a.OUT / f"direction{g}.npz", allow_pickle=False) as h:
            if not np.array_equal(genes, h["genes"]) or not np.array_equal(
                np.asarray(PREDICTORS), h["keys"]
            ):
                raise ValueError("Wrong order")
            v = h["toward_control"]
            if v.shape != (len(PREDICTORS), len(genes)) or not np.isfinite(v).all():
                raise ValueError("Missing values")
            dirs.append(v)
    return genes, dict(zip(PREDICTORS, np.stack(dirs, axis=1), strict=True))


def lock(check=True):
    af.lock()
    a.save(
        LOCK,
        {
            "direction": "without COPD minus COPD",
            "methods": PREDICTORS,
            "models": a.cd.stamp(a.OUT / "models.json"),
            "scripts": {
                f: a.cd.stamp(a.HERE / f)
                for f in ["airway_direction.py", "reconstruct.py"]
            },
            "files": {f: a.cd.stamp(a.OUT / f) for f in ITEMS},
        },
        check,
    )


def read():
    lock()
    return matrix()


def run(folder, check):
    af.lock()
    rows = []
    for g, name in enumerate(a.GROUPS):
        scores, v = folds(folder, g)
        rows.append(scores)
        out = a.OUT / f"direction{g}.npz"
        if check:
            with np.load(out, allow_pickle=False) as h:
                np.testing.assert_array_equal(h["toward_control"], v)
        else:
            np.savez_compressed(
                out,
                genes=a.cache(folder, g)["genes"],
                keys=PREDICTORS,
                toward_control=v,
            )
        print(name, len(scores), v.shape, flush=True)
    a.save("fold_auc.csv", pd.concat(rows, ignore_index=True), check)
    a.save("transfer_auc.csv", transfer(folder, matrix()), check)
    lock(check)
    print("Verified", len(read()[1]), "locked comparisons")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.folder, args.check)
