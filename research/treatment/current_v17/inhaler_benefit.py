"""Bound the group gap using individual counts only where the denominator is identified."""

import argparse
import json
from fractions import Fraction

import pandas as pd

from inhaler_benefit_inputs import HERE, LOCK, P, frozen, save, sha
from inhaler_benefit_math import Trial, bounds, compatible, first_switch

FILES = [
    "ranges.csv",
    "switches.csv",
    "witnesses.csv",
    "rounding.csv",
    "replication.json",
]
RESULT = P / "evaluation.json"
ETH = ["BGF320", "BGF160", "GFF", "BFF"]


def trial(t, field):
    return Trial(*(tuple(map(int, t[col])) for col in ["started", "safety", field]))


def witness(p, arm, cap):
    value, e, b = p.witness(arm, cap)
    return {
        "extreme": ETH[arm],
        "cost": value,
        "events": e.tolist(),
        "other": b.tolist(),
    }


def curve(p, pair, responses):
    caps = [0, 1, 5, 10, 20, 24, 25, 26, 30, 40, 50, 75, 100, 150, 200, 250, 300, None]
    rows = []
    for cap in caps:
        results = bounds(p, pair, responses, cap)
        rows.append({"allowed": cap if cap is not None else "unrestricted", **results})
    return rows


def gaps(t):
    if list(t.group) != ETH:
        raise ValueError("Wrong trial order")
    rows = []
    tables = []
    paths = []
    for field in ["confirmed", "serious_confirmed"]:
        q = trial(t, field)
        for a, b in [(0, 2), (1, 2), (0, 3)]:
            pair = a, b
            for grade in ["responders", "policy"]:
                if t[grade].iloc[[a, b]].isna().any():
                    continue
                x, y = responses = tuple(map(int, t[grade].iloc[[a, b]]))
                if field == "confirmed" and pair == (0, 2):
                    paths.extend(
                        [r | {"grade": grade} for r in curve(q, pair, responses)]
                    )
                for cap in [0, None]:
                    for extrapolate in (
                        [False, True] if grade == "responders" else [False]
                    ):
                        missing = (
                            tuple(map(int, (t.started - t.efficacy).iloc[[a, b]]))
                            if extrapolate
                            else (0, 0)
                        )
                        info = {
                            "event": field,
                            "first": ETH[a],
                            "second": ETH[b],
                            "grade": grade,
                            "switches": "none" if cap == 0 else "unrestricted",
                            "unmeasured": extrapolate,
                        }
                        r = bounds(q, pair, responses, cap, missing)
                        rows.append(
                            dict(
                                **info,
                                response_a=x,
                                response_b=y,
                                unknown_a=missing[0],
                                unknown_b=missing[1],
                                **r,
                                below_five=first_switch(
                                    q, pair, (x, y + missing[1]), 5
                                ),
                                below_zero=first_switch(
                                    q, pair, (x, y + missing[1]), 0
                                ),
                            )
                        )
        for i in range(4):
            for cap in [0, 24, 25, None]:
                row = witness(q, i, cap)
                tables.append(
                    {
                        "case": field,
                        "cap": cap if cap is not None else "unrestricted",
                        **{
                            k: json.dumps(v, separators=(",", ":"))
                            if isinstance(v, list)
                            else v
                            for k, v in row.items()
                        },
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(paths), pd.DataFrame(tables)


def rounding(g):
    checks = []
    for r in g.itertuples():
        if pd.isna(r.reported_tenths):
            continue
        x = compatible(r.efficacy, int(r.reported_tenths))
        if not pd.isna(r.responders) and r.responders not in x:
            raise ValueError("Percentages disagree")
        checks.append(
            {
                "trial": r.trial,
                "group": r.group,
                "denominator": r.efficacy,
                "reported_percent": r.reported_tenths / 10,
                "compatible": "|".join(map(str, x)) if x else "none",
            }
        )
    return pd.DataFrame(checks)


def possible(n, p):
    for k in range(1, n + 1):
        for x in compatible(k, p):
            yield k, x


def matches(n, x, m, y, d):
    return (2 * d - 1) * n * m <= 20000 * (x * m - y * n) < (2 * d + 1) * n * m


def kronos(t):
    # These are consistency diagnostics only. No imputed numerator is graded.
    n, m = t.efficacy.iloc[:2].to_numpy(int).tolist()
    a, b = t.reported_tenths.iloc[:2].astype(int).tolist()
    if (n, m, a, b) != (639, 625, 497, 437):
        raise ValueError("Unexpected denominators")
    left = list(possible(n, a))
    right = list(possible(m, b))
    r = [(u, x, v, y) for u, x in left for v, y in right if matches(u, x, v, y, 606)]
    if not r:
        raise ValueError("No compatible sensitivity analysis")
    # Scale the published percentage intervals to the displayed denominators
    # only to stress the additional no-switch assumption. No integer claims.
    z = trial(t, "confirmed")
    n1, n2 = z.assigned[:2]
    hi = 100 * (
        Fraction((2 * a + 1) * n, 2000 * n1)
        - Fraction((2 * b - 1) * m - 2000 * z.event[1], 2000 * n2)
    )
    low = 100 * (
        Fraction((2 * a - 1) * n - 2000 * z.event[0], 2000 * n1)
        - Fraction((2 * b + 1) * m, 2000 * n2)
    )
    all_low = low - 100 * Fraction(sum(z.event) - z.event[0], n1)
    all_hi = hi + 100 * Fraction(sum(z.event) - z.event[1], n2)
    return {
        "compatible_pairs": len(r),
        "largest_total": max(i + k for i, j, k, l in r),
        "largest_active": max(i for i, j, k, l in r),
        "max_comparator": max(k for i, j, k, l in r),
        "no_switch_rate_stress": [float(low), float(hi)],
        "unrestricted_rate_stress": [float(all_low), float(all_hi)],
        "confirmed": "unknown",
    }


def receipt():
    return {
        str(f.relative_to(HERE)): sha(f)
        for f in [
            LOCK,
            HERE / "inhaler_benefit.py",
            HERE / "inhaler_benefit_math.py",
            *[P / name for name in FILES],
        ]
    }


def archived():
    frozen()
    save(RESULT, receipt(), True)
    return (
        pd.read_csv(P / FILES[0]),
        pd.read_csv(P / FILES[1]),
        json.loads((P / FILES[-1]).read_text()),
    )


def run(check):
    t = frozen()
    a = t[t.trial.eq("ETHOS")]
    b = t[t.trial.eq("KRONOS")].reset_index(drop=True)
    output = [*gaps(a), rounding(t), kronos(b)]
    for f, y in zip(FILES, output, strict=True):
        save(P / f, y, check)
    save(RESULT, receipt(), check)
    r, _c, g = archived()
    print(
        r[(r.event == "confirmed") & ~r.unmeasured][
            [
                "first",
                "second",
                "grade",
                "switches",
                "low",
                "high",
                "outer_low",
                "outer_high",
                "below_five",
                "below_zero",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(g)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
