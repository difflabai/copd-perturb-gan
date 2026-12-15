"""Assess the external plates, comparable LINCS measurements and original forecasts."""

import argparse
import sys

import numpy as np
import pandas as pd

from register import DOSES, ROOT, read, verify, write

BASELINE = "Three neighbors"
CONTROLS = [
    "direct",
    "separate",
    "direct_rank",
    "separate_rank",
    "direct_center",
    "separate_center",
]


def plates():
    sys.path.insert(0, str(ROOT / "repurpose"))
    from review import growth

    z = read("scores.csv")
    sample = read("eligible.csv")
    s = sample.merge(
        z,
        how="left",
        on=[*DOSES, "samples", "treated", "control", "eligible"],
        validate="1:1",
    )
    assert s.loc[s.eligible.eq(1), "direct_genes"].notna().all()
    # Neither a tiny sample nor a missing record should contribute to a decision.
    s = s[s.eligible.eq(1)].reset_index(drop=True)
    all_levels = (
        s[["key", "dose"]].drop_duplicates().rename(columns={"dose": "pert_dose"})
    )
    use = growth(read("growth.csv"), all_levels, True).rename(
        columns={"pert_dose": "dose"}
    )
    all_rows = s.merge(use, on=["key", "dose"], validate="m:1")
    return all_rows.sort_values(["key", "drug", "dose", "plate"]), z[
        z.eligible == 1
    ].copy()


def passed(values):
    if values.isna().any():
        return np.nan
    return int(values.gt(0).all())


def decision(p, group):
    row = p._asdict()
    assert len(group) == p.plates and group.groupby(
        "dose"
    ).plate.nunique().to_dict() == {p.high: p.high_plates, p.low: p.low_plates}
    for d, tag in [(p.low, "low"), (p.high, "high")]:
        part = group[group.dose == d]
        assert part.growth.nunique() == 1
        row[tag + "_growth"] = part.growth.iloc[0]
        row[tag + "_direct_min"] = part.direct.min(skipna=False)
        row[tag + "_direct_max"] = part.direct.max(skipna=False)
        row[tag + "_pg_min"] = part.separate.min(skipna=False)
        row[tag + "_pg_max"] = part.separate.max(skipna=False)
        row[tag + "_plate_ids"] = "|".join(map(str, sorted(part.plate)))
    row.update({c: passed(group[c]) for c in CONTROLS})
    row["smoking_min"] = group.smoking_count.min(skipna=False)
    row["smoking_median_min"] = group.smoking_median.min(skipna=False)
    row["smoking"] = int(row["smoking_min"] >= 5 and row["smoking_median_min"] > 0.05)
    row["repeated"] = int(min(p.low_plates, p.high_plates) >= 2)
    row["growth_ok"] = int(
        group.growth.eq("clear").all() and group.anchor.nunique() == 2
    )
    row["sensitivity"] = int(all(row[c] == 1 for c in CONTROLS))
    row["follow_up"] = int(
        row["sensitivity"]
        and row["repeated"]
        and row["smoking"]
        and row["growth_ok"]
        and p.covered_again != 0
    )
    return row


def pair_results(s):
    items = []
    for p in read("pairs.csv").itertuples(index=False):
        group = s[(s.key == p.key) & (s.drug == p.drug) & s.dose.isin([p.high, p.low])]
        if p.primary:
            assert group.selected.eq(1).all()
        items.append(decision(p, group))
    return pd.DataFrame(items)


def repeatability(z):
    rows = []
    for (drug, d), t in z.groupby(["drug", "dose"]):
        if len(t) < 2:
            continue
        assert t.plate.is_unique
        items = {"drug": drug, "dose": d, "plates": len(t)}
        for metric in CONTROLS:
            v = t[metric]
            items[metric + "_positive"] = int(v.gt(0).sum())
            items[metric + "_same"] = (
                int(v.gt(0).all() or v.lt(0).all()) if v.notna().all() else np.nan
            )
        rows.append(items)
    return pd.DataFrame(rows)


def compare(s):
    lincs = read("../extended/signals.csv.gz").rename(
        columns={"pert_dose": "nearby", "direct": "lincs", "separate": "lincs_pg"}
    )
    families = read("../repurpose/rankings.csv")[["key", "family"]]
    cols = [
        "key",
        "name",
        "drug",
        "dose",
        "plate",
        "in_range",
        "selected",
        "direct",
        "separate",
        "direct_center",
    ]
    overlap = s[cols].merge(lincs[["key", "nearby", "lincs", "lincs_pg"]], on="key")
    overlap["ratio"] = np.maximum(
        overlap.dose / overlap.nearby, overlap.nearby / overlap.dose
    )
    aligned = (
        overlap[overlap.ratio <= 1.25]
        .sort_values(["key", "dose", "drug", "plate", "ratio", "nearby"])
        .drop_duplicates(list(DOSES))
    )
    aligned = aligned.merge(families, on="key", how="left", validate="m:1")
    for a, b, col in [
        ("direct", "lincs", "same"),
        ("separate", "lincs_pg", "same_pg"),
        ("direct_center", "lincs", "same_center"),
    ]:
        aligned[col] = (
            (aligned[a] * aligned[b])
            .gt(0)
            .astype(int)
            .where(aligned[[a, b]].notna().all(axis=1))
        )
    return aligned


def grouped(t):
    rows = []
    for label, part in [
        ("all", t),
        ("in range", t[t.in_range == 1]),
        ("planned readings", t[t.selected == 1]),
    ]:
        g = part.groupby(["key", "dose"])[
            ["direct", "separate", "direct_center", "lincs", "lincs_pg"]
        ].mean()
        assert g.notna().all().all()
        g = g.reset_index().merge(
            t[["key", "family"]].drop_duplicates(), on="key", validate="m:1"
        )
        for target, reference in [
            ("direct", "lincs"),
            ("separate", "lincs_pg"),
            ("direct_center", "lincs"),
        ]:
            for baseline in ["matched", "always positive", "always negative"]:
                if baseline == "matched":
                    correct = (g[target] * g[reference]).gt(0)
                elif baseline == "always positive":
                    correct = g[target].gt(0)
                else:
                    correct = g[target].lt(0)
                by_parent = correct.groupby(g.key).mean()
                by_family = (
                    correct.groupby([g.family, g.key]).mean().groupby(level=0).mean()
                )
                rows.append(
                    {
                        "subset": label,
                        "score": target,
                        "baseline": baseline,
                        "levels": len(g),
                        "correct": int(correct.sum()),
                        "parents": len(by_parent),
                        "parent_mean": by_parent.mean(),
                        "families": len(by_family),
                        "family_mean": by_family.mean(),
                        "known_family_parents": g.loc[
                            g.family.notna(), "key"
                        ].nunique(),
                    }
                )
    return pd.DataFrame(rows)


def limits(a, b, hit):
    """Exact bounds on a hit count difference. Any shared outcome cancels."""
    left = set(a) - set(b)
    right = set(b) - set(a)
    lower = sum(hit.get(k, 0) for k in left) - sum(hit.get(k, 1) for k in right)
    upper = sum(hit.get(k, 1) for k in left) - sum(hit.get(k, 0) for k in right)
    return lower, upper


def evaluate(results):
    picks = read("picks.csv")
    p = results[results.primary == 1][
        [
            "key",
            "direct",
            "separate",
            "sensitivity",
            "smoking",
            "repeated",
            "growth_ok",
            "follow_up",
        ]
    ]
    data = picks.merge(p, on="key", validate="m:1", how="left")
    assert data.direct.notna().eq(data.pair.eq(1)).all()
    lookup = p.dropna(subset="direct").set_index("key").direct.astype(int).to_dict()
    # Use the same draw for every method. Keep the number of hits per original ten picks.
    families = sorted(set(data.family))
    boot = np.random.default_rng(1512).poisson(1, size=(2000, len(families)))
    rows = []
    for panel, g in data.groupby("pool"):
        base = g[g.method == BASELINE].set_index("key")
        all_p = g[g.method == "ParticleGAN"].set_index("key")
        for method, t in g.groupby("method"):
            assert len(t) == t.key.nunique() == 10
            miss = t.direct.isna().sum()
            pos = int(t.direct.sum())
            common = len(set(t.key) & set(base.index))
            low, up = limits(t.key, base.index, lookup)
            b_lo = b_hi = np.nan
            if not miss and base.direct.notna().all():
                a = t.groupby("family").direct.sum()
                b = base.groupby("family").direct.sum()
                effect = a.subtract(b, fill_value=0).reindex(families, fill_value=0)
                assert low == up == effect.sum()
                b_lo, b_hi = np.quantile(boot @ effect.to_numpy(), [0.025, 0.975])
            rows.append(
                {
                    "pool": panel,
                    "method": method,
                    "positive": pos,
                    "missing": miss,
                    "max_positive": pos + miss,
                    "pg_pattern": int(t.separate.sum()),
                    "both_sensitivities": int(t.sensitivity.sum()),
                    "follow_up": int(t.follow_up.sum()),
                    "families": t.family.nunique(),
                    "shared_with_simple": common,
                    "shared_with_pg": len(set(t.key) & set(all_p.index)),
                    "minus_simple_min": low,
                    "minus_simple_max": up,
                    "family_lo95": b_lo,
                    "family_hi95": b_hi,
                }
            )
    return data, pd.DataFrame(rows)


def run(check):
    verify()
    verify("frozen.sha256")
    a, z = plates()
    pairs = pair_results(a)
    reps = repeatability(z)
    compare_table = compare(a)
    g = grouped(compare_table)
    v, perf = evaluate(pairs)
    for file, df in [
        ("readings", a),
        ("results", pairs),
        ("repeats", reps),
        ("overlap", compare_table),
        ("agreement", g),
        ("scored", v),
        ("methods", perf),
    ]:
        write(df, file + ".csv", check)
    main = pairs[pairs.primary == 1]
    print(
        "pairs",
        len(main),
        main[
            [
                "direct",
                "separate",
                "sensitivity",
                "smoking",
                "repeated",
                "growth_ok",
                "follow_up",
            ]
        ]
        .sum()
        .to_dict(),
    )
    print("coverage", len(a), len(reps), len(compare_table))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
