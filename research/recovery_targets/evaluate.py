"""Bound admission or death and the value of a fixed treatment allocation."""

import itertools
import json
from functools import cache

import pandas as pd
from common import ROOT, overlap, participants, validation, write
from scipy.stats import beta

SHA = "b9b0d099c8c54c3ab9263884a79d38e463f9a779803a30060b28d22bf2d19fac"


@cache
def interval(e, n, cells):
    tail = 0.05 / (2 * cells)
    return (
        0.0 if e == 0 else beta.ppf(tail, e, n - e + 1),
        1.0 if e == n else beta.isf(tail, e + 1, n - e),
    )


def union_bounds(e, deaths, n):
    if not 0 <= min(e, deaths) <= max(e, deaths) <= n:
        raise ValueError("Invalid marginal counts")
    return max(e, deaths), min(n, e + deaths)


def feasible_counts(high, low, outside, deaths):
    """Additional deaths can fall among admissions or anyone outside validation."""
    eh, nh = high
    el, nl = low
    for x in range(min(nh - eh, deaths) + 1):
        for y in range(min(nl - el, deaths - x) + 1):
            if deaths - x - y <= eh + el + outside:
                yield eh + x, el + y


def possibilities(part, full_n, deaths):
    (eh, nh), (el, nl) = [
        (int(s.event.sum()), len(s))
        for s in [part[part.priority], part[~part.priority]]
    ]
    if min(nh, nl) == 0:
        raise ValueError("Empty priority stratum")
    rows = []
    for hi, low in feasible_counts((eh, nh), (el, nl), full_n - nh - nl, deaths):
        diff = hi / nh - low / nl
        lh, uh = interval(hi, nh, 4)
        ll, ul = interval(low, nl, 4)
        rows.append(
            {
                "high": hi,
                "low": low,
                "events": hi + low,
                "selected_rate": hi / nh,
                "enrichment": hi / nh - (hi + low) / (nh + nl),
                "difference": diff,
                "lower": lh - ul,
                "upper": uh - ll,
            }
        )
    return pd.DataFrame(rows)


def main():
    d = participants()
    published = json.loads((ROOT / "mortality.json").read_text())
    counts = {}
    published_counts = pd.read_csv(ROOT / "cost_table.csv").set_index(
        ["arm", "period"], verify_integrity=True
    )
    sources = []
    for arm, name in [(0, "usual_care"), (1, "high_flow")]:
        part = d[d.arm == arm]
        deaths = int(published[name]["deaths"])
        if len(part) != published[name]["randomized"]:
            raise ValueError("Mortality and admission denominators differ")
        counts[arm] = (len(part), int(part.event.sum()), deaths)
        for period, admissions, days in [
            ("baseline", part.prev_admissions, part.prev_days),
            ("study", part.admissions, part.days),
        ]:
            for source, values in [
                (
                    "released workbook",
                    (admissions.gt(0).sum(), admissions.sum(), days.sum()),
                ),
                (
                    "Milne Table 3",
                    published_counts.loc[
                        (arm, period),
                        ["people_admitted", "admissions", "hospital_days"],
                    ],
                ),
            ]:
                patients, total, duration = map(int, values)
                sources.append(
                    {
                        "source": source,
                        "period": period,
                        "arm": arm,
                        "randomized": len(part),
                        "people_admitted": patients,
                        "admissions": total,
                        "hospital_days": duration,
                    }
                )
    write("source_comparison", sources)
    comparisons = []
    for source, rows in (
        pd.DataFrame(sources).query('period == "study"').groupby("source")
    ):
        arms = rows.set_index("arm")
        ranges = [
            union_bounds(
                int(arms.loc[arm, "people_admitted"]), counts[arm][2], counts[arm][0]
            )
            for arm in (0, 1)
        ]
        for c, a in itertools.product(*(range(lo, hi + 1) for lo, hi in ranges)):
            n0, n1 = counts[0][0], counts[1][0]
            lc, uc = interval(c, n0, 2)
            la, ua = interval(a, n1, 2)
            comparisons.append(
                {
                    "source": source,
                    "control": c,
                    "active": a,
                    "reduction": c / n0 - a / n1,
                    "lower": lc - ua,
                    "upper": uc - la,
                    "extra_active_only_to_erase_benefit": max(0, c - a),
                }
            )
    write("cohort_bounds", comparisons)
    scores = []
    policies = []
    for method, ranks in validation(d, SHA):
        results = [
            possibilities(ranks[ranks.arm == arm], counts[arm][0], counts[arm][2])
            for arm in (0, 1)
        ]
        c, a = results
        ref = ranks[ranks.arm == 0]
        scores.append(
            {
                "method": method,
                "reference": len(ref),
                "selected": int(ref.priority.sum()),
                "shortfalls_min": c.events.min(),
                "shortfalls_max": c.events.max(),
                "captured_min": c.high.min(),
                "captured_max": c.high.max(),
                "enrichment_min": c.enrichment.min(),
                "enrichment_max": c.enrichment.max(),
            }
        )
        q = ranks.priority.mean()
        factor = q * (1 - q)
        policies.append(
            {
                "method": method,
                "capacity": q,
                "control_allocations": len(c),
                "active_allocations": len(a),
                "gain_min": factor * (c.difference.min() - a.difference.max()),
                "gain_max": factor * (c.difference.max() - a.difference.min()),
                "lower": factor * (c.lower.min() - a.upper.max()),
                "upper": factor * (c.upper.max() - a.lower.min()),
            }
        )
    write("priority", scores)
    write("allocation", policies)

    overlap(d, SHA)


if __name__ == "__main__":
    main()
