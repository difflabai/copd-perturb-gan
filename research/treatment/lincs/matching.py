"""Try to match each drug and its concentration on common named genes."""

import argparse

import numpy as np
import pandas as pd

from catalogue import HERE
from rank import Experiment, write_or_check
from signature import unit


def paired_scores(x, y, group):
    # compounds x nominal doses x genes. In the negative control no
    # query or relative's simulation enters the mean query vector.
    assert x.shape == y.shape and x.shape[1] == 2
    outside = group[:, None] != group[None, :]
    assert np.min(outside.sum(1)) > 0
    mu = np.einsum("ij,jkg->ikg", outside.astype(float) / outside.sum(1)[:, None], x)
    results = []
    for tag, query in [("matched", x), ("training_mean", mu)]:
        q = unit(query)
        trial = unit(y)
        align = np.einsum("idg,jdg->dij", q, trial)
        cross = np.einsum("idg,idg->id", q, trial[:, ::-1, :])
        own = align.diagonal(axis1=1, axis2=2).T
        gap = np.round(own.sum(1) - cross.sum(1), 11)
        for i in range(len(group)):
            for j in range(2):
                margin = (own[i, j] - align[j, i]).round(11)
                direct = margin[outside[i]]
                results.append(
                    {
                        "idx": i,
                        "level": (0.5, 5)[j],
                        "rule": tag,
                        "cosine": own[i, j],
                        "own_rank": 1
                        + np.sum(margin < 0)
                        + 0.5 * (np.sum(margin == 0) - 1),
                        "outside": len(direct),
                        "mean_other": align[j, i, outside[i]].mean(),
                        "win": (np.sum(direct > 0) + 0.5 * np.sum(direct == 0))
                        / len(direct),
                        "swap_gain": gap[i],
                        "dose_credit": 0.5 + 0.5 * np.sign(gap[i]),
                    }
                )
    return pd.DataFrame(results)


def summarize(result):
    t = (
        result.groupby(["key", "family"])
        .agg(
            win=("win", "mean"),
            dose_credit=("dose_credit", "mean"),
            cosine=("cosine", "mean"),
            other=("mean_other", "mean"),
        )
        .reset_index()
    )
    g = pd.factorize(t.family, sort=True)[0]
    n = max(g) + 1
    w = np.random.default_rng(12062026).multinomial(n, np.full(n, 1 / n), 10000)[:, g]
    row = {
        "n": len(t),
        "families": n,
        "own": t.cosine.mean(),
        "other": t.other.mean(),
        "median_rank": result.own_rank.median(),
        "first": (result.own_rank == 1).sum(),
        "correct": (t.dose_credit == 1).sum(),
        "tied": (t.dose_credit == 0.5).sum(),
    }
    for k in ("win", "dose_credit"):
        val = w @ t[k].to_numpy() / w.sum(1)
        row[k] = t[k].mean()
        row[k + "_low"], row[k + "_high"] = np.quantile(val, [0.025, 0.975])
    return row


def check(write):
    all_sig = pd.read_csv(HERE / "vectors.csv.gz")
    all_sig = all_sig[all_sig.pool.eq("full")].drop(columns="pool")
    sims = pd.read_csv(HERE / "generated.csv.gz").drop(columns="name")
    cols = sorted(set(sims.columns) & set(all_sig.columns) - {"key", "anchor"})
    assert len(cols) == 962
    s = Experiment.build("copd", HERE)
    changed = pd.read_csv(HERE / "dose.csv")
    match = changed[changed.changed_lines > 0]
    near = Experiment.build("copd", HERE, "close")
    panels = {"all": s, "changed": s.table[s.table.key.isin(match.key)], "close": near}
    results = []
    metrics = []
    for label, b in panels.items():
        u = b.table if hasattr(b, "table") else b

        def select(z, u=u):
            return np.stack(
                [
                    z[z.anchor == a].set_index("key").loc[u.key, cols].to_numpy()
                    for a in [0.5, 5]
                ],
                axis=1,
            )

        tbl = paired_scores(select(sims), select(all_sig), u.family.to_numpy())
        tbl["key"] = u.key.to_numpy()[tbl.idx]
        tbl["name"] = u.name.to_numpy()[tbl.idx]
        tbl["family"] = u.family.to_numpy()[tbl.idx]
        results.append(tbl.drop(columns="idx").assign(panel=label))
        for rule, g in tbl.groupby("rule"):
            metrics.append(dict(panel=label, rule=rule, **summarize(g)))
    out = pd.DataFrame(metrics)
    write_or_check(
        HERE / "identities.csv", pd.concat(results, ignore_index=True), write
    )
    write_or_check(HERE / "retrieval.csv", out, write)
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    check(p.parse_args().write)
