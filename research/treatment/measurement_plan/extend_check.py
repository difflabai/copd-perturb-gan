"""Evaluate the locked lower and broader refits on the same historical results."""

import argparse
import json
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

from audit import read_plates
from common import PINS, SEEDS, load, publish, same, source
from coverage_check import ci, corr
from coverage_scores import OUTCOME, PENDING
from extend_inputs import ALL, LOW, OUT
from extend_rank import BATCHES, MAIN, OLD, PRIOR, REG, SIZES, hashes, rank, register
from gemma_check import growth_check, qualifies
from gemma_inputs import LEVEL, SINGLE
from gemma_rank import ABLATE, BASE, GEM, KEYS, METHODS

ERROR = [*BASE[2:], GEM]
TARGET = [
    "minimum",
    "pass_direct",
    "pass_generated",
    "free_peak",
    "nearby_warning",
    "missing_growth",
    "below_peak_clear",
    "exact_clear",
]
FULL = "all"
UNSEEN = "earlier amount absent"
EXACT = "earlier amount exact"
NEW = "amount restored"


def freeze(d):
    f = OUT / d
    if hashes(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("Scores changed")
    inputs = [
        load(PRIOR / d / "predictions.csv"),
        *(load(f / a / "predictions.csv") for a in (LOW, ALL)),
    ]
    t, h = rank(d, inputs)
    publish(f / "ranks.csv", t, True)
    publish(f / "choices.csv", h, True)
    register(d, h, True)
    return t, h, inputs


def supported(d, records):
    tab = load(OUT / d / "training_support.csv")
    for stage, grp in tab.groupby("training"):
        train = load((PRIOR / d if stage == OLD else OUT / d / stage) / "features.csv")
        n = train[train.fold.ge(0)].groupby("pert_dose").family.nunique()
        if not np.array_equal(
            grp.pert_dose.map(n).fillna(0), grp.same_families
        ) or not grp.pert_dose.between(n.index.min(), n.index.max()).equals(grp.within):
            raise ValueError("Wrong support")
        if set(grp.family) & set(train[train.fold.ge(0)].family):
            raise ValueError("Test family leaked")
    all_rows = []
    for group, x in records.groupby("comparison", sort=False):
        keys = x[x.training.eq(OLD)][KEYS].copy()
        for stage in BATCHES:
            if group == MAIN:
                f = tab[
                    (tab.training == stage) & tab.comparison.isin([OUTCOME, SINGLE])
                ]
                selected = x[x.training.eq(OLD)][LEVEL]
                f = f.merge(selected, on=LEVEL, validate="1:1")
            else:
                f = tab[(tab.training == stage) & tab.comparison.eq(group)]
            t = f.groupby("key").agg(
                n=("pert_dose", "size"),
                m=("same_families", "min"),
                inside=("within", "all"),
            )
            if (
                len(t) != len(keys)
                or not t.n.eq(1 if group in (MAIN, SINGLE) else 2).all()
            ):
                raise ValueError("Wrong support panel")
            keys[stage + "_families"] = keys.key.map(t.m)
            keys[stage + "_within"] = keys.key.map(t.inside)
        if (
            keys.isna().any().any()
            or (keys.previous_families > keys.lower_families).any()
            or (keys.lower_families > keys.matched_families).any()
        ):
            raise ValueError("Lost a training example")
        all_rows.append(x.merge(keys, on=KEYS, validate="m:1"))
    return pd.concat(all_rows, ignore_index=True)


def measured(d, records, root):
    # Match older historical results directly. For the lower-only question, reconstruct
    # the exact single concentration and retain the earlier independent plate rule.
    old = []
    for group, key, side in [
        (SINGLE, "one", ["pert_dose"]),
        (OUTCOME, "pairs", ["low", "high"]),
    ]:
        v = load(PRIOR / d / (key + ".csv"))
        a = records[records.comparison.eq(group)]
        fields = [*KEYS, *side, "disease"]
        u = a.merge(v[fields + TARGET], on=fields, validate="m:1")
        if len(u) != len(a) or len(v) * 3 != len(u) or u[TARGET].isna().any().any():
            raise ValueError("Wrong adjudications")
        old.append(u)
    if SIZES[d]:
        with patch.dict(sys.modules):
            sys.modules.pop("audit", None)
            import growth_audit
        gp = growth_audit.gp
        if gp.SITE != d:
            raise ValueError("Wrong growth panel")
        _, growth = gp.load()
        cut, levels, _ = read_plates(root)
        primary = records[records.comparison.eq(MAIN)]
        ask = primary[primary.training.eq(OLD)]
        assigned = load(root / "matched_cells/cohort.csv").set_index("key")
        hits = []
        for row in ask.itertuples():
            z = levels[row.key, row.pert_dose]
            direct = min(z["first"], z["later_direct"])
            gen = min(z["first_pg"], z["later_separate"])
            peak = assigned.at[row.key, "free_peak"]
            if (
                z["plates"] < 2
                or not np.isfinite([direct, gen, peak]).all()
                or peak < row.pert_dose
            ):
                raise ValueError("Unavailable outcome")
            hits.append(
                dict(
                    key=row.key,
                    pert_dose=row.pert_dose,
                    first=z["first"],
                    remaining=z["later_direct"],
                    plates=z["plates"],
                    minimum=direct,
                    pass_direct=direct > cut.direct,
                    generated=gen,
                    pass_generated=gen > cut.separate,
                    cutoff=cut.direct,
                    generated_cutoff=cut.separate,
                    free_peak=peak,
                    **growth_check(gp, growth[row.key], row.pert_dose, peak),
                )
            )
        answers = pd.DataFrame(hits)
        b = primary.merge(answers, on=LEVEL, validate="m:1")
        if len(b) != 3 * SIZES[d] or b[TARGET].isna().any().any():
            raise ValueError("Lost lower cases")
        old.append(b)
    t = pd.concat(old, ignore_index=True)
    if (
        t.duplicated(["comparison", "key", "training"]).any()
        or not np.isfinite(t[METHODS]).all().all()
    ):
        raise ValueError("Invalid measured comparison")
    return t


def flags(row):
    # An ordering gain alone cannot justify switching search methods.
    row["ordering"] = bool(
        row["families"] >= 30 and row["delta"] >= 0.05 and row["lo"] > 0
    )
    row["gain"] = qualifies(row)
    return row


def pairs_to_compare():
    for s in (LOW, ALL):
        for m in METHODS:
            yield (s, m), (OLD, m)
        for m, ab in zip(SEEDS, ABLATE, strict=True):
            for ref in [*BASE, GEM, ab]:
                yield (s, m), (s, ref)


def evaluate(d, z, group, subset):
    from evaluate import family_draws

    if z.empty:
        return [], []
    panels = [
        z[z.training.eq(s)].sort_values("key", ignore_index=True) for s in BATCHES
    ]
    t = panels[0]
    if any(
        not t[["key", "family", *TARGET]].equals(p[["key", "family", *TARGET]])
        for p in panels
    ):
        raise ValueError("Changed outcomes")
    labels = [(tag, m) for tag in BATCHES for m in METHODS]
    x = np.column_stack([p[METHODS].to_numpy() for p in panels])
    y = t.minimum.to_numpy()
    n = t.family.nunique()
    rows = family_draws(t.family.to_numpy())
    rho = corr(x, y)
    mae = np.abs(x - y[:, None])
    if n >= 2:
        boot = np.stack([corr(x[r], y[r]) for r in rows])
        error = np.stack([mae[r].mean(axis=0) for r in rows])
    else:
        boot = np.full((1, len(labels)), np.nan)
        error = boot
    top = np.argsort(-x, axis=0, kind="stable")[:10].T
    meta = {
        "disease": d,
        "comparison": group,
        "subset": subset,
        "drugs": len(t),
        "families": n,
        "places": min(10, len(t)),
        "hits": int(t.pass_direct.sum()),
    }
    scores = []
    diffs = []
    for i, (stage, method) in enumerate(labels):
        a = t.iloc[top[i]]
        hit = a[a.pass_direct]
        lo, hi, count = ci(boot[:, i])
        scores.append(
            {
                **meta,
                "training": stage,
                "method": method,
                "found": int(a.pass_direct.sum()),
                "found_families": hit.family.nunique(),
                "generated_found": a.pass_generated.sum(),
                "warnings": a.nearby_warning.sum(),
                "unknown_growth": a.missing_growth.sum(),
                "below_peak_clear": a.below_peak_clear.sum(),
                "exact_clear": a.exact_clear.sum(),
                "unresolved": 0,
                "rho": rho[i],
                "lo": lo,
                "hi": hi,
                "draws": count,
                "mae": mae[:, i].mean() if method in ERROR else np.nan,
            }
        )
    for left, right in pairs_to_compare():
        j, k = labels.index(left), labels.index(right)
        a, b = t.iloc[top[j]], t.iloc[top[k]]
        lo, hi, count = ci(boot[:, j] - boot[:, k])
        extra = a[a.pass_direct & ~a.key.isin(b.key)]
        same_slots = len(set(a.key) & set(b.key))
        item = {
            **meta,
            "training": left[0],
            "method": left[1],
            "reference_training": right[0],
            "reference": right[1],
            "delta": rho[j] - rho[k],
            "lo": lo,
            "hi": hi,
            "draws": count,
            "overlap": same_slots,
            "extra": a.pass_direct.sum() - b.pass_direct.sum(),
            "new_families": extra.family.nunique(),
            "extra_warnings": a.nearby_warning.sum() - b.nearby_warning.sum(),
            "extra_missing": a.missing_growth.sum() - b.missing_growth.sum(),
        }
        if left[1] in ERROR and right[1] in ERROR:
            l, h, m = ci(error[:, j] - error[:, k])
            item.update(
                mae_delta=mae[:, j].mean() - mae[:, k].mean(),
                mae_lo=l,
                mae_hi=h,
                mae_draws=m,
            )
        diffs.append(flags(item))
    return scores, diffs


def gene_results(g, available):
    # Recompute lower-level outcomes for every original test amount, independent
    # of whether a drug contributed its lowest concentration to the primary test.
    cut, levels = available
    hits = []
    for row in g.itertuples():
        q = levels[row.key, row.pert_dose]
        y = min(q["first"], q["later_direct"])
        generated = min(q["first_pg"], q["later_separate"])
        if q["plates"] < 2 or not np.isfinite([y, generated]).all():
            raise ValueError("No independent repeat")
        hits.append(
            {
                "minimum": y,
                "pass_direct": y > cut.direct,
                "pass_generated": generated > cut.separate,
            }
        )
    return pd.concat([g.reset_index(drop=True), pd.DataFrame(hits)], axis=1)


def check_amounts(d, results, root):
    cut, levels, _ = read_plates(root)
    f = load(OUT / d / "training_support.csv")
    orig = f[(f.training == OLD) & f.comparison.isin([SINGLE, OUTCOME])]
    fields = ["comparison", "key", "family", "pert_dose", "name"]
    prior = orig[fields + ["same_families", "within", "minimum", "maximum"]].rename(
        columns={
            "same_families": "prior_examples",
            "within": "prior_range",
            "minimum": "old_min",
            "maximum": "old_max",
        }
    )
    observed = []
    for s, p in zip(BATCHES, results, strict=True):
        a = p[p.comparison.isin([SINGLE, OUTCOME])].copy()
        z = a.merge(prior, on=fields, validate="1:1")
        if len(z) != len(prior) or z.duplicated(LEVEL).any():
            raise ValueError("Changed amount table")
        observed.append(gene_results(z, (cut, levels)).assign(training=s, disease=d))
    scores = []
    t = pd.concat(observed, ignore_index=True)
    for concentration, cell in t.groupby("pert_dose"):
        for stage, v in cell.groupby("training"):
            v = v.sort_values("key")
            if not v.key.is_unique:
                raise ValueError("Duplicate dose result")
            y = v.minimum.to_numpy()
            x = v[METHODS].to_numpy()
            true = v.pass_direct.to_numpy()
            rank = corr(x, y)
            best = np.argsort(-x, axis=0, kind="stable")[:10].T
            for i, m in enumerate(METHODS):
                scores.append(
                    {
                        "disease": d,
                        "training": stage,
                        "pert_dose": concentration,
                        "drugs": len(v),
                        "families": v.family.nunique(),
                        "prior_examples": v.prior_examples.iloc[0],
                        "prior_range": v.prior_range.iloc[0],
                        "lower": concentration < v.old_min.iloc[0],
                        "method": m,
                        "places": min(10, len(v)),
                        "hits": true.sum(),
                        "found": true[best[i]].sum(),
                        "rho": rank[i],
                        "mae": np.abs(x[:, i] - y).mean() if m in ERROR else np.nan,
                    }
                )
    return t, pd.DataFrame(scores)


def decision(d, g):
    if not SIZES[d]:
        return {
            "enough": False,
            "order": False,
            "promote": False,
            "credit_CellGemma": False,
        }
    q = g[
        g.subset.eq(FULL)
        & g.comparison.eq(MAIN)
        & g.training.eq(LOW)
        & g.method.isin(SEEDS)
    ]
    original = q[q.reference_training.eq(OLD)]
    vs = q[q.reference_training.eq(LOW)]
    base = vs[vs.reference.isin(BASE)]
    mask = vs[vs.reference.isin(ABLATE)]
    if len(original) != 2 or len(base) != 10 or len(mask) != 2:
        raise ValueError("Missing comparator")
    order = bool(original.ordering.all())
    promote = bool(order and original.gain.all() and base.gain.all())
    return {
        "enough": bool(original.families.ge(30).all()),
        "order": order,
        "promote": promote,
        "credit_CellGemma": bool(promote and mask.gain.all()),
    }


def unsettled(d, t):
    unknown = load(PRIOR / d / "pending.csv")
    r = t[t.comparison.eq(PENDING)]
    keys = [*KEYS, "low", "high"]
    x = r.merge(
        unknown[
            keys
            + [
                "direct_open",
                "warning",
                "under_peak",
                "low_plates",
                "high_plates",
                "new",
                "free_peak",
            ]
        ],
        on=keys,
        validate="m:1",
    )
    if len(x) != len(r) or len(x) != len(unknown) * 3 or x.new.le(0).any():
        raise ValueError("Missing pair or misreported slots")
    counts = []
    for s, v in x.groupby("training"):
        for m in METHODS:
            a = v.nsmallest(10, "Rank " + m)
            old = x[x.training.eq(OLD)].nsmallest(10, "Rank " + m)
            counts.append(
                {
                    "disease": d,
                    "training": s,
                    "method": m,
                    "places": len(a),
                    "unresolved": len(a),
                    "known_repeats": 0,
                    "possible_if_retained": a.direct_open.sum(),
                    "warnings": a.warning.sum(),
                    "growth_fits": a.under_peak.sum(),
                    "exact_low_and_high": a[s + "_families"].gt(0).sum(),
                    "outside_training": (~a[s + "_within"]).sum(),
                    "overlap_with_original": len(set(a.key) & set(old.key)),
                }
            )
    return x, pd.DataFrame(counts)


def run(d, check):
    root, _ = source(d)
    t, _picks, inputs = freeze(d)
    t = supported(d, t)
    observed = measured(d, t, root)
    every, by_amount = check_amounts(d, inputs, root)
    scores = []
    gains = []
    for tag, x in observed.groupby("comparison"):
        subsets = [(FULL, x)]
        if tag != MAIN:
            subsets.extend(
                [
                    (UNSEEN, x[x.previous_families.eq(0)]),
                    (EXACT, x[x.previous_families.gt(0)]),
                    (NEW, x[x.previous_families.eq(0) & x.matched_families.gt(0)]),
                ]
            )
        else:
            a = (
                every[every.pert_dose.lt(every.old_min)]
                .sort_values(LEVEL)
                .drop_duplicates(["key", "training"])
            )
            z = x.merge(
                a,
                on=[
                    "key",
                    "family",
                    "name",
                    "pert_dose",
                    "training",
                    "minimum",
                    "pass_direct",
                    "pass_generated",
                ],
                validate="1:1",
            )
            if len(z) != len(x):
                raise ValueError("Did not select the lowest amount")
        for label, frame in subsets:
            a, b = evaluate(d, frame, tag, label)
            scores.extend(a)
            gains.extend(b)
    q = observed[observed.comparison.eq(MAIN) & observed.training.eq(OLD)]
    if SIZES[d]:
        publish(
            root.parent / "rounds" / REG / "outcomes.csv",
            pd.DataFrame(
                {"id": q.key, "outcome": np.where(q.pass_direct, "pass", "fail")}
            ),
            check,
        )
    pending, missing = unsettled(d, t)
    g = pd.DataFrame(gains)
    h = pd.DataFrame(scores)
    previous = load(PRIOR / d / "scores.csv")
    for tag in [SINGLE, OUTCOME]:
        cols = [
            "method",
            "found",
            "hits",
            "places",
            "warnings",
            "unknown_growth",
            "rho",
        ]
        s = previous[
            (previous.subset == FULL)
            & previous.comparison.eq(tag)
            & previous.method.isin(METHODS)
        ][cols]
        new = h[h.training.eq(OLD) & h.subset.eq(FULL) & h.comparison.eq(tag)][cols]
        if len(new) != len(s) or len(s) != len(METHODS):
            raise ValueError("Original setup")
        same(
            s.set_index("method").sort_index().values,
            new.set_index("method").sort_index().values,
        )
    for label, x in [
        ("observed", observed),
        ("amounts", every),
        ("by_amount", by_amount),
        ("pending", pending),
        ("pending_counts", missing),
        ("scores", h),
        ("gains", g),
    ]:
        publish(OUT / d / (label + ".csv"), x, check)
    verdict = decision(d, g)
    publish(OUT / d / "decision.json", verdict, check)
    print(d, len(q), int(q.pass_direct.sum()), verdict)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    run(args.disease, args.check)
