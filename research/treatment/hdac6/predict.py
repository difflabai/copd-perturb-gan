"""Assign HDAC6 retest slots without reading the held-out inhibition results."""

import argparse
import gzip

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem.rdFingerprintGenerator import GetMorganGenerator
from scipy.linalg import solve
from scipy.sparse.csgraph import connected_components
from sklearn.ensemble import ExtraTreesRegressor

from chemistry import HERE, output

SEED = 6122026
METHODS = ("nearest_active", "neighbors", "ridge", "trees")


def margin(pred):
    a, b = np.moveaxis(pred, -1, 0)
    return np.minimum.reduce(
        (np.log10(50) - a, b - np.log10(1500), b - a - np.log10(50))
    )


def success(values):
    # Allow for rounding log nM to ten significant figures in the catalog.
    return margin(values) >= -1e-8


def matrices(df):
    gen = GetMorganGenerator(radius=2, fpSize=2048, includeChirality=True)
    fp = [gen.GetFingerprint(Chem.MolFromSmiles(smi)) for smi in df.smiles]
    return np.asarray(fp, dtype=np.uint8), np.asarray(
        [DataStructs.BulkTanimotoSimilarity(f, fp) for f in fp]
    )


def groups(sim):
    assert np.allclose(sim, sim.T)
    return connected_components(sim >= 0.60, directed=False)[1]


def fit_predict(keys, x, sim, outcomes, train, test):
    tr = train[np.argsort(keys[train])]
    y = outcomes[tr]
    assert np.isfinite(y).all() and np.isnan(outcomes[test]).all()
    current = sim[np.ix_(test, tr)]
    active = success(y)
    win = current[:, active].max(1) if active.any() else np.zeros(len(test))
    closest = np.argsort(-current, axis=1, kind="stable")[:, :3]
    nn = y[closest].mean(1)
    coef = solve(sim[np.ix_(tr, tr)] + np.eye(len(tr)), y - y.mean(0), assume_a="pos")
    ridge = current @ coef + y.mean(0)
    reg = ExtraTreesRegressor(
        n_estimators=300,
        min_samples_leaf=2,
        max_features="sqrt",
        random_state=SEED,
        n_jobs=2,
    )
    trees = reg.fit(x[tr], y).predict(x[test])
    data = {"key": keys[test], "similarity": current.max(axis=1), "nearest_active": win}
    for name, estimate in zip(METHODS[1:], (nn, ridge, trees), strict=True):
        data[name] = margin(estimate)
        data[name + "_six"] = estimate[:, 0]
        data[name + "_one"] = estimate[:, 1]
    return pd.DataFrame(data)


def picks(a, method, unique):
    order = a.sort_values([method, "key"], ascending=[False, True])
    if unique:
        order = order.drop_duplicates("cluster")
    return order.head(5)


def choose(forecasts):
    # A distant subset uses the full training library to define distance.
    late = forecasts[forecasts.phase.eq("later")]
    all_picks = []
    for domain, part in [("full", late), ("distant", late[late.similarity < 0.60])]:
        for method in METHODS:
            for unique in (False, True):
                top = picks(part, method, unique)
                all_picks.append(
                    top[["key", "molecule", "cluster", "similarity"]].assign(
                        domain=domain,
                        method=method,
                        distinct=unique,
                        position=np.arange(1, len(top) + 1),
                        score=top[method],
                    )
                )
    return pd.concat(all_picks, ignore_index=True)


def archive_curve(table, write):
    path = HERE / "curve_predictions.csv.gz"
    body = table.to_csv(index=False, float_format="%.10g").encode()
    if write:
        path.write_bytes(gzip.compress(body, mtime=0))
    else:
        assert body == gzip.decompress(path.read_bytes())


def main(write):
    catalog = pd.read_csv(HERE / "catalog.csv")
    assert catalog.key.is_unique
    x, sim = matrices(catalog)
    train = np.flatnonzero(catalog.phase.eq("train"))
    later = np.flatnonzero(catalog.phase.eq("later"))
    test = np.flatnonzero(catalog.phase.ne("train"))
    assert not catalog.in_early_records.iloc[later].any()
    keys = catalog.key.to_numpy()
    values = catalog[["six", "one"]].to_numpy()
    cluster = np.full(len(keys), -1)
    summary = []
    for domain, indices in [("train", train), ("later", later)]:
        labels = groups(sim[np.ix_(indices, indices)])
        cluster[indices] = labels
        summary.append(
            {
                "phase": domain,
                "parents": len(labels),
                "clusters": labels.max() + 1,
                "largest": np.bincount(labels).max(),
                "known_scaffolds": int(catalog.seen_scaffold.iloc[indices].sum()),
            }
        )
    output(pd.DataFrame(summary), "clusters", write)
    forecast = fit_predict(keys, x, sim, values, train, test)
    details = catalog.iloc[test][
        ["key", "phase", "name", "molecule", "seen_scaffold"]
    ].assign(cluster=cluster[test])
    results = details.merge(forecast, on="key", validate="1:1")
    output(results, "predictions", write)
    # Rank the stored scores so any rounding ties are resolved reproducibly.
    output(choose(pd.read_csv(HERE / "predictions.csv")), "picks", write)
    print("Full fit", summary, flush=True)
    gen = np.random.default_rng(SEED)
    curve = []
    for i in range(5):
        perm = gen.permutation(train)
        for pct in (25, 50, 75):
            sub = perm[: round(len(train) * pct / 100)]
            preds = fit_predict(keys, x, sim, values, sub, later)
            curve.append(preds.assign(fraction=pct, rep=i + 1, n=len(sub)))
        print("Subset fits finished", i + 1, flush=True)
    archive_curve(pd.concat(curve), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)
