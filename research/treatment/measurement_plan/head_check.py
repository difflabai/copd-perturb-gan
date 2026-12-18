"""Score the locked head-to-head comparisons and retain all negative outcomes."""

import argparse
import json
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

from audit import match, read_plates
from common import HERE, PINS, SEEDS, load, publish, same, source
from coverage_scores import OUTCOME
from gemma_inputs import LEVEL
from gemma_rank import ABLATE, BASE, METHODS
from head_inputs import BASE as DRUGS
from head_inputs import EXPECTED, MOST, OUT, PAIR, PRIMARY
from head_rank import difference, lock

N_BOOT = 2000
SEED = 20261218
SLICES = [
    "all",
    "added",
    "earlier",
    "both growth",
    "same plates",
    "stable order",
    "single hit",
]
ACTIONS = [*BASE, "chance"]
KEYS = [
    "family",
    "minimum",
    "initial",
    "remaining",
    "pass_direct",
    "pass_generated",
    "under_peak",
    "warning",
    "name",
]


def frozen(d):
    f = OUT / d
    if lock(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("Changed inputs or predictions")
    a = load(f / "design.csv")
    x = difference(a, load(f / "drug_scores.csv"))
    publish(f / "predictions.csv", x, True)
    if (
        a.duplicated(DRUGS + ["rule"]).any()
        or set(a.rule) != {PRIMARY, MOST}
        or not (a.a < a.b).all()
    ):
        raise ValueError("Drug pairs")
    return x


def observed(d):
    root, _ = source(d)
    with patch.dict(sys.modules):
        sys.modules.pop("audit", None)
        import growth_audit
    sys.modules["growth_audit"] = growth_audit
    gp = growth_audit.gp
    if gp.SITE != d:
        raise ValueError("Wrong growth panel")
    _, growth = gp.load()
    cut, avail, plates = read_plates(root)
    options = load(OUT / d / "all_pairs.csv")
    rows = []
    for r in options.itertuples():
        q = [avail[r.key, k] for k in (r.low, r.high)]
        first, later, gen, remaining = (
            min(h[k] for h in q)
            for k in ("first", "later_direct", "first_pg", "later_separate")
        )
        if (
            min(h["plates"] for h in q) < 2
            or not np.isfinite([first, later, gen, remaining]).all()
        ):
            raise ValueError("Missing repeat")
        g, _ = match(growth[r.key], r.low, r.high, r.free_peak)
        rows.append(
            dict(
                initial=first,
                remaining=later,
                minimum=min(first, later),
                generated=min(gen, remaining),
                cutoff=cut.direct,
                generated_cutoff=cut.separate,
                pass_direct=min(first, later) > cut.direct,
                pass_generated=min(gen, remaining) > cut.separate,
                **g,
            )
        )
    a = pd.concat([options, pd.DataFrame(rows)], axis=1)
    ref = load(HERE / "coverage" / d / "observed.csv")
    prev = ref[ref.comparison.eq(OUTCOME) & ref.n.ge(3)]
    was = a[a.previous]
    keys = [*PAIR, "family", "name", "n", "free_peak"]
    before = was.merge(prev, on=keys, validate="1:1")
    if (
        len(before) != len(was)
        or len(before) != len(prev)
        or not before.warning.eq(before.nearby_warning).all()
    ):
        raise ValueError("Incomplete original panel")
    for k in ["minimum", "generated", "pass_direct", "pass_generated"]:
        same(before[k + "_x"], before[k + "_y"])
    return a, plates.groupby(LEVEL).rna_plate.agg(frozenset).to_dict()


def pairs(x, data, plates):
    m = x.drop(columns=METHODS).copy()
    for k in DRUGS:
        right = data[[*PAIR, *KEYS]].rename(
            columns={"key": k, **{c: c + "_" + k for c in KEYS}}
        )
        m = m.merge(right, on=[k, "low", "high"], how="left", validate="m:1")
    if (
        not x[DRUGS].equals(m[DRUGS])
        or m.isna().any().any()
        or m.family_a.eq(m.family_b).any()
        or not np.isfinite(x[METHODS]).all().all()
    ):
        raise ValueError("Invalid comparison")
    for k in ("initial", "remaining", "minimum"):
        m[k + "_order"] = np.sign(m[k + "_a"] - m[k + "_b"])
    m["stable"] = m.initial_order.eq(m.remaining_order) & m.initial_order.ne(0)
    m["replicates"] = m.initial_order.ne(0) & m.remaining_order.ne(0)
    m["sole_hit"] = m.pass_direct_a.ne(m.pass_direct_b)
    if (
        not (m.pass_direct_a[m.sole_hit] == (m.minimum_order[m.sole_hit] > 0)).all()
        or (m.sole_hit & m.minimum_order.eq(0)).any()
    ):
        raise ValueError("Inconsistent hit")
    m["both_clear"] = m.under_peak_a & m.under_peak_b
    for k in ("low", "high"):
        m["shared_" + k] = [
            len(plates[a, u] & plates[b, u])
            for a, b, u in zip(m.a, m.b, m[k], strict=True)
        ]
    m["shared"] = m.shared_low.gt(0) & m.shared_high.gt(0)
    credit = 0.5 + 0.5 * m.minimum_order.to_numpy()[:, None] * np.sign(
        x[METHODS].to_numpy()
    )
    credit[m.minimum_order.eq(0)] = np.nan
    return pd.concat([m, pd.DataFrame(credit, columns=METHODS)], axis=1)


def sample(families, n=N_BOOT):
    ids = pd.Index(sorted(set(families)))
    rng = np.random.default_rng(SEED)
    return ids, rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=n)


def limits(v):
    valid = v[np.isfinite(v)]
    low, high = np.quantile(valid, [0.025, 0.975]) if len(valid) else (np.nan, np.nan)
    return {"draws": len(valid), "lo": low, "hi": high}


def counts(x):
    return {
        "drugs": len(set(x.a) | set(x.b)),
        "families": len(set(x.family_a) | set(x.family_b)),
        "pairs": len(x),
        "usable": int(x.minimum_order.ne(0).sum()),
        "sole_hits": int(x.sole_hit.sum()),
        "agreements": int(x.stable.sum()),
        "repeatable": int(x.replicates.sum()),
        "both_growth": int(x.both_clear.sum()),
        "same_plates": int(x.shared.sum()),
    }


def evaluate(t, index, draw):
    first = index.get_indexer(t.family_a)
    second = index.get_indexer(t.family_b)
    if (first < 0).any() or (second < 0).any() or (first == second).any():
        raise ValueError("Unknown family or common family")
    # Overlapping edges share the exact same family multiplicities.
    edges = np.sort(np.stack([first, second], axis=1), axis=1)
    unique, idx, cnt = np.unique(edges, axis=0, return_inverse=True, return_counts=True)
    x = t[METHODS].to_numpy()
    if not np.isfinite(x).all():
        raise ValueError("Unscored pair")
    by_family = np.zeros((len(unique), len(METHODS)))
    np.add.at(by_family, idx, x)
    m = draw[:, unique[:, 0]] * draw[:, unique[:, 1]]
    scores = []
    for tag, weight in [("drugs", np.ones(len(cnt))), ("families", 1 / cnt)]:
        out = np.full((1 + len(draw), len(METHODS)), np.nan)
        if len(t):
            w = m * weight
            totals = w @ cnt
            good = totals > 0
            out[1:][good] = (w[good] @ by_family) / totals[good, None]
            out[0] = (weight @ by_family) / (weight @ cnt)
        scores.append((tag, len(unique), out))
    return scores


def subsets(a):
    return dict(
        zip(
            SLICES,
            [
                a,
                a[~a.earlier],
                a[a.earlier],
                a[a.both_clear],
                a[a.shared],
                a[a.stable],
                a[a.sole_hit],
            ],
            strict=True,
        )
    )


def contrasts(scores, meta):
    methods = {name: scores[:, i] for i, name in enumerate(METHODS)}
    methods["chance"] = np.full(len(scores), 0.5)
    rows = []
    for drug, removed in zip(SEEDS, ABLATE, strict=True):
        for ref in [*ACTIONS, removed]:
            delta = methods[drug] - methods[ref]
            ci = limits(delta[1:])
            passed = bool(
                (delta[0] > 0 if ref == "chance" else delta[0] >= 0.05) and ci["lo"] > 0
            )
            rows.append(
                {
                    **meta,
                    "method": drug,
                    "reference": ref,
                    "gain": delta[0],
                    **ci,
                    "passes": passed,
                }
            )
    return rows


def score(d, t):
    if (
        t.groupby("rule").size().to_dict()
        != {k: EXPECTED[d][2] for k in (PRIMARY, MOST)}
        or not t.groupby("rule").earlier.sum().eq(EXPECTED[d][3]).all()
    ):
        raise ValueError("Comparison count")
    methods = []
    diffs = []
    decision = []
    index, draw = sample([*t.family_a, *t.family_b])
    for rule, a in t.groupby("rule"):
        for part, g in subsets(a).items():
            valid = g[g.minimum_order.ne(0)]
            for unit, families, values in evaluate(valid, index, draw):
                meta = dict(
                    disease=d,
                    rule=rule,
                    group=part,
                    weight=unit,
                    **counts(g),
                    usable_families=counts(valid)["families"],
                    family_pairs=families,
                )
                for j, name in enumerate(METHODS):
                    s = values[:, j]
                    k = valid.loc[valid.sole_hit, name]
                    methods.append(
                        {
                            **meta,
                            "method": name,
                            "accuracy": s[0],
                            **limits(s[1:]),
                            "correct": valid[name].sum(),
                            "found_single": k.sum(),
                            "single_rate": k.mean(),
                        }
                    )
                    if unit == "drugs":
                        same(s[0], valid[name].mean())
                changes = contrasts(values, meta)
                diffs.extend(changes)
                n = meta["usable_families"]
                ok = n >= 30 and all(
                    r["passes"] for r in changes if r["reference"] in ACTIONS
                )
                decision.append(
                    {
                        **meta,
                        "primary": part == "all"
                        and rule == PRIMARY
                        and unit == "drugs",
                        "enough": n >= 30,
                        "ordering": ok,
                        "credit_cellgemma": ok and all(r["passes"] for r in changes),
                    }
                )
    return {
        "scores": pd.DataFrame(methods),
        "gains": pd.DataFrame(diffs),
        "decision": pd.DataFrame(decision),
    }


def run(d, check):
    x = frozen(d)
    data, plates = observed(d)
    t = pairs(x, data, plates)
    results = score(d, t)
    for name, z in dict(observed=data, pairs=t, **results).items():
        publish(OUT / d / (name + ".csv"), z, check)
    print(d, len(t) // 2, len(data), data.pass_direct.sum(), data.pass_generated.sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("d", choices=PINS)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.d, a.check)
