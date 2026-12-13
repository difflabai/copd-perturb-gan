"""Conditional bounds on the number of first events from printed risk tables."""

import argparse
import math
from itertools import pairwise
from pathlib import Path

from pantheon import ARM, TICKS, N, require, source, store

TOTAL = {"placebo": 641, "NAC": 497}


def interval(n, r, start, end):
    # start and end are reading ranges on survival, not incidence.
    require(
        n >= r > 0 and 0 < start[0] <= start[1] <= 1 and 0 < end[0] <= end[1] <= 1,
        "Survival limits",
    )
    q_low = max(r / n, end[0] / start[1])
    q_high = min(1.0, end[1] / start[0])
    require(q_low <= q_high + 1e-12, "Risk set too large or probability rose")
    bottom = r * (1 / q_high - 1)
    top = n * (1 - q_low)
    require(math.ceil(bottom - 1e-7) <= math.floor(top + 1e-7), "No compatible integer")
    return max(0, math.floor(bottom)), min(n - r, math.ceil(top))


def limits(rows, audit, arm, factor):
    a = next(q for q in audit if q["arm"] == arm and q["event"] == 1)
    first = [q for q in rows if q["arm"] == arm and q["event"] == 1]
    require([v["day"] for v in first] == list(TICKS[1:]), "Missing time")
    stroke = a["vertical_stroke_probability"]
    limits = [(0, N, (1.0, 1.0))]
    for w in first:
        smin = max(0.0, 1 - w["high"] - (factor - 1) * stroke)
        smax = min(1.0, 1 - w["low"] + (factor - 1) * stroke)
        limits.append((w["day"], w["at_risk"], (smin, smax)))
    lower = upper = 0
    log = []
    for (day, n, s), (follow, r, t) in pairwise(limits):
        lo, hi = interval(n, r, s, t)
        lower += lo
        upper += hi
        log.append(
            {
                "arm": arm,
                "strokes": factor,
                "start": day,
                "end": follow,
                "n": n,
                "r": r,
                "s_min": s[0],
                "s_max": s[1],
                "t_min": t[0],
                "t_max": t[1],
                "low": lo,
                "high": hi,
            }
        )
    more = min(N, upper + limits[-1][1])
    cap = min(more, math.ceil(N * (a["end_risk"] + factor * stroke)))
    require(lower <= cap, "Incompatible totals")
    return log, {
        "arm": arm,
        "strokes": factor,
        "lower": lower,
        "upper_through_360": upper,
        "with_end": cap,
        "without_end": more,
        "last_day": 360 * (a["x_end"] - a["x_0"]) / (a["x_360"] - a["x_0"]),
        "last_risk": a["end_risk"],
    }


def run(pdf, write):
    raw, audit = source(pdf, TICKS[1:])
    intervals = []
    arms = []
    answer = []
    for factor in [1, 2]:
        group = {}
        for arm in ARM:
            log, z = limits(raw, audit, arm, factor)
            intervals += log
            arms.append(z)
            group[arm] = z
        diff = TOTAL["placebo"] - TOTAL["NAC"]
        for tail in ("with_end", "without_end"):
            first_max = group["placebo"][tail] - group["NAC"]["lower"]
            first_min = group["placebo"]["lower"] - group["NAC"][tail]
            answer.append(
                {
                    "strokes": factor,
                    "assumption": tail,
                    "gap": diff,
                    "first_min": first_min,
                    "first_max": first_max,
                    "later_min": diff - first_max,
                    "later_max": diff - first_min,
                    "fraction_min": (diff - first_max) / diff,
                    "fraction_max": (diff - first_min) / diff,
                }
            )
    store("intervals", intervals, write)
    store("limits", arms, write)
    store("counts", answer, write)
    for row in answer:
        print(row)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.pdf, args.write)
