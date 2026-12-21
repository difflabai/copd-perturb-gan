"""Bounds on repeat episodes using only counts per day. No participant linkage."""

import argparse

import events
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from survival import ARMS, HERE, read_time, save, workbook

TOLERANCE = (1, 2, 7, 14)


def counts(a):
    z = np.asarray(a)
    if (
        z.ndim != 1
        or not len(z)
        or not np.issubdtype(z.dtype, np.integer)
        or (z < 0).any()
    ):
        raise ValueError("A daily count must be a nonnegative integer")
    return z.astype(np.int64)


def check(a, b, c):
    a, b, c = map(counts, (a, b, c))
    if (
        a.shape != b.shape
        or a.shape != c.shape
        or a.sum() != (b + c).sum()
        or (np.cumsum(a - b - c) < 0).any()
    ):
        raise ValueError("These dates cannot describe nested first episodes")
    return a, b, c


def first_limits(a, b, c):
    """a = broader events. b = nested events. c = broader events with no nested event.

    At day d, previously unconsumed events can cover at most their number
    of first nested events on d. For the maximum, use all same-day overlap.
    Censoring can use any spare event through d. The carry after d is fixed,
    so choices made today cannot change a later day's limits.
    """
    a, b, c = check(a, b, c)
    prior = np.r_[0, np.cumsum(a - b - c)[:-1]]
    return int(np.maximum(0, b - prior).sum()), int(np.minimum(a, b).sum())


def independent(a, b, c):
    """Independent integer transport of day counts. No identities or row order."""
    a, b, c = check(a, b, c)
    if not b.sum():
        return 0, 0
    src = np.flatnonzero(a)
    dest = np.flatnonzero(b)
    day = np.r_[dest, np.flatnonzero(c)]
    supply = np.r_[a[src], b[dest], c[c > 0]]
    i, j = np.where(src[:, None] <= day)
    cost = ((src[i] == day[j]) & (j < len(dest))).astype(float)
    edges = len(i)
    m = coo_matrix(
        (np.ones(2 * edges), (np.r_[i, len(src) + j], np.tile(np.arange(edges), 2))),
        shape=(len(supply), edges),
    ).tocsc()

    def solve(sign):
        r = milp(
            sign * cost,
            integrality=1,
            bounds=Bounds(0, np.inf),
            constraints=LinearConstraint(m, supply, supply),
            options={"mip_rel_gap": 0.0},
        )
        if not r.success or not np.allclose(np.rint(r.x), r.x, rtol=0, atol=1e-6):
            raise ValueError("Optimization failed")
        flow = np.rint(r.x).astype(int)
        if (flow < 0).any() or not np.array_equal(m @ flow, supply):
            raise ValueError("Incorrect daily balance")
        return int(cost @ flow)

    return solve(1), solve(-1)


def overlap(a, b, window):
    """Earliest possible match first. Ignore censoring to give a safe upper limit."""
    a, b = map(counts, (a, b))
    if type(window) != int or window < 0 or len(b) != len(a):
        raise ValueError("Invalid tolerance")
    i = j = total = 0
    while i < len(a) and j < len(b):
        if not a[i] or i + window < j:
            i += 1
        elif not b[j] or j + window < i:
            j += 1
        else:
            n = min(a[i], b[j])
            total += n
            a[i] -= n
            b[j] -= n
    return int(total)


def histograms(broad, narrow):
    if set(broad.arm) != {0, 1} or set(narrow.arm) != {0, 1}:
        raise ValueError("Check arm codes")
    length = int(max(broad.day.max(), narrow.day.max())) + 1
    for k in (0, 1):

        def hist(d, flag, k=k):
            group = d[(d.arm == k) & (d.event == flag)]
            return np.bincount(group.day, minlength=length)

        # Participants without a broad event must also be censored for
        # the nested outcome on the same day under shared follow-up.
        yield check(hist(broad, 1), hist(narrow, 1), hist(narrow, 0) - hist(broad, 0))


def burden(broad, narrow, people, first_nested, lo, hi):
    if (
        not 0 <= lo <= hi <= first_nested <= people <= broad
        or not first_nested <= narrow <= broad
    ):
        raise ValueError("Invalid nesting")
    fixed = broad - narrow - people
    if fixed + hi < 0:
        raise ValueError("Not enough less severe episodes")
    return max(0, fixed + lo), fixed + hi


def run(write=False):
    w = workbook()
    rows = list(w["Figure 4"].values)
    w.close()
    n = events.populations(rows, 2)
    overall = {e: events.counts(rows, 3 + i) for e, i in events.ROW.items()}
    other = {
        "medication": events.counts(rows, 32) + events.counts(rows, 36),
        "smoking": events.counts(rows, 39) + events.counts(rows, 43),
    }
    if (
        n.tolist() != [460, 464]
        or other["medication"].tolist() != [314, 257]
        or other["smoking"].tolist() != [533, 517]
    ):
        raise ValueError("Reassess the discrepant totals")
    d = {k: read_time(k) for k in overall}
    first = {k: np.bincount(a.arm[a.event == 1]) for k, a in d.items()}
    prior = pd.read_csv(HERE / "counts.csv")
    for k, block in d.items():
        q = prior[prior.endpoint.eq(k)].set_index("type")[
            ["control_count", "NAC_count"]
        ]
        if (
            not np.array_equal(q.loc["first"], first[k])
            or not np.array_equal(q.loc["all episodes"], overall[k])
            or not np.array_equal(np.bincount(block.arm), n)
        ):
            raise ValueError("Earlier totals differ")
    timing = []
    limits = []
    sensitivity = []
    for broad, narrow in [("treated", "severe"), ("all", "treated")]:
        variants = {"reported": (overall[broad], overall[narrow])}
        if broad == "treated":
            variants["medication subtotal"] = (other["medication"], overall[narrow])
        else:
            variants.update(
                {
                    "medication subtotal": (overall[broad], other["medication"]),
                    "smoking subtotal": (other["smoking"], overall[narrow]),
                }
            )
        byarm = []
        hist = list(histograms(d[broad], d[narrow]))
        for k, (a, b, c) in enumerate(hist):
            low, high = first_limits(a, b, c)
            if (low, high) != independent(a, b, c) or high != overlap(a, b, 0):
                raise ValueError("Integer solution disagrees")
            checks = {
                "counts only": (0, int(b.sum())),
                "same date": (low, high),
                "allow ties": (0, high),
            }
            checks.update(
                {
                    f"within {j} day" + ("s" if j != 1 else ""): (0, overlap(a, b, j))
                    for j in TOLERANCE
                }
            )
            byarm.append(checks)
            for name, (lo, hi) in checks.items():
                timing.append(
                    {
                        "endpoint": broad,
                        "subset": narrow,
                        "arm": ARMS[k],
                        "restriction": name,
                        "first": a.sum(),
                        "first_subset": b.sum(),
                        "no_subset": c.sum(),
                        "minimum": lo,
                        "maximum": hi,
                    }
                )
        for name, (total, sub) in variants.items():
            for restriction in byarm[0]:
                (pl, ph), (al, ah) = [
                    burden(
                        total[k],
                        sub[k],
                        first[broad][k],
                        first[narrow][k],
                        *byarm[k][restriction],
                    )
                    for k in (0, 1)
                ]
                low = 100 * (al / n[1] - ph / n[0])
                high = 100 * (ah / n[1] - pl / n[0])
                extra = max(0, int((pl * n[1] + n[0] - 1) // n[0] - ah))
                if restriction == "allow ties" and broad == "treated":
                    a, b, _ = hist[1]
                    target = int((pl * n[1] + n[0] - 1) // n[0]) - (
                        total[1] - sub[1] - first[broad][1]
                    )
                    days = (
                        next(
                            (j for j in range(len(a)) if overlap(a, b, j) >= target),
                            None,
                        )
                        if target <= b.sum()
                        else None
                    )
                    sensitivity.append(
                        {
                            "source": name,
                            "maximum": int(np.minimum(a, b).sum()),
                            "needed": target,
                            "available": int(b.sum()),
                            "minimum_window": days,
                        }
                    )
                limits.append(
                    {
                        "endpoint": broad,
                        "subset": narrow,
                        "source": name,
                        "restriction": restriction,
                        "placebo_min": pl,
                        "placebo_max": ph,
                        "NAC_min": al,
                        "NAC_max": ah,
                        "low_per100": low,
                        "high_per100": high,
                        "additional_NAC_to_include_zero": extra,
                    }
                )
    results = pd.DataFrame(limits)
    save("tipping.csv", pd.DataFrame(sensitivity), write)
    save("timing.csv", pd.DataFrame(timing), write)
    save("episode_ranges.csv", results, write)
    print(results[results.endpoint.eq("treated")].round(3).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    run(**vars(cli.parse_args()))
