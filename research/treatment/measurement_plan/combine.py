"""One row per prior decision. Every cross-project join checks the chemical identity."""

import argparse

import numpy as np
import pandas as pd

from common import (
    BUDGET,
    HEAD,
    HERE,
    KEYS,
    LABELS,
    MISSING,
    MODELS,
    PINS,
    REPO,
    SEEDS,
    fingerprint,
    keymerge,
    load,
    publish,
    same,
    scope,
)

HOLD = ["Verify exposure", "Check drug identity"]
FILES = {
    "copd": ["second_donor/" + x + ".csv" for x in ["compounds", "identity", "paired"]],
    "osteo": ["formation_library/outcomes.csv"],
    "alz": ["wider_tests/outcomes.csv", "wider_tests/first_calls.csv"],
}
BASIC = [
    "paired_levels/all_drugs.csv",
    "growth_transfer/families.csv",
    "free_drug/gaps.csv",
    "parent_levels/current.csv",
    "equal_repeats/medicines.csv",
    "active_parent/plans.csv",
    "what_changes/gaps.csv",
]


def corroborate(d):
    """Read separate experimental results. Unreported shortlist rows have no binary lab outcome."""
    base = scope(d)
    names = FILES[d]
    a = load(base / names[0])
    a = a[a["usable_listing" if d == "alz" else "verified"]].copy()
    if d == "copd":
        i = load(base / names[1])
        i = i[i.used][["key", "name"]].rename(columns={"name": "entry"})
        b = load(base / names[2])
        t = a.merge(i, on="key", validate="1:1").merge(b, on="entry", validate="1:1")
        t["separate"] = np.select(
            [t.both, t.either_low],
            ["High airway growth in both donors", "Low growth in at least one donor"],
            default="No high growth in both donors",
        )
        t["later"] = np.select(
            [t.repurchase_increased_growth.eq(1), t.repurchase_increased_growth.eq(0)],
            [
                "Growth repeated with fresh material",
                "Growth did not repeat with fresh material",
            ],
            default="No fresh result",
        )
        t["result_known"] = True
        t["observed_signal"] = t.both
        t["test_level"] = t.um
    elif d == "osteo":
        t = a.copy()
        t["separate"] = np.where(
            t.reported,
            "On the published bone shortlist",
            "Outside the shortlist. Individual result unknown",
        )
        t["later"] = "Individual formation result unavailable"
        t["result_known"] = t.reported
        t["observed_signal"] = t.reported.where(t.reported)
        t["test_level"] = 10
    else:
        y = load(base / names[1])
        t = a.merge(
            y[y.direction.eq("A first")][["key", "later", "both"]],
            on="key",
            validate="1:1",
        )
        if not t.both.eq(t.hit).all():
            raise ValueError("Neuron result changed")
        t["separate"] = np.where(
            t.hit,
            "Tau and energy criteria met twice",
            "Tau and energy criteria did not hold twice",
        )
        t["later"] = np.select(
            [t.later.eq(1), t.later.eq(0)],
            ["Later neuron check met", "Later neuron check missed"],
            default="No later result",
        )
        t["result_known"] = True
        t["observed_signal"] = t.hit
        t["test_level"] = t.screen_um
    if (
        len(t) != len(a)
        or not t.external_id.is_unique
        or t.key.isna().any()
        or t.external_id.isna().any()
    ):
        raise ValueError("Ambiguous match")
    return t[
        [
            "external_id",
            "key",
            "separate",
            "later",
            "result_known",
            "observed_signal",
            "test_level",
        ]
    ].rename(columns={"key": "inchikey", "external_id": "key"})


def per_project(a, d):
    root = scope(d)
    measures = load(root / BASIC[0])
    f = load(root / BASIC[1]).set_index("key")
    free = load(root / BASIC[2])
    limits = load(root / BASIC[3])
    cost = load(root / BASIC[4]).rename(columns={"Drug ID": "key"})
    plans = load(root / BASIC[5])
    old = load(root / BASIC[6])
    s = a[a.disease.eq(d)].copy()
    t = keymerge(measures, s, ["key", "name"])
    if (
        not t.decision.eq(t.lab).all()
        or not t.planned.eq(t.support.notna()).all()
        or not t.changes_list.eq(t.affected_lists.notna()).all()
    ):
        raise ValueError("Original decision drift")
    if (
        not t.lines.gt(0).equals(t.high.notna())
        or (t.lab.eq(MISSING) & t.high.notna()).any()
    ):
        raise ValueError("No new complete gap expected")
    t["inchikey"] = t.key.map(f.inchikey)
    if not t.inchikey.str.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]").all():
        raise ValueError("Missing structure")
    e = keymerge(t[["key", "decision", "minimum", "missing"]], cost, "key")
    if (
        not e["Original decision"].eq(e.decision).all()
        or not e["Technical coverage"].eq(e.missing).all()
    ):
        raise ValueError("Cost basis")
    same(e.minimum, e["Additional plate readings at minimum"])
    original = keymerge(t[["key", "decision", "free_peak"]], limits, "key")
    same(
        original.free_peak,
        original.free_peak_min_uM.where(original.free_peak_min_uM.gt(0)),
    )
    if not original.decision.eq(original.result).all():
        raise ValueError("Reference mismatch")
    keymerge(
        t[t.support.notna()][["key", "plan_low", "plan_high"]],
        plans[plans.kept].rename(
            columns={"new_low": "plan_low", "new_high": "plan_high"}
        )[["key", "plan_low", "plan_high"]],
        ["key", "plan_low", "plan_high"],
    )
    t = t.merge(
        plans[["key", "assessment", "after", "min_free"]],
        on="key",
        how="left",
        validate="1:1",
    )
    t = t.merge(
        limits[["key", "reference", "free_peak_max_uM", "reason"]],
        on="key",
        how="left",
        validate="1:1",
    )
    if not free.wells_direct_passes.isin(["No estimate", "None"]).all():
        raise ValueError("Earlier free-level possibilities have changed")
    if set(free.key) != set(t[t.missing.eq(HOLD[0])].key):
        raise ValueError("Exposure hold missing")
    t = t.merge(
        free[
            [
                "key",
                "wells_pairs",
                "wells_repeated",
                "limit_source",
                "floor_readings",
                "profile_pairs",
            ]
        ],
        on="key",
        how="left",
        validate="1:1",
    )
    t = t.merge(
        old[["key", "condition", "earliest_pair", "earliest_gene", "earliest_clear"]],
        on="key",
        how="left",
        validate="1:1",
    )
    v = corroborate(d)
    q = t.merge(v, on=["key", "inchikey"], how="left", validate="1:1")
    if q.separate.notna().sum() != len(v):
        raise ValueError("Wrong parent or study")
    q["within_estimate"] = (q.test_level <= q.free_peak).where(
        q.free_peak.notna() & q.test_level.notna()
    )
    return q


def concatenate(name):
    return pd.concat(
        [load(HERE / d / (name + ".csv")) for d in PINS], ignore_index=True
    )


def combinations(threads, check):
    rows = []
    for (k, identity, name, kind), g in threads[threads.missing.isin(HOLD)].groupby(
        ["key", "inchikey", "name", "missing"]
    ):
        ids = g[g.wells_pairs.gt(0)]
        r = g[g.wells_repeated.gt(0)]
        if kind == HOLD[1]:
            work = "Verify each lab and product form before interpreting results"
        elif not len(ids):
            work = "Cannot complete any pair with a blood review alone"
        elif len(ids) > 1:
            work = "One review could inform more than one lab comparison"
        else:
            work = "One possible lab comparison"
        rows.append(
            {
                "key": k,
                "inchikey": identity,
                "name": name,
                "reason": kind,
                "projects": " | ".join(sorted(g.disease)),
                "n": len(g),
                "possible": " | ".join(sorted(ids.disease)),
                "possible_count": len(ids) if kind == HOLD[0] else None,
                "repeated": " | ".join(sorted(r.disease)),
                "repeated_count": len(r) if kind == HOLD[0] else None,
                "affects_previous": int(g.changes_list.sum()),
                "review": work,
            }
        )
    w = pd.DataFrame(rows).sort_values(
        ["possible_count", "affects_previous", "n", "name"],
        ascending=[False, False, False, True],
    )
    if not w.key.is_unique or w.n.sum() != threads.missing.isin(HOLD).sum():
        raise ValueError("Undercounted checks")
    publish("reviews.csv", w, check)
    plans = []
    for (k, i, name, l, h), g in threads[threads.planned.eq(1)].groupby(
        ["key", "inchikey", "name", "plan_low", "plan_high"]
    ):
        plans.append(
            {
                "key": k,
                "inchikey": i,
                "name": name,
                "low": l,
                "high": h,
                "n": len(g),
                "projects": " | ".join(sorted(g.disease)),
                "earlier_differences": " | ".join(
                    sorted(g[g.changes_list.eq(1)].disease)
                ),
                "strict_sources": " | ".join(sorted(g[g.support.eq("strict")].disease)),
            }
        )
    plans = pd.DataFrame(plans).sort_values(["n", "name"], ascending=[False, True])
    if plans.n.sum() != threads.planned.sum():
        raise ValueError("Lost plan")
    publish("materials.csv", plans, check)
    return w, plans


def lists(m, check):
    # Each choice has no complete binary result. The bounds are sharp for a simple hit-count difference.
    rows = []
    labels = []
    for d, u in m.groupby("disease"):
        selected = u[[HEAD + k for k in MODELS]].le(BUDGET)
        if not selected.sum().eq(BUDGET).all():
            raise ValueError("Unbalanced selection")
        focus = selected.drop(columns=HEAD + "Mean")
        v = u[
            KEYS
            + [
                "name",
                "family",
                "low",
                "high",
                "new",
                "direct_open",
                "direct_max",
                "all_miss",
                "warning",
                "under_peak",
                "older_list",
                "has_plan",
                "same_plan",
            ]
        ].copy()
        v["picks"] = selected.sum(axis=1)
        v["any_difference"] = v.picks.between(1, len(MODELS) - 1)
        v["pg_difference"] = focus.any(axis=1) & ~focus.all(axis=1)
        v["which"] = selected.apply(
            lambda x: " | ".join(k.removeprefix(HEAD) for k in x.index if x[k]), axis=1
        )
        labels.append(v)
        for pg in SEEDS:
            for baseline in ["Median", "Direct ridge", "Full ridge"]:
                left = selected[HEAD + pg]
                right = selected[HEAD + baseline]
                exclusive = left ^ right
                up = u[exclusive]
                pos = up[left.loc[up.index]]
                neg = up[right.loc[up.index]]
                if len(pos) != len(neg) or len(up) != len(pos) + len(neg):
                    raise ValueError("Unpaired")
                rows.append(
                    {
                        "disease": d,
                        "model": pg,
                        "against": baseline,
                        "intersection": int((left & right).sum()),
                        "different": len(up),
                        "families": up.family.nunique(),
                        "new": int(up.new.sum()),
                        "can_still_pass": int(up.direct_open.sum()),
                        "maximum_if_stopped": int(up.direct_max.sum()),
                        "low": -len(neg),
                        "high": len(pos),
                        "with_misses_low": -int(neg.direct_open.sum()),
                        "with_misses_high": int(pos.direct_open.sum()),
                        "model_only": " | ".join(sorted(pos.name)),
                        "reference_only": " | ".join(sorted(neg.name)),
                    }
                )
    marg = pd.DataFrame(rows)
    publish("differences.csv", marg, check)
    v = pd.concat(labels).sort_values(["disease", "name"])
    publish("choices.csv", v, check)
    return v, marg


def join(check):
    path = REPO / "docs/searches/compare.csv"
    x = load(path).rename(columns={"low": "plan_low", "high": "plan_high"})
    x.disease = x.disease.map({v: k for k, v in LABELS.items()})
    v = x[
        KEYS
        + [
            "name",
            "decision",
            "minimum",
            "missing",
            "plan",
            "support",
            "plan_low",
            "plan_high",
            "link",
            "affected_lists",
        ]
    ]
    a = pd.concat([per_project(v, d) for d in PINS], ignore_index=True)
    if (
        len(a) != len(x)
        or not a.groupby("inchikey").key.nunique().eq(1).all()
        or not a.groupby("key")[["name", "inchikey"]].nunique().eq(1).all().all()
    ):
        raise ValueError("Parent drift")
    a = a.sort_values(["disease", "name"])
    publish("decisions.csv", a, check)
    evidence = a[a.separate.notna()][
        KEYS
        + [
            "name",
            "inchikey",
            "lab",
            "separate",
            "later",
            "result_known",
            "observed_signal",
            "test_level",
            "free_peak",
            "within_estimate",
            "missing",
            "assessment",
            "support",
        ]
    ]
    publish("other_results.csv", evidence, check)
    gaps = keymerge(a[a.lab.eq(MISSING)], concatenate("coverage"), KEYS)
    reviews, materials = combinations(gaps, check)
    c = concatenate("options")
    primary = c[c.primary].copy()
    scores = concatenate("predictions")
    primary = keymerge(primary, scores, [*KEYS, "name", "low", "high", "free_peak"])
    if not primary.references.eq(primary.n).all():
        raise ValueError("Number of reference lines")
    choices, edges = lists(primary, check)
    fixed = choices[KEYS + ["picks", "pg_difference", "any_difference", "which"]]
    y = gaps.merge(fixed, on=KEYS, how="left", validate="1:1")
    y = y.drop(
        columns=[
            "low",
            "high",
            "lines",
            "pass_direct",
            "growth",
            "both",
            "previously_in_range",
            "recovered_by_cap",
            "added_without_predictor",
            "changed",
            "uncapped_pass_direct",
            "uncapped_growth",
            "uncapped_within",
        ]
    )
    if not y.picks.notna().equals(y.supported_pairs.gt(0)):
        raise ValueError("Missing scores")
    alt = c[c.cheapest][KEYS + ["low", "high", "new", "direct_open"]].rename(
        columns={v: "cheapest_" + v for v in ["low", "high", "new", "direct_open"]}
    )
    by = (
        c.groupby(KEYS)
        .agg(
            any_open=("direct_open", "max"),
            any_growth=("under_peak", "max"),
            any_exact=("exact_growth", "max"),
            plan_matches=("same_plan", "sum"),
        )
        .reset_index()
    )
    for table in [
        alt,
        by,
        primary[
            KEYS
            + [
                "low",
                "high",
                "references",
                "new",
                "direct_open",
                "all_miss",
                "warning",
                "nearby_clear",
                "under_peak",
                "exact_growth",
                "direct_max",
                "low_plates",
                "high_plates",
                "same_plan",
            ]
        ],
    ]:
        y = y.merge(table, on=KEYS, how="left", validate="1:1")
    y["reviews_for_parent"] = y.key.map(reviews.set_index("key").n).where(
        y.missing.isin(HOLD)
    )
    y["shared_plan"] = y.key.map(materials.set_index("key").n).where(y.planned.eq(1))
    y = y.sort_values(["disease", "name"])
    publish("gaps.csv", y, check)
    publish(
        "inputs.json",
        {
            "comparison": fingerprint(path),
            "sources": {
                d: {s: fingerprint(scope(d) / s) for s in BASIC + FILES[d]}
                for d in PINS
            },
        },
        check,
    )
    print(
        len(y),
        "gaps",
        len(reviews),
        "reviews",
        len(materials),
        "materials",
        len(choices),
        "ranked",
        len(edges),
        "differences",
    )
    print(
        y.groupby("disease")[
            [
                "result_known",
                "observed_signal",
                "changes_list",
                "pg_difference",
                "any_difference",
            ]
        ]
        .agg(lambda v: v.eq(True).sum())
        .to_string()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    join(p.parse_args().check)
