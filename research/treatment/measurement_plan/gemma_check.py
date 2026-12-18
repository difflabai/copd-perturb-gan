"""Join locked comparisons to their original outcomes. Keep one and two concentrations apart."""

import argparse
import json
import sys
from itertools import combinations
from unittest.mock import patch

import numpy as np
import pandas as pd

from audit import match, read_plates
from common import HERE, MISSING, PINS, SEEDS, load, publish, same, source
from coverage_check import ci, corr
from coverage_scores import OUTCOME, PENDING
from gemma_inputs import DEV, OUT, ROUND, SINGLE, SIZE
from gemma_rank import ABLATE, BASE, BEFORE, GEM, METHODS, hashes, rank, register

RANGE = "within training range"
ENOUGH = "at least three lines"
SAME = "same amount in training"
CHALLENGERS = [*SEEDS, GEM]


def frozen(d):
    f = OUT / d
    if hashes(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("Inputs or scores changed")
    records, picks = rank(d, load(f / "predictions.csv"))
    for name, x in [("ranks", records), ("choices", picks)]:
        publish(f / (name + ".csv"), x, True)
    register(d, picks, True)
    return records, picks


def fit_range(d, t):
    x = load(OUT / d / "roster.csv")
    train = x.loc[x.comparison.eq(DEV), "pert_dose"]
    x[RANGE] = x.pert_dose.between(train.min(), train.max())
    x[SAME] = x.pert_dose.isin(train)
    labels = x.groupby(["comparison", "key"])[[RANGE, SAME]].all()
    r = t.join(labels, on=["comparison", "key"], how="left", validate="1:1")
    if r[[RANGE, SAME]].isna().any().any():
        raise ValueError("Missing training range")
    return r


def growth_check(gp, samples, amount, peak):
    # Preserve all adverse readings within twofold. A single amount only needs one match.
    near = [
        q
        for name in (*gp.SCREENS, gp.PRISM, gp.OLD)
        for q in samples[name]
        if gp.ratio(amount, q["dose"]) <= 2 and gp.observed(q) != gp.MISSING_LEVEL
    ]
    flags = gp.conflicts(samples, amount)
    ok = [q for q in near if gp.observed(q) == gp.KEPT]
    return {
        "nearby_warning": bool(flags),
        "missing_growth": not near,
        "below_peak_clear": bool(not flags and any(q["upper"] <= peak for q in ok)),
        "exact_clear": bool(not flags and any(q["dose"] == amount for q in ok)),
        "warning_sources": " | ".join(sorted({q["screen"] for q in flags})),
    }


def single(d, t, cut, available, gp, growth):
    design = load(OUT / "design.csv")
    rec = t[t.comparison.eq(SINGLE)].merge(
        design[design.disease.eq(d)].rename(columns={"plates": "designed_plates"}),
        on=["name", "key", "family", "n", "pert_dose"],
        validate="1:1",
    )
    reuse = load(HERE / d / "reuse.csv").set_index("key")
    fixed = t[t.comparison.eq(PENDING)].set_index("key")
    seen = []
    for r in rec.itertuples():
        q = available[r.key, r.pert_dose]
        if (
            q["plates"] < 2
            or q["plates"] != r.designed_plates
            or r.pert_dose > r.free_peak
        ):
            raise ValueError("Missing repeats")
        y = min(q["first"], q["later_direct"])
        z = min(q["first_pg"], q["later_separate"])
        if not np.isfinite([y, z]).all():
            raise ValueError("Invalid target")
        repeat = y > cut.direct
        pg = z > cut.separate
        one = r.lab == MISSING
        saved = (
            one and r.key in reuse.index and bool(reuse.loc[r.key, "already_missed"])
        )
        had = r.key in fixed.index
        chosen = bool(had and r.pert_dose in set(fixed.loc[r.key, ["low", "high"]]))
        covered = (
            one
            and r.key in reuse.index
            and r.pert_dose
            in set(reuse.loc[r.key, ["retained_lower_uM", "retained_upper_uM"]])
        )
        seen.append(
            {
                "plates": q["plates"],
                "first": q["first"],
                "remaining": q["later_direct"],
                "minimum": y,
                "cutoff": cut.direct,
                "pass_direct": repeat,
                "generated": z,
                "generated_cutoff": cut.separate,
                "pass_generated": pg,
                "first_positive": q["first"] > cut.direct,
                "later_positive": q["later_direct"] > cut.direct,
                "all_plates_miss": bool(q["all_miss"]),
                "original_gap": one,
                "already_missed": saved,
                "in_retained_plan": covered,
                "pending_pair": had,
                "same_pending_level": chosen,
                **growth_check(gp, growth[r.key], r.pert_dose, r.free_peak),
            }
        )
    out = pd.concat([rec.reset_index(drop=True), pd.DataFrame(seen)], axis=1)
    if (
        len(out) != SIZE[d]
        or not out.key.is_unique
        or out.pass_direct.ne(out.first_positive & out.later_positive).any()
    ):
        raise ValueError("Wrong single concentration")
    return out


def paired(d, t, cut, available, growth):
    a = load(HERE / "coverage" / d / "observed.csv")
    m = ["key", "family", "n", "low", "high", "name", "comparison"]
    obs = a[a.comparison.eq(OUTCOME)][
        m
        + [
            "minimum",
            "pass_direct",
            "pass_generated",
            "free_peak",
            "nearby_warning",
            "both",
        ]
    ]
    b = t[t.comparison.eq(OUTCOME)].merge(obs, on=m, validate="1:1")
    targets = []
    if len(b) != len(obs) or len(b) != t.comparison.eq(OUTCOME).sum():
        raise ValueError("Different pairs")
    for r in b.itertuples():
        q = [available[r.key, k] for k in (r.low, r.high)]
        direct = min(h[k] for h in q for k in ["first", "later_direct"])
        gen = min(h[k] for h in q for k in ["first_pg", "later_separate"])
        same(direct, r.minimum)
        g, _ = match(growth[r.key], r.low, r.high, r.free_peak)
        if (
            min(h["plates"] for h in q) < 2
            or not np.isfinite([direct, gen]).all()
            or (direct > cut.direct, gen > cut.separate, g["warning"])
            != (r.pass_direct, r.pass_generated, r.nearby_warning)
        ):
            raise ValueError("Previous measurement changed")
        targets.append(
            {
                "missing_growth": not g["distinct_screens"],
                "below_peak_clear": g["under_peak"],
                "exact_clear": g["exact_growth"],
            }
        )
    return pd.concat([b, pd.DataFrame(targets)], axis=1).assign(disease=d)


def unknown(d, t):
    old = load(HERE / d / "options.csv").query("primary")
    new = load(HERE / "coverage" / d / "gaps.csv")
    join = ["key", "name", "low", "high"]
    info = [
        "direct_open",
        "warning",
        "under_peak",
        "low_plates",
        "high_plates",
        "new",
        "free_peak",
    ]
    results = pd.concat([a[join + info] for a in [old, new]], ignore_index=True)
    p = t[t.comparison.eq(PENDING)].merge(results, on=join, validate="1:1")
    if (
        len(p) != len(results)
        or len(p) != t.comparison.eq(PENDING).sum()
        or p.new.le(0).any()
    ):
        raise ValueError("Lost unresolved tests")
    return p.assign(disease=d)


def evaluate(d, t, group, tag):
    from evaluate import family_draws

    methods = METHODS + (BEFORE if group == OUTCOME else [])
    t = t.sort_values("key", ignore_index=True)
    x = t[methods].to_numpy()
    y = t.minimum.to_numpy()
    n = t.family.nunique()
    if t.empty:
        return [], [], []
    idx = np.argsort(-x, axis=0, kind="stable")[:10].T
    sets = {m: set(t.key.iloc[items]) for m, items in zip(methods, idx, strict=True)}
    base = {"disease": d, "comparison": group, "subset": tag}
    shared = [
        {
            **base,
            "first": a,
            "second": b,
            "overlap": len(sets[a] & sets[b]),
            "different": len(sets[a] ^ sets[b]),
        }
        for a, b in combinations(methods, 2)
    ]
    rho = corr(x, y)
    boot = np.stack(
        [corr(x[rows], y[rows]) for rows in family_draws(t.family.to_numpy())]
    )
    scores = []
    differences = []
    for j, (m, ii) in enumerate(zip(methods, idx, strict=True)):
        w = t.iloc[ii]
        hit = w[w.pass_direct]
        lo, hi, count = ci(boot[:, j])
        scores.append(
            {
                **base,
                "method": m,
                "drugs": len(t),
                "families": n,
                "places": len(w),
                "hits": t.pass_direct.sum(),
                "found": len(hit),
                "found_families": hit.family.nunique(),
                "unresolved": 0,
                "generated_hits": w.pass_generated.sum(),
                "warnings": w.nearby_warning.sum(),
                "unknown_growth": w.missing_growth.sum(),
                "below_peak_clear": w.below_peak_clear.sum(),
                "exact_clear": w.exact_clear.sum(),
                "rho": rho[j],
                "lo": lo,
                "hi": hi,
                "draws": count,
            }
        )
        if m not in CHALLENGERS:
            continue
        refs = BASE.copy()
        if m in SEEDS:
            refs.append(ABLATE[SEEDS.index(m)])
            if group == OUTCOME:
                refs.append(BEFORE[SEEDS.index(m)])
        for ref in refs:
            k = methods.index(ref)
            u = t.iloc[idx[k]]
            l, h, num = ci(boot[:, j] - boot[:, k])
            diff = hit[~hit.key.isin(u.key)]
            row = {
                **base,
                "method": m,
                "reference": ref,
                "delta": rho[j] - rho[k],
                "lo": l,
                "hi": h,
                "draws": num,
                "extra": len(hit) - u.pass_direct.sum(),
                "new_families": diff.family.nunique(),
                "extra_warnings": w.nearby_warning.sum() - u.nearby_warning.sum(),
                "extra_missing": w.missing_growth.sum() - u.missing_growth.sum(),
                "families": n,
            }
            row["clears"] = qualifies(row)
            differences.append(row)
    return scores, differences, shared


def qualifies(r):
    return bool(
        r["families"] >= 30
        and r["extra"] >= 2
        and r["new_families"] >= 2
        and r["extra_warnings"] <= 0
        and r["extra_missing"] <= 0
        and r["lo"] > 0
    )


def decision(diffs):
    x = diffs[diffs.subset.eq("all") & diffs.comparison.eq(SINGLE)]

    def test(methods, refs):
        g = x[x.method.isin(methods) & x.reference.isin(refs)]
        if len(g) != len(methods) * len(refs):
            raise ValueError("Missing reference comparison")
        return bool(g.clears.all())

    a = test(SEEDS, BASE)
    return {
        "advance": a,
        "credit_added_network": a
        and all(test([s], [m]) for s, m in zip(SEEDS, ABLATE, strict=True)),
        "replace_references": test([GEM], BASE),
    }


def pending(d, p):
    audit = []
    for name in METHODS + BEFORE:
        keep = p[p["Rank " + name].le(10)]
        audit.append(
            {
                "disease": d,
                "method": name,
                "places": len(keep),
                "unresolved": len(keep),
                "known_repeats": 0,
                "possible_if_retained": keep.direct_open.sum(),
                "warnings": keep.warning.sum(),
                "qualifying_growth": keep.under_peak.sum(),
                "outside_training": (~keep[RANGE]).sum(),
            }
        )
    return pd.DataFrame(audit)


def check_results(d, check):
    root, _ = source(d)
    t, picks = frozen(d)
    t = fit_range(d, t)
    with patch.dict(sys.modules):
        sys.modules.pop("audit", None)
        import growth_audit
    sys.modules["growth_audit"] = growth_audit
    gp = growth_audit.gp
    if gp.SITE != d:
        raise ValueError("Growth panel")
    _, growth = gp.load()
    cut, measurements, _ = read_plates(root)
    one = single(d, t, cut, measurements, gp, growth)
    pairs = paired(d, t, cut, measurements, growth)
    p = unknown(d, t)
    f = OUT / d
    scores = []
    diff = []
    shared = []
    for tag, data in [(SINGLE, one), (OUTCOME, pairs), (PENDING, p)]:
        methods = METHODS + ([] if tag == SINGLE else BEFORE)
        for m in methods:
            wanted = picks[picks.comparison.eq(tag) & picks.model.eq(m)]
            if (
                data.sort_values([m, "key"], ascending=[False, True])
                .head(10)
                .key.tolist()
                != wanted.key.tolist()
            ):
                raise ValueError("Selection drift")
        if tag == PENDING:
            continue
        for label, x in [
            ("all", data),
            (ENOUGH, data[data.n.ge(3)]),
            (RANGE, data[data[RANGE]]),
        ]:
            a, b, c = evaluate(d, x, tag, label)
            scores.extend(a)
            diff.extend(b)
            shared.extend(c)
    publish(
        root.parent / "rounds" / ROUND / "outcomes.csv",
        pd.DataFrame(
            {"id": one.key, "outcome": np.where(one.pass_direct, "pass", "fail")}
        ),
        check,
    )
    for key, value in [
        ("one", one),
        ("pairs", pairs),
        ("pending", p),
        ("pending_counts", pending(d, p)),
        ("scores", pd.DataFrame(scores)),
        ("gains", pd.DataFrame(diff)),
        ("overlap", pd.DataFrame(shared)),
    ]:
        publish(f / (key + ".csv"), value, check)
    verdict = decision(pd.DataFrame(diff))
    publish(f / "decision.json", verdict, check)
    print(
        d,
        len(one),
        one.pass_direct.sum(),
        len(pairs),
        pairs.pass_direct.sum(),
        len(p),
        verdict,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    check_results(args.disease, args.check)
