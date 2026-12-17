"""Freeze ranks using a single observed reading plus whole-family predictions."""

import argparse
import sys

import numpy as np
import pandas as pd

from source import HERE, ROOT, ROUND, emit, entries, read, stamp
from states import features

sys.path.insert(0, str(ROOT / "wider_tests"))
import fit
from inputs import MAIN, OBS, PRIME, RULES
from roster import chemistry, kernels

if fit.D != "copd" or fit.ROOT != ROOT or MAIN != "Smoking groups":
    raise ValueError("Wrong study imports")

BASE = "First donor alone"
PLUS = "First + "
TOP = PLUS + PRIME
LEVEL = 1.96
SEED = 18122026
SPLIT_SEED = 17122026
DONORS = ["donor1", "donor2a"]
VIEWS = [MAIN, "Disease reversal", "ParticleGAN reversal"]
PANELS = [
    "near",
    "all linked",
    "near two sources",
    "near products",
    "near additions",
    "prior linked",
    "prior near",
]


def values(x):
    z = read("identity.csv").query("used")
    measured = entries().merge(
        z[["key", "name"]], left_on="entry", right_on="name", validate="1:1"
    )
    y = measured.groupby("key", sort=True)[DONORS].mean()
    if not y.index.equals(pd.Index(x.key)) or not np.isfinite(y.to_numpy()).all():
        raise ValueError("Misaligned drug readings")
    return y


def observed(t, x, first, early=False):
    if early:
        z = entries().set_index("entry")
        measured = pd.Series(z.loc[x.code, first].to_numpy(), index=x.key)
    else:
        measured = values(x)[first]
    s = measured.loc[t.index]
    if not np.isfinite(s.to_numpy()).all():
        raise ValueError("Missing first measurement")
    return s


def augment(frame, seen):
    if not frame.index.equals(seen.index) or not frame.index.is_unique:
        raise ValueError("Unbalanced first measurements")
    r = frame.rank(method="average", pct=True)
    q = seen.rank(method="average", pct=True)
    mix = (r.add(q, axis=0) / 2).round(13).add_prefix(PLUS)
    return pd.concat([seen.rename(BASE), frame, mix], axis=1)


def panels(x, data=None):
    if not x.key.is_unique or not x.um.eq(5).all():
        raise ValueError("Ambiguous prompt")
    k, g = chemistry(x)
    np.testing.assert_array_equal(g, x.family)
    score = values(x).to_numpy()
    if data is None:
        data = features()
    mat = {"Chemistry": k}
    for name, v in data.items():
        mat["CellGemma " + name] = (k + kernels.cosine(v)) / 2
    rng = np.random.default_rng(SPLIT_SEED)
    order = rng.permutation(np.unique(g))
    q = np.arange(len(x))
    ok = np.ones(len(x), dtype=bool)
    ranked, audit = fit.predict(x, score, k, mat, ok, q, order)
    signal = read("signals.csv").query("pool=='near'").set_index("key")[VIEWS]
    results = []
    for frac, b in ranked.items():
        for name, mask in [
            ("all linked", ok),
            ("near", ok),
            ("near two sources", x.two_sources),
            ("near products", x.verified),
            ("near additions", ~x.previous),
        ]:
            frame = b.loc[x.loc[mask, "key"]]
            if name != "all linked":
                frame = fit.combine(frame.join(signal, how="inner", validate="1:1"))
            for first in DONORS:
                r = augment(frame, observed(frame, x, first))
                results.append(fit.ranked(x, r, name, frac).assign(first=first))
    return results, audit


def original():
    old = read("../wider_tests/compounds.csv")
    a = read("../wider_tests/predictions.csv.gz")
    a = a[a.fraction.eq(1)]
    t = []
    for source, name in [("near", "prior near"), ("no RNA required", "prior linked")]:
        q = a[a.pool == source]
        rules = RULES + ([*VIEWS, PRIME, OBS] if source == "near" else [])
        b = q.pivot(index="key", columns="rule", values="score")[rules]
        for first in DONORS:
            ext = augment(b, observed(b, old, first, early=True))
            z = fit.ranked(old, ext, name, 1.0).assign(first=first)
            # All reused ranks must match exactly after serialization.
            old_ranks = (
                q[q.rule.isin(rules)].set_index(["key", "rule"])["rank"].sort_index()
            )
            new_ranks = (
                z[z.rule.isin(rules)].set_index(["key", "rule"])["rank"].sort_index()
            )
            pd.testing.assert_series_equal(old_ranks, new_ranks)
            t.append(z)
    return t


def freeze(check=False):
    x = read("compounds.csv")
    blocks, audit = panels(x)
    z = pd.concat(blocks + original(), ignore_index=True)
    if set(z.pool) != set(PANELS):
        raise ValueError("Coverage changed")
    main = z[(z["first"] == DONORS[0]) & z.pool.eq("near") & z.fraction.eq(1)]
    if main.key.nunique() != 817 or main.groupby("rule").size().nunique() != 1:
        raise ValueError("Eligibility drift")
    picks = {m: a.nsmallest(5, "rank").id.to_list() for m, a in main.groupby("rule")}
    emit("training.csv", pd.DataFrame(audit), check)
    emit("rankings.csv.gz", z, check)
    emit("choices.csv", main[main["rank"] <= 10], check)
    emit(ROUND / "picks.json", picks, check)
    emit(
        ROUND / "round.json",
        {
            "title": "Choosing the second airway measurement",
            "endpoint": "Four-day growth at 5 µM above 1.96 in both donors. The first donor is already observed for some rules.",
            "design": "Historical replay of 817 compounds. All outcomes were known. Predictions from other compounds hold out the entire chemical family. No inference to new donors.",
            "source": "research/treatment/second_donor/PLAN.md",
        },
        check,
    )
    emit(
        "frozen.json",
        {
            f: stamp(HERE / f)
            for f in [
                "PLAN.md",
                "identity.csv",
                "compounds.csv",
                "inference.json",
                "signals.csv",
                "rankings.csv.gz",
                "../cell_checks/donors.csv",
                "../wider_tests/predictions.csv.gz",
                "../wider_tests/fit.py",
            ]
        },
        check,
    )
    print(len(picks), len(z), z.groupby("pool").key.nunique().to_dict())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    freeze(p.parse_args().check)
