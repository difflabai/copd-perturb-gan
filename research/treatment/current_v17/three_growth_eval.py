"""Reopen held growth results only after fixing all twenty-name lists."""

import argparse

import numpy as np
import pandas as pd

import family_metrics as fm
import first_fit as f
import three_growth_fit as fit
from first_fit import BASE, FULL, LOCAL, RANDOM, SEEDS
from three_growth_fit import (
    FRAC,
    HERE,
    META,
    NEW,
    OUT,
    PG,
    RAW,
    L,
    order,
    save,
    stamp,
    table,
)

B = 10000
SEED = 261220
LATER = [
    "repurchase_increased_growth",
    "increased_bronchosphere_area",
    "increased_colony_formation",
]
EARLY = L / "wider_tests/outcomes.csv"
FRESH = L / "second_donor/all_signals.csv"
PAIRED = L / "second_donor/paired.csv"
PRIOR = [RAW, FULL, BASE, RANDOM, LOCAL]


def verify(t, a):
    lab = (
        table(PAIRED)
        .set_index("entry", verify_integrity=True)
        .loc[t.entry]
        .reset_index()
    )
    x = a[["key", "name", "entry", "fold", "family", "donor1", "donor2a"]].copy()
    if not np.array_equal(x.key, t.key) or not np.array_equal(x.entry, t.entry):
        raise ValueError("Misaligned drug identities")
    pd.testing.assert_frame_equal(
        x[["entry", "donor1", "donor2a"]],
        lab[["entry", "donor1", "donor2a"]],
        check_exact=True,
    )
    x["first"] = x.donor1 > 1.96
    x["hit"] = x.donor2a > 1.96
    x["both"] = x.hit & x["first"]
    x["second_only"] = x.hit & ~x["first"]
    x["low"] = x.donor2a < -1.96
    x["strict"] = t.strict
    x["old"] = t.old_air
    for k in LATER:
        if not lab[k].dropna().isin([0, 1]).all():
            raise ValueError("Unexpected result")
        x[k] = lab[k]
    old = table(EARLY).set_index("key", verify_integrity=True)
    prev = old.reindex(t.key).reset_index()
    if not x.old.equals(x.key.isin(old.index)) or not x.loc[x.old, "entry"].equals(
        prev.loc[x.old, "entry"]
    ):
        raise ValueError("Changed earlier drug")
    for k in ["listed", "exposure", "free_peak_min_uM", "free_peak_max_uM"]:
        x[k] = prev[k]
    x["within"] = x.exposure.eq("within lower estimate").where(x.exposure.notna())
    return x


def ordinal(a, b):
    """Tied primary scores share a rank only where the tie breaker also ties."""
    if not np.isfinite(np.column_stack([a, b])).all():
        raise ValueError("Nonfinite pair")
    return (
        np.unique(np.column_stack([a, b]), axis=0, return_inverse=True)[1]
        .astype(float)
        .ravel()
    )


def count(ordered, measures, x):
    u = ordered.T.ravel()
    take = (
        x.iloc[u]
        .assign(
            rule=np.repeat(measures, len(ordered)),
            position=np.tile(np.arange(1, 6), len(u) // 5),
        )
        .reset_index(drop=True)
    )
    group = take.groupby("rule")
    res = group[["both", "second_only", "low", "strict", "old"]].sum()
    res["families_selected"] = group.family.nunique()
    res["hit_families"] = (
        take.loc[take.hit]
        .groupby("rule")
        .family.nunique()
        .reindex(res.index, fill_value=0)
    )
    for k in [*LATER, "within"]:
        res[k + "_known"] = group[k].count()
        res[k + "_yes"] = group[k].sum().astype(int)
    return res.loc[measures].reset_index(drop=True), take


def compare(x, v, top, frac, n=B):
    names = [k for k in v if k not in META and not v[k].isna().all()]
    if (
        not x.key.equals(v.key)
        or not x.fold.equals(v.fold)
        or not np.array_equal(v[RAW], x.donor1)
        or not v[NEW].equals(v[PG])
    ):
        raise ValueError("Changed measurements")
    values = v[names].copy()
    values[NEW] = ordinal(v[PG], v[RAW])
    y = x.hit.to_numpy()
    g, m, sel, stats = fm.fixed(
        x, values.to_numpy(float), x.donor2a.to_numpy(), y, names
    )
    fm.check_selected(x, names, sel, top)
    r = fm.uncertainty(x, y, stats, names.index(PG), "family", True, n, SEED)
    extra, take = count(sel, names, x)
    q = pd.concat([m, r, extra], axis=1)
    q["same_as_raw"] = np.isin(sel, sel[:, [names.index(RAW)]]).sum(0)
    edge = top[top.position.eq(5)].copy()
    edge["spanning"] = edge.ties > edge.places
    edge["unresolved"] = edge.ties - edge.places
    g = g.merge(
        edge[["rule", "fold", "ties", "places", "spanning", "unresolved"]],
        on=["rule", "fold"],
        validate="1:1",
    )
    q["folds_tied"] = g.groupby("rule").spanning.sum().reindex(names).to_numpy()
    q["folds_still_tied"] = q.folds_tied
    for fold, part in v.groupby("fold"):
        a = order(part, NEW)
        block = a[RAW].eq(a[RAW].iloc[4]) & a[NEW].eq(a[NEW].iloc[4])
        if not (block.sum() > block.iloc[:5].sum()) and bool(
            edge.loc[edge.rule.eq(NEW) & edge.fold.eq(fold), "spanning"].item()
        ):
            q.loc[q.rule.eq(NEW), "folds_still_tied"] -= 1
    q["unknown"] = 0
    z = q.set_index("rule")
    q["additional"] = z.at[PG, "hits"] - q.hits
    q["extra_families"] = z.at[PG, "hit_families"] - q.hit_families
    q["both_seeds"] = q.hits < z.loc[SEEDS, "hits"].min()
    q["met"] = (
        (q.additional >= 2)
        & q.both_seeds
        & (q.hits_gain_low > 0)
        & (q.correct_gain_low > 0)
        & (q.extra_families >= 0)
    )
    return [a.assign(fraction=frac) for a in (q, g, take)]


def reversals(v, panel):
    i, j = np.triu_indices(len(v), 1)
    cross = v.fold.to_numpy()[i] != v.fold.to_numpy()[j]

    def delta(rule):
        x = v[rule].to_numpy()
        return np.sign(x[i] - x[j])

    d = delta(RAW)
    rows = []
    for rule in ["Scaled first", PG, NEW] if NEW in v else [PG]:
        q = delta(rule)
        if rule == NEW:
            q = np.where(q == 0, d, q)
        for label, ok in [("same", ~cross), ("different", cross)]:
            rows.append(
                {
                    "panel": panel,
                    "rule": rule,
                    "groups": label,
                    "pairs": int(ok.sum()),
                    "raw_ties": int((ok & (d == 0)).sum()),
                    "new_ties": int((ok & (d != 0) & (q == 0)).sum()),
                    "reversed": int((ok & (d * q < 0)).sum()),
                }
            )
    return pd.DataFrame(rows)


def followup(v, x):
    names = [k for k in v if k not in META and not v[k].isna().all()]
    a = table(FRESH)
    lab = table(PAIRED)
    col = ["entry", "donor1", "donor2a", *LATER]
    u = lab.loc[lab[LATER[0]].notna(), col].sort_values("entry", ignore_index=True)
    pd.testing.assert_frame_equal(
        a[col].sort_values("entry", ignore_index=True),
        u,
        check_exact=True,
        check_dtype=False,
    )
    if len(u) != 15 or not set(u.entry).issuperset(x.loc[x[LATER[0]].notna(), "entry"]):
        raise ValueError("Different fresh choices")
    dec = a[col + ["reason", "earlier", "used", "verified"]].merge(
        x.drop(columns=col[1:]), on="entry", how="left", validate="1:1"
    )
    dec["eligible"] = dec.key.notna()
    if ((~dec.eligible) & dec.used).any():
        raise ValueError("Missing shared drug")
    rows = []
    detail = []
    for rule in names:
        for pct in [False, True]:
            ranked = order(v, rule, pct)
            ranked = ranked.assign(
                overall=np.arange(1, len(v) + 1),
                group_rank=ranked.groupby("fold").cumcount() + 1,
            )
            small = ranked[ranked.key.isin(dec.key)]
            small = small.assign(
                among_fresh=np.arange(1, len(small) + 1),
                score=small["fractional" if pct else rule],
            )
            d = dec.merge(
                small[["key", "score", "overall", "group_rank", "among_fresh"]],
                how="left",
                on="key",
                validate="m:1",
            )
            d = d.assign(rule=rule, percentile=pct, chosen=d.among_fresh.le(3))
            sel = d[d.chosen]
            if len(sel) != 3 or sel[LATER[0]].isna().any():
                raise ValueError("Missing second-stage result")
            one = {
                "rule": rule,
                "percentile": pct,
                "total": len(dec),
                "eligible": len(small),
                "pool_hits": int(dec.loc[dec.eligible, LATER[0]].sum()),
                "budget": 3,
            }
            for k in LATER:
                one[k + "_known"] = sel[k].count()
                one[k + "_yes"] = int(sel[k].sum())
            rows.append(one)
            detail.append(d)
    return pd.DataFrame(rows), pd.concat(detail, ignore_index=True)


def run(check):
    t, data, z, q = fit.frozen()
    x = verify(t, data)
    save(
        fit.ROUND / "outcomes.csv",
        pd.DataFrame(
            {"id": f.identifier(t), "outcome": np.where(x.hit, "pass", "fail")}
        ),
        check,
    )
    _, _, old, _ = f.frozen()
    old = old.loc[~old.reverse & old.fraction.eq(1)].reset_index(drop=True)
    items = []
    for frac in FRAC:
        v = z[z.fraction.eq(frac)].reset_index(drop=True)
        items.append(compare(x, v, q[q.fraction.eq(frac)], frac))
    summary, groups, details = [
        pd.concat(e, ignore_index=True) for e in zip(*items, strict=True)
    ]
    b = summary[summary.fraction.eq(1)].set_index("rule")
    ties = pd.concat(
        [reversals(old, "earlier"), reversals(v, "shared")], ignore_index=True
    )
    later, positions = followup(v, x)
    flags = {
        "files": {
            p.name: stamp(p)
            for p in (
                HERE / "three_growth_eval.py",
                fit.ROUND / "outcomes.csv",
                OUT / "lock.json",
                FRESH,
                PAIRED,
                EARLY,
                HERE / "first/scores.csv.gz",
                HERE / "first/weights.csv",
            )
        },
        "passes": bool(b.loc[PRIOR, "met"].all()),
        "seed": SEED,
        "draws": B,
        "n": len(x),
        "hits": int(x.hit.sum()),
        "new": int(x.second_only.sum()),
        "both": int(x.both.sum()),
    }
    for fn, u in [
        ("observations.csv", x),
        ("summary.csv", summary),
        ("by_group.csv", groups),
        ("selected.csv.gz", details),
        ("ordering.csv", ties),
        ("later.csv", later),
        ("fresh_ranks.csv.gz", positions),
        ("result.json", flags),
    ]:
        save(OUT / fn, u, check)
    print(
        b.loc[
            [
                RAW,
                "Scaled first",
                FULL,
                PG,
                NEW,
                fit.method("Without first"),
                fit.method("Pairs"),
            ],
            [
                "hits",
                "both",
                "second_only",
                "hit_families",
                "folds_tied",
                "same_as_raw",
            ],
        ].to_string()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
