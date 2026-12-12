"""Score previously frozen RNA decisions against the historical functional panels."""

import argparse
import json
from itertools import combinations
from math import comb

import numpy as np
import pandas as pd

from xfer_assay import (
    EXPECTED,
    NORMAL,
    PRIMARY,
    PROJECTS,
    RANDOM,
    SEEDS,
    area,
    home,
    label,
    save,
    state,
)


def formation(a, m, n):
    x = np.column_stack([a, m, n]).astype(float)
    low = (x < np.array([1.0, 0.8, 0.8])).any(axis=1)
    return np.where(
        low, "fail", np.where(np.isfinite(x).all(axis=1), "pass", "unknown")
    )


def later(passed, count):
    if not ((passed <= count) & (count <= 3) & (passed >= 0)).all():
        raise ValueError("Nonexistent repeat")
    # Missing data cannot rescue a failure, but may preclude a definitive call.
    return np.where(
        passed >= 2, "pass", np.where(passed + 3 - count >= 2, "unknown", "fail")
    )


def phenotypes(d, group):
    cols = [
        "id",
        "inchi",
        "compound",
        "number",
        "family",
        "um",
        "eligible",
        "rna_overlap",
        "assay_overlap",
        "unknown_tokens",
    ]
    full = group[cols].copy()
    ref = pd.read_csv(
        state(d) / "observed.csv", dtype={"number": str}, float_precision="round_trip"
    )
    if not ref.key.is_unique or set(ref.key) != set(full.inchi):
        raise ValueError("Panel mismatch")
    z = ref.set_index("key").loc[full.inchi].reset_index(drop=True)
    np.testing.assert_array_equal(full.number, z.number)
    if d == "copd":
        v = np.where(full.um.eq(0.5), z.seen_z05, z.seen_z5)
        full["z"] = v
        full["outcome"] = np.where(
            np.isfinite(v), np.where(v > 1.96, "pass", "fail"), "unknown"
        )
        full["warning"] = v < -1.96
    elif d == "alz":
        for c in ["n_pass", "available", "neurons", "confirmed", "interaction"]:
            full[c] = z[c]
        full["outcome"] = later(z.n_pass, z.available)
        np.testing.assert_array_equal(full.outcome.eq("pass"), z.confirmed)
        full["warning"] = z.neurons & ~z.confirmed
        full["all_three"] = z.n_pass.eq(3)
        full["missing_repeats"] = 3 - z.available
    else:
        src = pd.read_csv(
            state(d).parent / "morphology/responses.csv",
            dtype={"number": str},
            float_precision="round_trip",
        )
        r = (
            src.set_index("number", verify_integrity=True)
            .loc[full.number]
            .reset_index(drop=True)
        )
        for k in ["alp", "mts0", "mts14"]:
            np.testing.assert_allclose(
                r[k], z[("seen_" if k == "alp" else "") + k], equal_nan=True
            )
            for suffix in ("", "_low", "_low_both"):
                full[k + suffix] = r[k + suffix]
        full["outcome"] = formation(r.alp, r.mts0, r.mts14)
        for suffix in ("_low", "_low_both"):
            full["bound" + suffix] = formation(
                *(r[k + suffix] for k in ["alp", "mts0", "mts14"])
            )
        full["warning"] = r.alp.le(0.70) | r.mts0.lt(0.70) | r.mts14.lt(0.70)
    if d != "osteo":
        old = area(d).parent / "2026-12-12-cell-state/outcomes.csv"
        prior = pd.read_csv(old, keep_default_na=False).set_index(
            "id", verify_integrity=True
        )
        check = full.set_index("id", verify_integrity=True).loc[prior.index]
        np.testing.assert_array_equal(check.outcome, prior.outcome)
    return full


def select5(picks, g):
    ids = g.set_index("id", verify_integrity=True)
    t = []
    for k, v in picks.items():
        sub = ids.loc[v]
        if len(v) != 5 or sub.inchi.nunique() != 5 or not sub.eligible.all():
            raise ValueError("Registration")
        t.append(sub.assign(method=k, slot=range(1, 6)).reset_index())
    return pd.concat(t, ignore_index=True)


def chance(g):
    # Sum probabilities over every five-parent subset without replacement.
    # Each exposure is equally likely within parent.
    v = g.outcome.eq("pass").groupby(g.inchi).mean().to_numpy()
    if len(v) < 5:
        raise ValueError("Insufficient candidates")
    a = np.zeros((6, 6))
    a[0, 0] = 1.0
    for p in v:
        a[1:] += a[:-1].copy() * (1 - p) + np.roll(a[:-1], 1, axis=1) * p
    pmf = a[5] / comb(len(v), 5)
    np.testing.assert_allclose([pmf.sum(), pmf @ np.arange(6)], [1.0, 5 * v.mean()])
    return pmf


def compare(t, pmf):
    first = t[t.method.eq(PRIMARY)]
    report = []
    for name, g in t.groupby("method", sort=False):
        wins = g[g.outcome.eq("pass")]
        n = len(wins)
        upper = n + g.outcome.eq("unknown").sum()
        info = {
            "method": name,
            "hits": n,
            "upper": upper,
            "hit_families": wins.family.nunique(),
            "warnings": int(g.warning.sum()),
            "exact_shared_with_primary": len(set(g.id) & set(first.id)),
            "parents_shared_with_primary": len(set(g.inchi) & set(first.inchi)),
            "uniform_expected": pmf @ np.arange(6),
            "uniform_at_least": pmf[n:].sum(),
            "successful": "|".join(wins.id),
        }
        for k in ("bound_low", "bound_low_both"):
            if k in g:
                info[k] = g[k].eq("pass").sum()
        for k in ("all_three", "neurons", "interaction", "missing_repeats"):
            if k in g:
                info[k] = g[k].sum()
        report.append(info)
    return pd.DataFrame(report)


def margin(stats):
    a = stats.set_index("method", verify_integrity=True)
    # 'Development winner' is a routing decision, not an independent competitor.
    rivals = [
        k
        for k in a.index
        if k != PRIMARY and "(seed " not in k and k != "Development winner"
    ]
    second = SEEDS[1]
    x = a.at[PRIMARY, "hits"] - a.loc[rivals, "upper"].max()
    y = a.at[label(PRIMARY, second), "hits"] - max(
        a.at[label(k, second), "upper"] for k in (RANDOM, NORMAL)
    )
    accept = (
        x > 0
        and y > 0
        and a.at[PRIMARY, "hit_families"] >= 2
        and a.at[PRIMARY, "warnings"] == 0
    )
    return {"primary_margin": int(x), "second_margin": int(y), "retain": bool(accept)}


def omit(t, stats):
    result = [{"removed": "none", **margin(stats)}]
    for family in sorted(set(t.loc[t.outcome.eq("pass"), "family"])):
        # No replacements. Removing a success deletes its credit while preserving all five slots.
        q = t.copy()
        q.loc[q.family.eq(family), "outcome"] = "fail"
        result.append({"removed": family, **margin(compare(q, np.zeros(6)))})
    return pd.DataFrame(result)


def audit(full):
    groups = {
        "all": full,
        "eligible": full[full.eligible],
        "excluded": full[~full.eligible],
        "rna_overlap": full[full.rna_overlap],
        "assay_overlap": full[full.assay_overlap],
        "unknown_token": full[full.unknown_tokens.gt(0)],
    }
    out = []
    for name, g in groups.items():
        hits = g[g.outcome.eq("pass")]
        out.append(
            {
                "which": name,
                "parents": g.inchi.nunique(),
                "exposures": len(g),
                "families": g.family.nunique(),
                "hit_parents": hits.inchi.nunique(),
                "hit_interventions": len(hits),
                "hit_families": hits.family.nunique(),
                "unresolved": g.outcome.eq("unknown").sum(),
                "warnings": g.warning.sum(),
            }
        )
    return pd.DataFrame(out)


def run(d, write):
    target = home(d)
    full = pd.read_csv(
        target / "membership.csv", keep_default_na=False, dtype={"number": str}
    )
    if (
        not full.id.is_unique
        or full.inchi.nunique() != EXPECTED[d]
        or full.eligible.dtype != bool
    ):
        raise ValueError("Membership")
    chosen = json.loads((area(d) / "picks.json").read_text())
    allrows = phenotypes(d, full)
    covered = allrows[allrows.eligible]
    t = select5(chosen, covered)
    pmf = chance(covered)
    report = compare(t, pmf)
    pairs = []
    for l, r in combinations(chosen, 2):
        a, b = [t[t.method.eq(k)] for k in [l, r]]
        pairs.append(
            {
                "a": l,
                "b": r,
                "parents": len(set(a.inchi) & set(b.inchi)),
                "interventions": len(set(a.id) & set(b.id)),
                "families": len(set(a.family) & set(b.family)),
            }
        )
    for key, frame in {
        "measured": allrows,
        "slots": t,
        "results": report,
        "attrition": audit(allrows),
        "overlap": pd.DataFrame(pairs),
        "omitted": omit(t, report),
        "chance": pd.DataFrame({"hits": range(6), "probability": pmf}),
    }.items():
        save(target / (key + ".csv"), frame, write)
    save(area(d) / "outcomes.csv", covered[["id", "outcome"]].sort_values("id"), write)
    print(d, margin(report), flush=True)
    print(report.iloc[:14, :5].to_string(index=False), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--project", nargs="+", choices=PROJECTS)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for d in a.project or PROJECTS:
        run(d, a.write)
