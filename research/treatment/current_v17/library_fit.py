"""Rank a held library before attaching its outcomes. Reuse the same ParticleGAN search."""

import argparse
import json
from unittest.mock import patch

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import MACCSkeys, rdFingerprintGenerator

import library_base as base
import library_net as neural
import three_fit as common
import three_search as search
from library_base import HERE, L, P, save, stamp, table
from three_read import cosine
from three_search import SEARCH, first, m

LEARN = ["Donor 1", "Donor 2a", "Average"]
CHEM = [
    k + " " + name
    for k in ["Morgan", "MACCS"]
    for name in ["nearest hit", "three neighbors", "ridge", "binary ridge"]
]
NEURAL = [
    k + " " + name
    for k in ["Reference", "Measured", "Projected", "Generated"]
    for name in ["ridge", "binary ridge"]
]
FEATURES = CHEM + NEURAL
ARMS = {
    "All": [],
    "Without neural": NEURAL,
    "Without chemistry": CHEM,
    "Without generated": NEURAL[-2:],
    "Pairs": [],
    "Shuffled": [],
}
GROUPS = [
    FEATURES,
    CHEM,
    CHEM[:4],
    CHEM[4:],
    NEURAL,
    NEURAL[:-2],
    CHEM[:2] + CHEM[4:6],
    CHEM[2:4] + CHEM[6:] + NEURAL[:4],
]
META = ["key", "id", "family", "scenario", "source", "fraction"]
PER = 5
SINGLE = "Training winner"
LOG = "Logistic"
RIDGE = "Linear ridge"
PRIOR = "Three earlier hits"
OLD = "Earlier ridge"
TRAIN = L / "second_donor/paired.csv"
HIST = L / "airway/prior.csv"
ROUND = HERE.parents[1] / "rounds/2026-12-20-library"


def catalog():
    for scenario in ["strict", "all"]:
        for source in LEARN:
            for f in [0.25, 0.5, 1.0] if source == LEARN[0] else [1.0]:
                yield scenario, source, f


def code(s, k, f, arm):
    return f"{s}-{LEARN.index(k)}-{int(f * 100)}-" + arm.replace(" ", "-")


def kernels(t):
    meta, b = neural.stored()
    if not np.array_equal(t.key, base.frozen().key) or not meta.amount.eq(5.0).all():
        raise ValueError("Different inference input")
    v = neural.net.cf.unpack(b).reshape(4, len(t) + 1, 2, -1)
    u = v[:, :, 1].astype(float)
    delta = u[:, 1:] - u[:, [0]]
    delta[1:] -= delta[:1].copy()
    mats = [cosine(a) for a in delta]
    mol = [Chem.MolFromSmiles(s) for s in t.smiles]
    fg = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=2048, includeChirality=True
    )

    def gram(fn):
        fp = list(map(fn, mol))
        return np.array([DataStructs.BulkTanimotoSimilarity(z, fp) for z in fp])

    out = [gram(fg.GetFingerprint), gram(MACCSkeys.GenMACCSKeys), *mats]
    for a in out:
        if (
            a.shape != (len(t), len(t))
            or not np.isfinite(a).all()
            or not np.allclose(a.diagonal(), 1)
            or not np.allclose(a, a.T)
        ):
            raise ValueError("Invalid kernel")
    return out


def outcomes(t):
    tr = table(TRAIN).set_index("entry", verify_integrity=True).reindex(t.entry)
    tr = tr[["donor1", "donor2a"]].copy()
    tr.loc[t.test.to_numpy(), :] = np.nan
    u = tr[["donor1", "donor2a"]].to_numpy(float)
    if (
        not np.isnan(u[t.test]).all()
        or not np.isfinite(u[~t.test]).all()
        or len(u[~t.test]) != 913
    ):
        raise ValueError("Mismatched training data")
    return np.column_stack([u, u.mean(1)])


def estimate(K, tr, te, y):
    flag = y > 1.96
    if not np.isfinite(y).all() or len(y) != len(tr) or np.intersect1d(tr, te).size:
        raise ValueError("Not held out")
    out = []
    for j, a in enumerate(K):
        if j < 2:
            s = a[np.ix_(te, tr)]
            out.extend([s[:, flag].max(1, initial=0), m.neighbors(s) @ y])
        out.extend([m.ridge(a, tr, y, te), m.ridge(a, tr, flag.astype(float), te)])
    result = np.column_stack(out)
    if result.shape != (len(te), 16) or not np.isfinite(result).all():
        raise ValueError("Incomplete feature")
    return result


def design(K, tr, te, g, y):
    a = np.full((len(tr), 16), np.nan)
    for k in np.unique(g):
        keep = g == k
        a[keep] = estimate(K, tr[~keep], tr[keep], y[~keep])
    z = estimate(K, tr, te, y)
    return m.midrank(a, a), m.midrank(a, z), z


def key(a):
    return first.identifier(a)


def previous(t):
    u = table(HIST).set_index("name", verify_integrity=True).loc[t.name]
    return {PRIOR: u.prior_growth.to_numpy(), OLD: u.ridge.to_numpy()}


def baseline(x, z, raw, g, family, target, q):
    labels = {k: raw[:, i] for i, k in enumerate(FEATURES)}
    ab = m.pairs(g, family, target)
    best = int(search.quality(x, g, ab, target, False).argmax())
    labels[SINGLE] = z[:, best]
    labels[LOG] = first.logistic(x, target, z)
    labels[RIDGE] = m.linear(x, target.astype(float), z)
    labels["Equal vote"] = z.mean(1)
    labels["Chemical logistic"] = first.logistic(x[:, :8], target, z[:, :8])
    labels["Chemical ridge"] = m.linear(x[:, :8], target.astype(float), z[:, :8])
    labels.update(q)
    return labels, FEATURES[best]


def one(t, K, observed, s, k, fraction, refit, check):
    tr, te, g = base.split(t, s, fraction)
    family = t.family.to_numpy()[tr]
    y = observed[tr, LEARN.index(k)]
    row = t.iloc[te].reset_index(drop=True)
    if not row.test.all() or set(row.key) & set(t.key.iloc[tr]):
        raise ValueError("External leak")
    x, z, raw = design(K, tr, te, g, y)
    target = y > 1.96
    vals, hit = baseline(x, z, raw, g, family, target, previous(row))
    pred = row[["key", "family"]].assign(
        id=key(row), scenario=s, source=k, fraction=fraction
    )[META]
    weights = []
    diagnostics = []
    for arm in ARMS if fraction == 1 else ["All"]:
        run = code(s, k, fraction, arm)
        if arm == "Shuffled":
            rng = np.random.default_rng(20261220)
            yy = y.copy()
            for a in np.unique(g):
                yy[g == a] = rng.permutation(yy[g == a])
            xx, zz, _ = design(K, tr, te, g, yy)
            yn = yy > 1.96
        else:
            xx, zz, yn = x, z, target
        meta = {
            "run": run,
            "fit": stamp(HERE / "library_fit.py"),
            "search": stamp(HERE / "three_search.py"),
            "inference": stamp(P / "cell/receipt.json"),
            "train": stamp(TRAIN),
            "plan": stamp(HERE / "LIBRARY_PLAN.md"),
        }
        with patch.multiple(search, FEATURES=FEATURES, GROUPS=GROUPS, ARMS=ARMS):
            proposal, log = search.search(
                xx,
                zz,
                g,
                family,
                yn,
                arm,
                meta,
                P / "fits" / (run + ".json.gz"),
                refit,
                check,
            )
        spec = {
            "scenario": s,
            "source": k,
            "fraction": fraction,
            "arm": arm,
            "run": run,
        }
        diagnostics.append(
            log.assign(
                **spec,
                train=len(tr),
                families=len(set(family)),
                held=len(te),
                positive=yn.sum(),
                selected=hit if arm == "All" else "",
            )
        )
        for what in SEARCH:
            rule = common.method(arm, what)
            if rule in vals:
                raise ValueError("Duplicate prediction")
            v = proposal[what]
            vals[rule] = zz @ v
            weights.append(
                {**spec, "rule": rule, **dict(zip(FEATURES, v, strict=True))}
            )
        print(run, len(tr), int(yn.sum()), flush=True)
    return (
        pd.concat([pred, pd.DataFrame(vals)], axis=1),
        pd.DataFrame(weights),
        pd.concat(diagnostics, ignore_index=True),
    )


def methods(a):
    return [k for k in a if k not in META and not a[k].isna().all()]


def slice_of(t, s, k, f):
    return t[t.scenario.eq(s) & t.source.eq(k) & t.fraction.eq(f)].reset_index(
        drop=True
    )


def select(t, z):
    out = []
    picks = {}
    test = t[t.test].reset_index(drop=True)
    count = 0
    for s, k, f in catalog():
        q = slice_of(z, s, k, f)
        labels = methods(q)
        if (
            not q.key.equals(test.key)
            or not np.array_equal(q.id, key(test))
            or not np.isfinite(q[labels].to_numpy()).all()
        ):
            raise ValueError("Missing external score")
        for name in labels:
            r = q.sort_values([name, "key"], ascending=[False, True])
            choice = r.head(PER)
            edge = choice[name].iloc[-1]
            out.append(
                choice[META].assign(
                    rule=name,
                    position=np.arange(1, PER + 1),
                    score=choice[name],
                    tied=r[name].eq(edge).sum(),
                    places=choice[name].eq(edge).sum(),
                )
            )
            if k == LEARN[0] and f == 1:
                picks[s + " / " + name] = choice.id.tolist()
        count += len(q)
    if count != len(z) or len(set(test.key)) != 113:
        raise ValueError("Duplicate score")
    return pd.concat(out, ignore_index=True), picks


def manifest():
    files = [
        HERE / k
        for k in [
            "library_base.py",
            "library_net.py",
            "library_fit.py",
            "LIBRARY_PLAN.md",
            "three_search.py",
            "three_fit.py",
            "first_fit.py",
            "mixture_rules.py",
            "warning_model.py",
        ]
    ]
    files.extend(
        [
            TRAIN,
            HIST,
            P / "cell/receipt.json",
            P / "inputs.json",
            P / "scores.csv.gz",
            P / "choices.csv.gz",
            P / "training.csv",
            P / "weights.csv",
            ROUND / "round.json",
            ROUND / "picks.json",
        ]
    )
    runs = {p.name: stamp(p) for p in sorted((P / "fits").glob("*.json.gz"))}
    if set(runs) != {
        code(s, k, f, a) + ".json.gz"
        for s, k, f in catalog()
        for a in (ARMS if f == 1 else ["All"])
    }:
        raise ValueError("Missing run")
    return {"files": {p.name: stamp(p) for p in files}, "runs": runs}


def frozen():
    t = base.frozen()
    neural.stored()
    if json.loads((P / "lock.json").read_text()) != manifest():
        raise ValueError("Changed ranking")
    z = table(P / "scores.csv.gz")
    a, ids = select(t, z)
    save(P / "choices.csv.gz", a, True)
    save(ROUND / "picks.json", ids, True)
    return t[t.test].reset_index(drop=True), z, a


def run(only, refit, check):
    t = base.frozen()
    K = kernels(t)
    y = outcomes(t)
    rows = []
    for s, k, f in catalog():
        if only and s != only:
            continue
        rows.append(one(t, K, y, s, k, f, refit, check))
    if only:
        return
    z, w, d = [pd.concat(v, ignore_index=True) for v in zip(*rows, strict=True)]
    choices, ids = select(t, z)
    info = {
        "title": "COPD · higher growth in another compound library",
        "design": "Five ENZO compounds each. One shared donor. Compare allowing and excluding relatives.",
        "source": "research/treatment/current_v17/LIBRARY_PLAN.md",
        "endpoint": "Published ENZO growth Z above 1.96 at 5 µM",
    }
    for name, value in [
        ("scores.csv.gz", z),
        ("weights.csv", w),
        ("training.csv", d),
        ("choices.csv.gz", choices),
        (ROUND / "picks.json", ids),
        (ROUND / "round.json", info),
    ]:
        save(P / name, value, check)
    save(P / "lock.json", manifest(), check)
    frozen()
    print(len(ids), "rankings locked", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--only", choices=["strict", "all"])
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
