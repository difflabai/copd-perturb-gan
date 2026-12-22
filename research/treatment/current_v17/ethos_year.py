"""What can trial totals establish about symptom response without recorded pneumonia?"""

import argparse
from fractions import Fraction
from math import ceil
from pathlib import Path

import pandas as pd

from completion_data import interval as difference
from ethos_year_inputs import (
    OUT,
    exposure,
    inputs,
    manifest,
    verify_pdfs,
    verify_synopsis,
)
from inhaler_benefit_inputs import HERE, save, sha
from inhaler_benefit_math import Trial, bounds

CONTROL = 2


def outcomes(week, serious):
    if week not in (24, 52):
        raise ValueError("Unknown visit")
    return (
        "responders" if week == 24 else "responders_52",
        ("full_" if week == 52 else "") + ("serious_" if serious else "") + "confirmed",
    )


def given(t, k, field):
    # Keep the joint count denominator at *all randomized*, including those never dosed.
    return tuple(int(t.loc[j, field]) for j in (k, CONTROL))


def margins(t):
    rows = []
    for k in (0, 1):
        for week in (24, 52):
            response, confirmed = outcomes(week, False)
            for label, field, total in [
                ("response", response, "efficacy"),
                ("confirmed", confirmed, "safety"),
                ("serious", outcomes(week, True)[1], "safety"),
            ]:
                x, y = given(t, k, field)
                n, m = given(t, k, total)
                diff, lo, hi = difference(x, y, n, m)
                rows.append(
                    {
                        "triple": t.group[k],
                        "week": week,
                        "outcome": label,
                        "with_count": x,
                        "with_total": n,
                        "without_count": y,
                        "without_total": m,
                        "with_pct": 100 * x / n,
                        "without_pct": 100 * y / m,
                        "gap": diff,
                        "lower": lo,
                        "upper": hi,
                    }
                )
    return pd.DataFrame(rows)


def threshold(counts, sizes, goal, control_overlap=0):
    """Smallest active overlap needed to leave at most goal extra responses per 100."""
    a, b = counts
    n, m = sizes
    if not (
        0 <= a <= n
        and 0 <= control_overlap <= b <= m
        and min(n, m) > 0
        and goal in (0, 5)
    ):
        raise ValueError("Counts or benchmark")
    return max(
        0, ceil(a - Fraction((b - control_overlap) * n, m) - Fraction(goal * n, 100))
    )


def switches(t, k, field, overlap):
    """Lower bound on off-diagonal records. The integer program checks attainability."""
    if overlap > t[field].sum():
        return None
    # If z cases are moved into assigned arm k, at least z safety records
    # change group. Beyond available seats, a non-case must move out too.
    # Leave space for all other arms' efficacy participants.
    own = t.loc[k]
    slack = min(
        own.treated - own.safety, (t.safety - t.mitt).sum() - (own.safety - own.mitt)
    )
    need = max(0, overlap - own[field])
    return int(need + max(0, need - slack))


def trial(t, field):
    return Trial(*(tuple(map(int, t[c])) for c in ["started", "safety", field]))


def compare(t):
    joint = []
    tipping = []
    for k in (0, 1):
        pair = k, CONTROL
        sizes = given(t, k, "started")
        for week in (24, 52):
            for serious in (False, True):
                response, field = outcomes(week, serious)
                f = trial(t, field)
                counts = given(t, k, response)
                common = {
                    "triple": t.group[k],
                    "week": week,
                    "event": "serious" if serious else "confirmed",
                }
                for cap in [0, None]:
                    # Relax treatment eligibility at these two endpoints, then independently
                    # prove both feasible with treatment and efficacy constraints in the tests.
                    r = bounds(f, pair, counts, cap)
                    joint.append(
                        dict(
                            **common,
                            groups="same" if cap == 0 else "unrestricted",
                            **{
                                key: r[key]
                                for key in [
                                    "min_a",
                                    "max_a",
                                    "n",
                                    "min_b",
                                    "max_b",
                                    "m",
                                    "low",
                                    "high",
                                    "outer_low",
                                    "outer_high",
                                ]
                            },
                        )
                    )
                for goal in (0, 5):
                    need = threshold(counts, sizes, goal)
                    changed = switches(t, k, field, need)
                    tipping.append(
                        dict(
                            **common,
                            goal_per_100=goal,
                            triple_overlap_needed=need,
                            all_cases=sum(f.event),
                            within_triple=f.event[k],
                            min_changes=changed,
                            possible=changed is not None,
                        )
                    )
    return pd.DataFrame(joint), pd.DataFrame(tipping).astype({"min_changes": "Int64"})


def run(check=True, cache=None, synopsis=None):
    t = inputs()
    exposure(t)
    if synopsis:
        verify_synopsis(synopsis, t)
    if cache:
        verify_pdfs(cache, t)
    joint, tips = compare(t)
    timing = t[
        [
            "group",
            "safety",
            "confirmed",
            "after_24",
            "in_both_windows",
            "only_after_24",
            "full_confirmed",
        ]
    ]
    tables = {
        "rates": margins(t),
        "timing": timing,
        "bounds": joint,
        "thresholds": tips,
    }
    for name, df in tables.items():
        save(OUT / (name + ".csv"), df, check)
    details = manifest()
    details["methods"] = {
        name: sha(HERE / (name + ".py"))
        for name in [
            "ethos_year",
            "completion_data",
            "inhaler_benefit_math",
            "inhaler_benefit_inputs",
        ]
    }
    details["output"] = {name: sha(OUT / (name + ".csv")) for name in tables}
    save(OUT / "sources.json", details, check)
    return tables


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--pdf-dir",
        type=Path,
        help="Folder with local copies of the paper and appendix",
    )
    p.add_argument(
        "--write",
        action="store_true",
        help="Refresh the saved results instead of verifying",
    )
    p.add_argument(
        "--synopsis",
        type=Path,
        help="Check person-years against the public study synopsis",
    )
    args = p.parse_args()
    run(not args.write, args.pdf_dir, args.synopsis)
