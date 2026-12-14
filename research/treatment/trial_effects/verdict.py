"""Translate an adjudicated contrast into the frozen, endpoint-specific lookup label."""

import math
import re
from decimal import Decimal

ALPHA = Decimal("0.05")


def p_test(p):
    if not p:
        return None
    m = re.fullmatch(
        r"(<=|>=|<|>|=)?((?:[0-9]*[.])?[0-9]+(?:[eE][-+]?[0-9]+)?)",
        p.strip().replace(" ", "").replace("≤", "<=").replace("≥", ">="),
    )
    if m is None:
        raise ValueError("Unrecognized P")
    op, value = m.groups()
    a = Decimal(value)
    if not 0 <= a <= 1 or (a == 0 and op == "<") or (a == 1 and op == ">"):
        raise ValueError("Impossible P")
    if op in (None, "="):
        return a < ALPHA
    if op in (">", ">="):
        return False if a >= ALPHA else None
    return True if a < ALPHA or (a == ALPHA and op == "<") else None


def decision(
    *, favors, scale, order, estimate, low="", high="", two_sided_p="", unresolved=False
):
    """Only matching two-sided 95% intervals or two-sided P values belong here.

    Direction describes the clinical endpoint on its original scale. Estimate
    and interval retain source order. Ratio is first divided by second and
    difference is first minus second. Never use untested differences as passes.
    """
    if favors not in {"higher", "lower"} or order not in {"active", "placebo"}:
        raise ValueError("Invalid effect orientation")
    if scale not in {"ratio", "difference"}:
        raise ValueError("Scale")
    null = float(scale == "ratio")
    if (low == "") != (high == ""):
        raise ValueError("Need a two-sided interval")
    sig = p_test(two_sided_p)
    if estimate == "":
        if low != "":
            raise ValueError("Interval without estimate")
        return "unknown"
    sign = (1 if favors == "higher" else -1) * (1 if order == "active" else -1)
    if any(
        not math.isfinite(float(x)) or (scale == "ratio" and float(x) < 0)
        for x in (estimate, low, high)
        if x != ""
    ):
        raise ValueError("Impossible value")
    better = sign * (float(estimate) - null) > 0
    if low != "":
        if not float(low) <= float(estimate) <= float(high):
            raise ValueError("Estimate outside interval")
        excludes = float(low) > null or float(high) < null
        if sig is not None and sig != excludes:
            return "unknown"
        sig = excludes
    if unresolved or sig is None:
        return "unknown"
    return "pass" if better and sig else "fail"
