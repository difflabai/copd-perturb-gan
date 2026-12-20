"""Compare family pairs predicted by the same inner fit. Never compare shifted means."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import mixture_rules as mix
import response_fit as f
from response_fit import data, m, s

ROOT = s.HERE / "voting"
ROUND = s.ROOT.parent / "rounds/2026-12-20-paired-responses"
BOTH = "Paired"
SINGLE = "Single"
SIGNED = "Paired signed"
ORIGINAL = "Single signed"
NOGEN = "Without generated"
NOCELL = "Without CellGemma"
GROUPS = [
    m.FEATURES,
    m.DIRECT,
    m.RNA,
    m.SIX,
    m.GEM,
    [m.DIRECT[0], m.DIRECT[2]],
    [m.CHEM, m.RNA[0]],
    m.DIRECT[:3],
]
DROP = {NOGEN: m.OMIT[m.NO_GEN], NOCELL: m.OMIT[m.NO_CELL]}
MAIN = BOTH + " / " + mix.PG
DETAIL = [BOTH, SINGLE, SIGNED, ORIGINAL, NOCELL, NOGEN]


def sign(x):
    if not np.isfinite(x).all():
        raise ValueError("Invalid vote")
    return np.where(abs(x) <= 1e-12, 0.0, np.sign(x))


def single(raw):
    if set(m.FEATURES) - set(raw):
        raise ValueError("Incomplete input")
    return np.column_stack([raw[name] for name in m.FEATURES])


def conditional(tr, family, y, kernels, static):
    """Return actual held-pair contrasts. Exclude all family members, on both sides."""
    if len(y) != len(tr) or len(family) != len(tr) or len(np.unique(family)) < 3:
        raise ValueError("Insufficient support")
    left, right = np.where(np.triu(family[:, None] != family, 1))
    changes = np.empty((len(left), 16))
    # No model is refit using data from the two queried families.
    bank = {}
    for h, (i, j) in enumerate(zip(left, right, strict=True)):
        keys = tuple(sorted([family[i], family[j]]))
        if keys not in bank:
            withhold = np.isin(family, keys)
            outside = tr[~withhold]
            inside = tr[withhold]
            raw = {k: v[inside] for k, v in static.items()}
            raw.update(
                {
                    k: m.fit(kernels[k], outside, y[~withhold], inside)
                    for k in m.FEATURES
                    if k not in static
                }
            )
            where = {value: i for i, value in enumerate(inside)}
            bank[keys] = (where, single(raw))
        lookup, scores = bank[keys]
        changes[h] = sign(scores[lookup[tr[i]]] - scores[lookup[tr[j]]])
    return changes, left, right


def examples(v, y, i, j):
    keep = (y[i] > 0) != (y[j] > 0)
    diff = v[keep] * np.where(y[i[keep], None] > 0, 1.0, -1.0)
    if not len(diff):
        raise ValueError("No different-class pairs")
    n = len(diff)
    return np.vstack([diff, np.zeros_like(diff)]), (np.arange(n), np.arange(n, 2 * n))


def vote(x, fam):
    if len(x) != len(fam) or not np.isfinite(x).all():
        raise ValueError("Bad voting matrix")
    different = fam[:, None] != fam
    if not different.any(1).all():
        raise ValueError("Need competitors")
    return (sign(x[:, None] - x[None]) * different[:, :, None]).sum(1) / different.sum(
        1
    )[:, None]


def options(state, fraction):
    return DETAIL if state == "mean" and fraction == 1 else [BOTH]


def path(state, arm, k, fraction):
    return (
        ROOT
        / "fits"
        / f"{state}-{arm.replace(' ', '-')}-{k}-{int(100 * fraction)}.json.gz"
    )


def fold(t, params, state, k, fraction, refit, check):
    tr, te = data.split(t, k, fraction)
    family = t.family.to_numpy()
    if set(family[tr]) & set(family[te]) or set(t.series.iloc[tr]) & set(
        t.series.iloc[te]
    ):
        raise ValueError("Held data in training")
    y = f.target(t, tr, state)
    kernels, static = params
    x, _, raw = m.stack(t, kernels, static, tr, te, y)
    test = vote(single(raw), family[te])
    pair, l, r = conditional(tr, family[tr], y, kernels, static)
    # Preserve raw predictions in the single-family-out control, including extrapolation.
    prior = {}
    for name in m.FEATURES:
        if name in static:
            prior[name] = static[name][tr]
            continue
        a = np.empty(len(tr))
        for v in np.unique(family[tr]):
            own = family[tr] == v
            a[own] = m.fit(kernels[name], tr[~own], y[~own], tr[own])
        prior[name] = a
    single_x = single(prior)
    np.testing.assert_allclose(x, m.m.midrank(single_x, single_x), rtol=0, atol=1e-15)
    previous = sign(single_x[l] - single_x[r])
    pred = {"Vote " + k: v for k, v in zip(m.FEATURES, test.T, strict=True)}
    pred["Equal votes"] = test.mean(1)
    diag = []
    weights = []
    comparison = []
    for name, values in [("Paired", pair), ("Single", previous)]:
        train, ab = examples(values, y, l, r)
        for key, score in zip(m.FEATURES, m.m.quality(train, ab), strict=True):
            comparison.append(
                {
                    "arm": name,
                    "state": state,
                    "fraction": fraction,
                    "fold": k,
                    "n": len(tr),
                    "pairs": len(ab[0]),
                    "feature": key,
                    "ordering": score,
                }
            )
    for arm in options(state, fraction):
        train, ab = examples(previous if arm in (SINGLE, ORIGINAL) else pair, y, l, r)
        metadata = {
            "fold": k,
            "arm": arm,
            "state": state,
            "fraction": fraction,
            "train": t.key.iloc[tr].tolist(),
            "test": t.key.iloc[te].tolist(),
            "target": mix.digest(y),
        }
        pars, stats = mix.search(
            train,
            ab,
            test,
            path(state, arm, k, fraction),
            m.FEATURES,
            GROUPS,
            DROP.get(arm, []),
            metadata,
            refit,
            check,
            signed=arm in (SIGNED, ORIGINAL),
        )
        for key, w in pars.items():
            pred[arm + " / " + key] = test @ w
            weights.append(
                dict(
                    arm=arm,
                    rule=key,
                    fold=k,
                    state=state,
                    fraction=fraction,
                    **dict(zip(m.FEATURES, w, strict=True)),
                )
            )
        if len(stats):
            diag.append(
                stats.assign(
                    arm=arm,
                    state=state,
                    fold=k,
                    fraction=fraction,
                    n=len(tr),
                    pairs=len(ab[0]),
                )
            )
    old = s.table(f.ROOT / "scores.csv.gz")
    old = old[
        (old.fraction == fraction) & (old.state == state) & (old.fold == k)
    ].set_index("key", verify_integrity=True)
    for key in [f.MAIN, m.CHEM, *m.RNA, *m.DIRECT, m.COMBO, m.LAB]:
        pred[key] = old.loc[t.key.iloc[te], key].to_numpy()
        if key in raw:
            np.testing.assert_allclose(pred[key], raw[key], atol=1e-12, rtol=0)
    scores = pd.DataFrame(pred)
    if not np.isfinite(scores.to_numpy()).all():
        raise ValueError("Invalid scores")
    info = t.iloc[te][["key", "family", "fold"]].reset_index(drop=True)
    print(state, k, fraction, len(y), len(l), len(ab[0]), scores.shape, flush=True)
    return (
        pd.concat([info, scores], axis=1).assign(state=state, fraction=fraction),
        pd.DataFrame(weights),
        pd.concat(diag, ignore_index=True),
        pd.DataFrame(comparison),
    )


def board(t, z):
    boards = []
    picks = None
    for (state, fraction), q in z.groupby(["state", "fraction"]):
        v, p = f.choices(t, q.dropna(axis=1, how="all"))
        if state == "mean" and fraction == 1:
            picks = p
        if v.isna().any().any():
            raise ValueError("Missing forecast")
        boards.append(v)
    if not picks:
        raise ValueError("No full lists")
    return pd.concat(boards, ignore_index=True), picks


def receipt():
    paths = (
        [
            ROOT / x
            for x in [
                "scores.csv.gz",
                "training.csv",
                "weights.csv.gz",
                "choices.csv.gz",
                "individual.csv",
            ]
        ]
        + [
            s.HERE / x
            for x in [
                "response_fit.py",
                "response_model.py",
                "vote_fit.py",
                "mixture_rules.py",
                "VOTE_PLAN.md",
                "warning_model.py",
                "prediction/lock.json",
            ]
        ]
        + [ROUND / x for x in ["picks.json", "round.json"]]
    )
    files = [
        path(state, arm, k, r)
        for state in f.STATES
        for r in data.FRACTIONS
        for arm in options(state, r)
        for k in range(2)
    ]
    if set((ROOT / "fits").glob("*.json.gz")) != set(files):
        raise ValueError("Missing model")
    return {str(p.relative_to(s.ROOT.parent)): s.stamp(p) for p in paths + files}


def frozen():
    t, _, _ = f.frozen()
    if receipt() != json.loads((ROOT / "lock.json").read_text()):
        raise ValueError("Incomplete predictions")
    z = s.table(ROOT / "scores.csv.gz")
    a, p = board(t, z)
    s.save(ROOT / "choices.csv.gz", a, True)
    s.save(ROUND / "picks.json", p, True)
    return t, z, a


def run(archive, blocks, refit, check):
    t, _, _ = f.frozen()
    source = f.sources(archive, t)
    cell = f.readouts(f.fw.stored())
    rows = []
    for state in f.STATES:
        params = f.prepare(state, t, source, cell)
        for k in range(2):
            if blocks and k + 2 * f.STATES.index(state) not in blocks:
                continue
            for r in data.FRACTIONS:
                rows.append(fold(t, params, state, k, r, refit, check))
    if blocks:
        return
    z, w, d, j = [pd.concat(q, ignore_index=True) for q in zip(*rows, strict=True)]
    a, p = board(t, z)
    info = {
        "title": "Do fair training comparisons keep useful airway measurements?",
        "design": "Repeat on the same 72 conditions. Exclude both training families before comparing their scores.",
        "endpoint": "Positive direct bronchial RNA direction twice. No measurement of function or health.",
        "source": "research/treatment/current_v17/VOTE_PLAN.md",
    }
    for dest, u in [
        (ROOT / "scores.csv.gz", z),
        (ROOT / "choices.csv.gz", a),
        (ROOT / "weights.csv.gz", w),
        (ROOT / "training.csv", d),
        (ROOT / "individual.csv", j),
        (ROUND / "picks.json", p),
        (ROUND / "round.json", info),
    ]:
        s.save(dest, u, check)
    s.save(ROOT / "lock.json", receipt(), check)
    frozen()
    print(len(p), "lists", len(d), "proposal sets")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--blocks", type=int, nargs="+", choices=range(6))
    run(**vars(p.parse_args()))
