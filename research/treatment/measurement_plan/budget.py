"""Budget missing binary outcomes using the existing, frozen top tens.

A column is an exact disease, medicine and dose pair. A row is a difference
between two hit counts. Nonzero columns in a row are the only unmeasured
results affecting its width. This is a calculation on possible outcomes.
"""

import argparse
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

import margins
from common import BUDGET, HEAD, HERE, PINS, SEEDS, load, publish
from extend_check import ALL, OLD, OUT, freeze, supported, unsettled
from gemma_rank import ABLATE, BASE, GEM
from response import REF

PAST = ["original", "response"]
LATEST = "matched"
SET = ["latest", "earlier", "combined"]
LABELS = ["method", "reference"]
PRIOR = ["Prior " + x for x in SEEDS]
SIZES = {"copd": 68, "osteo": 26, "alz": 68}
KEY = ["disease", "key", "low", "high"]
META = [
    "name",
    "family",
    "n",
    "direct_open",
    "under_peak",
    "warning",
    "new",
    "free_peak",
]
FULL = ["original", "response", LATEST]
STAGES = {"latest": [LATEST], "earlier": PAST, "combined": FULL}
PAIRS = "joint.csv"
EXACT = {"copd": (7, 8, 4, 11), "osteo": (7, 4, 4, 7), "alz": (15, 28, 11, 32)}


@dataclass
class Study:
    drugs: pd.DataFrame
    rows: pd.DataFrame
    diff: np.ndarray
    picks: pd.DataFrame

    def matrix(self, group):
        return self.diff[self.rows.version.isin(STAGES[group])]


def choices(frame, names):
    selected = {}
    for name in names:
        ranks = frame[name].dropna()
        if sorted(ranks) != list(range(1, len(ranks) + 1)) or len(ranks) < BUDGET:
            raise ValueError("Invalid ranks")
        selected[name] = frame[name].le(BUDGET).to_numpy().astype(int)
    return selected


def load_study(d):
    raw, _, _ = freeze(d)
    records, counts = unsettled(d, supported(d, raw))
    for name, v in (("pending", records), ("pending_counts", counts)):
        publish(OUT / d / (name + ".csv"), v, True)
    t = records[records.training.eq(ALL)].sort_values("key", ignore_index=True)
    prev = records[records.training.eq(OLD)].sort_values("key", ignore_index=True)
    old = load(HERE / PAIRS)
    old = old[old.disease.eq(d)]
    if (
        not t[KEY + META].equals(prev[KEY + META])
        or len(t) != SIZES[d]
        or not t.key.is_unique
        or not t.disease.eq(d).all()
        or t[KEY + META].isna().any().any()
        or not t.loc[t.direct_open, "new"].eq(4).all()
        or (t.under_peak & t.warning).any()
        or t.loc[t.direct_open, ["low_plates", "high_plates"]].ne(0).any().any()
    ):
        raise ValueError("Unmatched open result")
    cross = old.merge(t[KEY + META], on=KEY + META, validate="1:1")
    if len(cross) != len(old):
        raise ValueError("The exact questions or earlier observations changed")
    join = t[KEY + META + ["matched_families", "matched_within"]].merge(
        old.drop(columns=META), on=KEY, how="left", validate="1:1"
    )
    if not t[KEY].equals(join[KEY]):
        raise ValueError("Reordered questions")
    rows = []
    arrays = []
    pickrows = []

    def record(stage, flags, ranks):
        for model, picks in flags.items():
            if picks.sum() != BUDGET:
                raise ValueError("Budget")
            for ix in np.flatnonzero(picks):
                r = t.iloc[ix]
                pickrows.append(
                    {
                        "disease": d,
                        "version": stage,
                        "method": model,
                        "rank": int(ranks[model].iloc[ix]),
                        "key": r.key,
                        "name": r["name"],
                        "family": r.family,
                        "low": r.low,
                        "high": r.high,
                        "open": r.direct_open,
                        "warning": r.warning,
                        "growth": r.under_peak,
                    }
                )
        for i, seed in enumerate(SEEDS):
            references = BASE + [PRIOR[i], GEM, ABLATE[i]] if stage == LATEST else REF
            for ref in references:
                group = "baseline"
                if ref in PRIOR:
                    group = "prior"
                if ref == GEM:
                    group = "CellGemma"
                if ref in ABLATE:
                    group = "ablation"
                rows.append(
                    {
                        "disease": d,
                        "version": stage,
                        "method": seed,
                        "reference": ref,
                        "group": group,
                        "shared": int(flags[seed] @ flags[ref]),
                        "warnings": int(flags[seed] @ t.warning),
                        "reference_warnings": int(flags[ref] @ t.warning),
                        "growth_fits": int(flags[seed] @ t.under_peak),
                        "reference_growth_fits": int(flags[ref] @ t.under_peak),
                    }
                )
                arrays.append(flags[seed] - flags[ref])

    for stage in PAST:
        r = join[[stage + " " + key for key in margins.RULES]].copy()
        r.columns = margins.RULES
        record(stage, choices(r, margins.RULES), r)
    names = SEEDS + BASE + [GEM] + ABLATE
    r = t[[HEAD + k for k in names]].copy()
    r.columns = names
    for model, seed in zip(PRIOR, SEEDS, strict=True):
        r[model] = prev[HEAD + seed]
    record(LATEST, choices(r, names + PRIOR), r)
    rows = pd.DataFrame(rows)
    diff = np.stack(arrays)
    picks = pd.DataFrame(pickrows).sort_values(
        ["version", "method", "rank"], ignore_index=True
    )
    if (
        diff.shape != (28, len(t))
        or not (diff.sum(axis=1) == 0).all()
        or not (2 * (10 - rows.shared) == np.abs(diff).sum(axis=1)).all()
    ):
        raise ValueError("Incomplete contrasts")
    a = join[KEY + META + ["matched_families", "matched_within"]].copy()
    a["eligible_earlier"] = join.original_first.notna()
    for stage in FULL:
        v = diff[rows.version.eq(stage)]
        a[stage] = a.direct_open & np.any(v != 0, axis=0)
        if stage in PAST and not a[stage].equals(join[stage + "_first"].eq(True)):
            raise ValueError("Changed earlier comparison")
    a["eight_methods"] = a.direct_open & np.any(
        diff[rows.version.eq(LATEST) & rows.group.isin(["baseline", "CellGemma"])] != 0,
        axis=0,
    )
    a["shared"] = a.original & a.response
    a["earlier"] = a.original | a.response
    a["combined"] = a.earlier | a.matched
    a["all_three"] = a.shared & a.matched
    a["influence"] = np.abs(diff).sum(axis=0) * a.direct_open.astype(int)
    if tuple(a[["original", "response", "shared", "earlier"]].sum()) != EXACT[
        d
    ] or not a.shared.equals(join.tests_both.eq(True)):
        raise ValueError("Earlier counts")
    return Study(a, rows, diff, picks)


def solve(c, A, lo, hi, lower, upper):
    c = np.asarray(c, dtype=float)
    A = np.asarray(A, dtype=float).reshape(-1, len(c))
    bounds = Bounds(lower, upper)
    result = milp(
        c,
        integrality=np.ones(len(c)),
        bounds=bounds,
        constraints=LinearConstraint(A, lo, hi),
        options={"mip_rel_gap": 0.0, "presolve": True},
    )
    if not result.success or result.mip_gap > 1e-8:
        raise ValueError(result.message)
    x = np.rint(result.x).astype(int)
    if (
        (x < lower).any()
        or (x > upper).any()
        or (A @ x < lo).any()
        or (A @ x > hi).any()
        or abs(result.fun - c @ x) > 1e-5
        or np.max(np.abs(x - result.x)) > 1e-6
    ):
        raise ValueError("Invalid integer solution")
    return x


def audit_size(active, w, preset):
    # Complementary packing problem. Collapse identical test columns, keep
    # the largest number of questions UNmeasured within the width limit.
    other = active[:, ~preset]
    if not other.shape[1]:
        return len(preset)
    patterns, count = np.unique(other, axis=1, return_counts=True)
    x = solve(-np.ones(len(count)), patterns, 0, w, 0, count)
    return len(preset) - int(sum(x))


def ambiguity(m, chosen):
    return np.abs(m[:, ~chosen]).sum(axis=1)


def choose(active, flags, w, preset):
    # flags are pre-sorted by chemical identifier. Use successive exact
    # objectives, fixing each optimum as a constraint for the next one.
    n = active.shape[1]
    if (
        not np.isin(active, [0, 1]).all()
        or w < 0
        or len(preset) != n
        or len(flags) != n
    ):
        raise ValueError("Budget inputs")
    if np.max(ambiguity(active, preset)) <= w:
        return preset.copy()
    if w == 0:
        return preset | active.any(axis=0)
    A = list(active)
    lo = list(active.sum(axis=1) - w)
    hi = [np.inf] * len(A)
    # The first three priorities each have at most n units. Use a radix of
    # n+1 so later tie preferences cannot outweigh an earlier priority.
    unit = n + 1
    a = flags.under_peak.to_numpy(dtype=int)
    b = flags.warning.to_numpy(dtype=int)
    e = flags.n.ge(3).to_numpy(dtype=int)
    obj = [np.ones(n, dtype=int), -a * unit**2 + b * unit - e, -active.sum(axis=0)]
    for first in range(0, n, 14):
        last = min(first + 14, n)
        block = np.zeros(n, dtype=int)
        block[first:last] = -(2 ** np.arange(last - first)[::-1])
        obj.append(block)
    for c in obj:
        if not c.any():
            continue
        x = solve(c, A, lo, hi, preset.astype(int), 1)
        val = int(c @ x)
        A.append(c)
        lo.append(val)
        hi.append(val)
    return x.astype(bool)


def greedy(active, flags, preset, k):
    order = sorted(
        np.flatnonzero(~preset),
        key=lambda i: (
            -active[:, i].sum(),
            -int(flags.under_peak.iloc[i]),
            int(flags.warning.iloc[i]),
            -int(flags.n.iloc[i] >= 3),
            i,
        ),
    )
    out = preset.copy()
    out[order[: k - int(preset.sum())]] = True
    return out


def width_fields(active, chosen):
    width = ambiguity(active, chosen)
    return {
        "widest": int(width.max()),
        "total": int(width.sum()),
        "exact": int(sum(width == 0)),
        "within_two": int(sum(width <= 2)),
    }


def budgets(d, study):
    a = study.drugs
    records = []
    items = []
    for group in SET:
        matrix = study.matrix(group)
        active = (np.abs(matrix) * a.direct_open.to_numpy()).astype(int)
        biggest = int(active.sum(axis=1).max())
        for condition in (
            ["none", "19 shared", "50 earlier"]
            if group != "earlier"
            else ["none", "19 shared"]
        ):
            flag = {
                "none": np.zeros(len(a), dtype=bool),
                "19 shared": a.shared.to_numpy(),
                "50 earlier": a.earlier.to_numpy(),
            }[condition]
            prev = len(a) + 1
            for w in range(biggest + 1):
                best = choose(active, a, w, flag)
                cert = audit_size(active, w, flag)
                k = int(best.sum())
                if (
                    k != cert
                    or not best[flag].all()
                    or k > prev
                    or ambiguity(active, best).max() > w
                ):
                    raise ValueError("Failed minimum size audit")
                prev = k
                simple = greedy(active, a, flag, k)
                if (best & ~flag & ~active.any(axis=0)).any() or int(simple.sum()) != k:
                    raise ValueError("Unexpected item")
                info = {
                    "disease": d,
                    "objectives": group,
                    "include_first": condition,
                    "limit": w,
                }
                records.append(
                    {
                        **info,
                        "tests": k,
                        "included": int(flag.sum()),
                        "additional": int((best & ~flag).sum()),
                        "minimum_readings": k,
                        "maximum_readings": 4 * k,
                        "families": a[best].family.nunique(),
                        "growth": int(a.under_peak[best].sum()),
                        "warnings": int(a.warning[best].sum()),
                        "sparse": int(a.n[best].lt(3).sum()),
                        "comparisons": len(active),
                        **width_fields(active, best),
                        **{
                            "simple_" + r: v
                            for r, v in width_fields(active, simple).items()
                        },
                    }
                )
                for i in np.flatnonzero(best | simple):
                    entry = a.iloc[i]
                    items.append(
                        {
                            **info,
                            "key": entry.key,
                            "name": entry["name"],
                            "family": entry.family,
                            "low": entry.low,
                            "high": entry.high,
                            "n": entry.n,
                            "warning": entry.warning,
                            "growth": entry.under_peak,
                            "affected": active[:, i].sum(),
                            "selected": bool(best[i]),
                            "simple": bool(simple[i]),
                            "included": bool(flag[i]),
                        }
                    )
    return pd.DataFrame(records), pd.DataFrame(items)


def max_common(matrix):
    # Maximize the minimum lead by introducing an integer variable M.
    # For each difference require M <= sum(pick differences * outcomes).
    m, n = matrix.shape
    if not m or not np.isin(matrix, [-1, 0, 1]).all():
        raise ValueError("Invalid contrasts")
    if n == 0:
        return 0
    result = solve(
        np.r_[np.zeros(n), -1],
        np.column_stack([-matrix, np.ones(m)]),
        -np.inf,
        0,
        0,
        np.r_[np.ones(n), n],
    )
    level = int(result[-1])
    if np.min(matrix @ result[:-1]) != level:
        raise ValueError("No common solution")
    return level


def enumerate_margin(matrix):
    # If every difference is nondecreasing in one entry, a best case can set
    # that entry to 1. Only columns with both signs require enumeration.
    has_pos = matrix.max(axis=0) > 0
    has_neg = matrix.min(axis=0) < 0
    initial = matrix[:, has_pos & ~has_neg].sum(axis=1)
    mixed = matrix[:, has_pos & has_neg]
    size = mixed.shape[1]
    if size > 20:
        raise ValueError("Use a larger enumeration audit")
    bits = np.arange(size)
    settings = (np.arange(1 << size)[:, None] >> bits) & 1
    return int((initial + settings @ mixed.T).min(axis=1).max())


def feasibility(d, study):
    a = study.drugs
    z = study.rows
    groups = {
        "five simple": ["baseline"],
        "five and prior": ["baseline", "prior"],
        "with CellGemma": ["baseline", "prior", "CellGemma"],
        "with ablation": ["baseline", "prior", "ablation"],
        "all latest": ["baseline", "prior", "CellGemma", "ablation"],
        "CellGemma alone": ["CellGemma"],
        "ablation alone": ["ablation"],
        "prior alone": ["prior"],
    }
    modes = {
        "retain": a.direct_open.to_numpy(),
        "new readings": np.ones(len(a), dtype=bool),
        "with growth": (a.direct_open & a.under_peak).to_numpy(),
    }
    answers = []
    for label, names in groups.items():
        indices = z.version.eq(LATEST) & z.group.isin(names)
        rows = study.rows[indices]
        for mode, mask in modes.items():
            m = study.diff[indices][:, mask]
            maximum = max_common(m)
            if maximum != enumerate_margin(m):
                raise ValueError("Two margin calculations disagree")
            answers.append(
                {
                    "disease": d,
                    "comparators": label,
                    "scenario": mode,
                    "families": a.family.nunique(),
                    "eligible_families": a[mask].family.nunique(),
                    "contrasts": len(m),
                    "relevant": int(np.count_nonzero(m.any(axis=0))),
                    "worst_possible": int(np.minimum(m, 0).sum(axis=1).min()),
                    "best_possible": maximum,
                    "gain_of_two": maximum >= 2,
                    "no_extra_warnings": bool(
                        (rows.warnings <= rows.reference_warnings).all()
                    ),
                    "maximum_extra_warnings": int(
                        (rows.warnings - rows.reference_warnings).max()
                    ),
                    "family_minimum": a.family.nunique() >= 30,
                    "growth_fits_difference_min": int(
                        (rows.growth_fits - rows.reference_growth_fits).min()
                    ),
                }
            )
    return pd.DataFrame(answers)


def details(d, study):
    a = study.drugs
    combined = study.matrix("combined")
    active = combined * a.direct_open.to_numpy()
    stages = {"old_19": a.shared, "old_50": a.earlier, "all_three": a.all_three}
    rows = study.rows.copy()
    rows["minimum"] = np.minimum(active, 0).sum(axis=1)
    rows["maximum"] = np.maximum(active, 0).sum(axis=1)
    rows["width"] = np.abs(active).sum(axis=1)
    rows["reopen_minimum"] = np.minimum(combined, 0).sum(axis=1)
    rows["reopen_maximum"] = np.maximum(combined, 0).sum(axis=1)
    for name, selected in stages.items():
        rows["after_" + name] = ambiguity(active, selected.to_numpy())
    counts = []
    for group in SET:
        v = study.matrix(group) * a.direct_open.to_numpy()
        for name, selected in stages.items():
            counts.append(
                dict(
                    disease=d,
                    objectives=group,
                    subset=name,
                    tests=int(selected.sum()),
                    useful=int(np.count_nonzero(selected & v.any(axis=0))),
                    comparisons=len(v),
                    **width_fields(v, selected.to_numpy()),
                )
            )
    sign = []
    for k, row in enumerate(study.rows.to_dict("records")):
        for j in np.flatnonzero(combined[k]):
            r = a.iloc[j]
            sign.append(
                {
                    **{
                        s: row[s] for s in ["disease", "version", "method", "reference"]
                    },
                    "key": r.key,
                    "name": r["name"],
                    "low": r.low,
                    "high": r.high,
                    "open": r.direct_open,
                    "direction": combined[k, j],
                }
            )
    return rows, pd.DataFrame(counts), pd.DataFrame(sign)


def assemble():
    margins.run(True)
    pieces = []
    for d in PINS:
        s = load_study(d)
        curve, plans = budgets(d, s)
        bounds, overlap, effects = details(d, s)
        gain = feasibility(d, s)
        pieces.append(
            {
                "questions": s.drugs,
                "picks": s.picks,
                "coverage": curve,
                "plans": plans,
                "bounds": bounds,
                "overlap": overlap,
                "effects": effects,
                "feasibility": gain,
            }
        )
        print(
            d,
            len(curve),
            len(plans),
            len(bounds),
            len(effects),
            int(s.drugs.combined.sum()),
            flush=True,
        )
    return {
        name: pd.concat([g[name] for g in pieces], ignore_index=True)
        for name in pieces[0]
    }


def run(check):
    outputs = assemble()
    for name, v in outputs.items():
        publish(HERE / "budget" / (name + ".csv"), v, check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
