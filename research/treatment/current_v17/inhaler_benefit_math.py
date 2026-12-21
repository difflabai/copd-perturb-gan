"""Partial identification when response follows assignment and safety follows receipt."""

from dataclasses import dataclass
from fractions import Fraction

import numpy as np
from scipy.stats import beta


@dataclass(frozen=True)
class Trial:
    assigned: tuple[int, ...]
    safety: tuple[int, ...]
    event: tuple[int, ...]

    def __post_init__(self):
        a, b, c = self.assigned, self.safety, self.event
        if (
            len(a) < 2
            or len(a) != len(b)
            or len(a) != len(c)
            or any(type(v) is not int for v in (*a, *b, *c))
        ):
            raise ValueError("Use integer person counts")
        if any(
            not (n > 0 and n >= s >= p >= 0) for n, s, p in zip(a, b, c, strict=True)
        ):
            raise ValueError("Assignment limits")

    def radius(self, k, cap):
        # Move r cases from other safety columns to assigned arm k.
        # Beyond its unused capacity each move also displaces one non-case.
        if cap is None:
            cap = sum(self.assigned)
        if type(cap) is not int or cap < 0:
            raise ValueError("Invalid switch budget")
        spare = self.assigned[k] - self.safety[k]
        return min(
            sum(self.event) - self.event[k],
            cap,
            (cap + spare) // 2,
            self.assigned[k] - self.event[k],
        )

    def witness(self, k, cap):
        """Rows are assigned groups, columns are received groups. Last column is unrecorded."""
        r = self.radius(k, cap)
        event = np.diag(self.event)
        other = np.column_stack(
            [
                np.diag(np.subtract(self.safety, self.event)),
                np.subtract(self.assigned, self.safety),
            ]
        )
        left = r
        for j, p in enumerate(self.event):
            if j == k:
                continue
            take = min(left, p)
            event[k, j] += take
            event[j, j] -= take
            free = min(take, other[k, -1])
            other[k, -1] -= free
            other[j, -1] += free
            other[k, k] -= take - free
            other[j, k] += take - free
            left -= take
        return certify(self, k, cap, event, other)


def certify(trial, k, cap, event, other):
    n = len(trial.event)
    if (
        event.shape != (n, n)
        or other.shape != (n, n + 1)
        or any(
            not np.issubdtype(x.dtype, np.integer) or x.min() < 0
            for x in [event, other]
        )
    ):
        raise ValueError("Bad witness counts")
    joined = event + other[:, :-1]
    cost = int(joined.sum() - np.trace(joined))
    if not (
        np.array_equal(joined.sum(0), trial.safety)
        and np.array_equal(event.sum(0), trial.event)
        and np.array_equal(joined.sum(1) + other[:, -1], trial.assigned)
    ):
        raise ValueError("Margins")
    if event[k].sum() != trial.event[k] + trial.radius(k, cap) or (
        cap is not None and cost > cap
    ):
        raise ValueError("Infeasible or suboptimal")
    return cost, event, other


def extremes(trial, pair, responders, cap):
    a, b = pair
    if a == b or min(pair) < 0 or max(pair) >= len(trial.assigned):
        raise ValueError("Different assigned arms required")
    n, m = trial.assigned[a], trial.assigned[b]
    x, y = responders
    if any(type(v) is not int for v in responders) or not (0 <= x <= n and 0 <= y <= m):
        raise ValueError("Invalid response counts")
    lo, hi = [], []
    for k, other, r, s in [(a, b, x, y), (b, a, y, x)]:
        _cost, e, q = trial.witness(k, cap)
        max_events = int(e[k].sum())
        count = max(0, r - max_events)
        # In the opposing group all recorded cases can be nonresponders.
        if e[other].sum() + s > trial.assigned[other]:
            raise ValueError("Need alternate allocation for comparator")
        if count > q[k].sum():
            raise ValueError("Case mismatch")
        lo.append(count)
        hi.append(r)
    return {
        "min_a": lo[0],
        "max_a": hi[0],
        "min_b": lo[1],
        "max_b": hi[1],
        "n": n,
        "m": m,
        "low": float(100 * (Fraction(lo[0], n) - Fraction(hi[1], m))),
        "high": float(100 * (Fraction(hi[0], n) - Fraction(lo[1], m))),
    }


def interval(min_a, max_a, min_b, max_b, n, m, alpha=0.05):
    """Simultaneous one-sided Clopper-Pearson limits at the unknown true table."""
    if not 0 < alpha < 1 or not (
        0 <= min_a <= max_a <= n and 0 <= min_b <= max_b <= m and min(n, m) > 0
    ):
        raise ValueError("Invalid interval")

    def lower(q, d):
        return 0.0 if q == 0 else beta.ppf(alpha / 4, q, d - q + 1)

    def upper(q, d):
        return 1.0 if q == d else beta.isf(alpha / 4, q + 1, d - q)

    return {
        "outer_low": 100 * (lower(min_a, n) - upper(max_b, m)),
        "outer_high": 100 * (upper(max_a, n) - lower(min_b, m)),
    }


def bounds(trial, pair, responders, cap=None, missing=(0, 0)):
    if len(missing) != 2 or any(type(d) is not int or d < 0 for d in missing):
        raise ValueError("Invalid missing counts")
    x, y = responders
    left = extremes(trial, pair, (x, y + missing[1]), cap)
    right = extremes(trial, pair, (x + missing[0], y), cap)
    out = left | {k: right[k] for k in ["max_a", "min_b", "high"]}
    out.update(
        interval(**{k: out[k] for k in ["min_a", "max_a", "min_b", "max_b", "n", "m"]})
    )
    if not out["outer_low"] <= out["low"] <= out["high"] <= out["outer_high"]:
        raise ValueError("Bad limits")
    n, m = out["n"], out["m"]
    # Minimum extra active successes lost or control successes added one at a time.
    diff = max(0, out["min_a"] * m - out["max_b"] * n)
    out["more_active_harms"] = (diff + m - 1) // m
    out["more_control_responses"] = (diff + n - 1) // n
    return out


def compatible(n, per_thousand):
    """All integer numerators rounding to this percentage (one decimal, half up)."""
    if (
        type(n) is not int
        or n < 1
        or type(per_thousand) is not int
        or not 0 <= per_thousand <= 1000
    ):
        raise ValueError("Integer denominator and tenths of a percent required")
    return [
        i
        for i in range(n + 1)
        if (2 * per_thousand - 1) * n <= 2000 * i < (2 * per_thousand + 1) * n
    ]


def first_switch(trial, pair, responders, goal):
    for cap in range(2 * sum(trial.event) + 1):
        if extremes(trial, pair, responders, cap)["low"] <= goal:
            return cap
    return None
