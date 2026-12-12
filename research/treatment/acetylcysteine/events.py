"""Distinguish first from additional attacks in the public randomized study."""

import argparse
import re

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

from survival import (
    ARMS,
    BLOCKS,
    HERE,
    HORIZONS,
    km,
    lookup,
    metrics,
    read_time,
    save,
    workbook,
)

# Supplementary Figures 1 and 2, including every comparison.
PUBLISHED = {
    "all": (0.98, 0.81, 1.18, 0.841),
    "treated": (0.85, 0.67, 1.07, 0.159),
    "severe": (0.95, 0.64, 1.40, 0.782),
    "withdrawal": (0.92, 0.73, 1.17, 0.51),
}
ROW = {"all": 0, "treated": 1, "severe": 2}
LABELS = (
    "breathlessness",
    "symptoms",
    "airflow",
    "medication",
    "ever smoked",
    "prior attack",
)


def cox(d):
    """Single treatment coefficient, tied event sets handled with Efron's approximation."""
    time = np.sort(d.loc[d.event == 1, "day"].unique())
    at_risk = []
    count = []
    for t in time:
        fail = d.arm[(d.event == 1) & (d.day == t)].to_numpy()
        risk = d.arm[d.day >= t].to_numpy()
        r = np.bincount(risk, minlength=2)
        g = np.bincount(fail, minlength=2)
        for j in range(len(fail)):
            at_risk.append(r - g * (j / len(fail)))
        count.extend(fail)
    if not count:
        raise ValueError("No events")
    a = np.asarray(at_risk)

    def terms(beta):
        u = a[:, 1] * np.exp(beta)
        p = u / (a[:, 0] + u)
        return sum(count) - p.sum(), np.sum(p * (1 - p))

    beta = brentq(lambda b: terms(b)[0], -30, 30, xtol=1e-14)
    se = 1 / np.sqrt(terms(beta)[1])
    return (
        np.exp(beta),
        np.exp(beta - 1.96 * se),
        np.exp(beta + 1.96 * se),
        2 * norm.sf(abs(beta) / se),
    )


def one(day, event):
    if max(day) < max(HORIZONS):
        raise ValueError("Insufficient time")
    return metrics(km(day, event))


def describe(d, label, n=5000):
    hr, low, high, p = cox(d)
    ref = PUBLISHED[label]
    c = {
        "endpoint": label,
        "hr": hr,
        "low": low,
        "high": high,
        "p": p,
        "printed_hr": ref[0],
        "printed_low": ref[1],
        "printed_high": ref[2],
        "printed_p": ref[3],
    }
    if label == "withdrawal" and d.groupby("arm").event.sum().tolist() != [161, 151]:
        raise ValueError("Check dropout coding")
    rng = np.random.default_rng(5419)
    points = []
    draws = []
    counts = []
    curves = []
    for flag, arm in enumerate(ARMS):
        a = d[d.arm == flag]
        z = a.day.to_numpy()
        e = a.event.to_numpy()
        points.append(one(z, e))
        samples = rng.integers(0, len(z), (n, len(z)))
        draws.append(pd.DataFrame([one(z[j], e[j]) for j in samples]))
        cur = km(z, e)
        for t in np.arange(0, 701):
            curves.append(
                {
                    "endpoint": label,
                    "arm": arm,
                    "day": t,
                    "risk": 1 - lookup(cur, t),
                    "at_risk": int((z >= t).sum()),
                }
            )
        r = {
            "endpoint": label,
            "arm": arm,
            "people": len(a),
            "first": int(e.sum()),
            "max_time": int(z.max()),
        }
        for t in HORIZONS:
            events = ((z <= t) & (e == 1)).sum()
            unknown = ((z < t) & (e == 0)).sum()
            r.update(
                {
                    f"before{t}": events,
                    f"censored_before{t}": unknown,
                    f"risk_set{t}": (z >= t).sum(),
                    f"minimum{t}": events / len(a),
                    f"maximum{t}": (events + unknown) / len(a),
                }
            )
        counts.append(r)
    out = []
    for k in points[0]:
        ref, value = points[0][k], points[1][k]
        b = draws[1][k] - draws[0][k]
        l, h = np.quantile(b, [0.025, 0.975])
        r = {
            "endpoint": label,
            "metric": k,
            "placebo": ref,
            "NAC": value,
            "difference": value - ref,
            "low": l,
            "high": h,
        }
        if k.startswith("risk"):
            t = k.removeprefix("risk")
            r["worst_lower"] = counts[1]["minimum" + t] - counts[0]["maximum" + t]
            r["worst_upper"] = counts[1]["maximum" + t] - counts[0]["minimum" + t]
        out.append(r)
    return counts, out, c, curves


def rr(value):
    match = re.fullmatch(r"([.0-9]+)\s*\(([.0-9]+)-([.0-9]+)\)", value.strip())
    if not match:
        raise ValueError("Unrecognized interval " + value)
    a, l, h = map(float, match.groups())
    if not 0 < l < a < h:
        raise ValueError("Invalid relative risk")
    return a, l, h


def combine(first, second):
    point = first[0] / second[0]
    se = np.sqrt(
        sum(((np.log(a[2]) - np.log(a[1])) / 3.92) ** 2 for a in (first, second))
    )
    return (
        point,
        point * np.exp(-1.96 * se),
        point * np.exp(1.96 * se),
        2 * norm.sf(abs(np.log(point)) / se),
    )


def holm(ps):
    if not np.isfinite(ps).all() or min(ps) < 0 or max(ps) > 1:
        raise ValueError("Invalid probability")
    order = np.argsort(ps)
    q = np.zeros(len(ps))
    q[order] = np.minimum(
        1, np.maximum.accumulate(np.asarray(ps)[order] * np.arange(len(ps), 0, -1))
    )
    return q


def counts(rows, j):
    a = rows[j]
    if a[0].strip().lower() not in ("total", "of moderate or severe", "of severe"):
        raise ValueError("Unexpected count field")
    return np.array([int(a[4]), int(a[1])])


def populations(rows, j):
    return np.array([int(rows[j][col].strip().removeprefix("N=")) for col in (5, 2)])


def partitions(rows):
    audits = []
    interactions = []
    for i, key in enumerate(LABELS):
        a = 6 + 8 * i
        b = a + 4
        ns = [populations(rows, j) for j in (a, b)]
        if not np.array_equal(ns[0] + ns[1], populations(rows, 2)):
            raise ValueError("Subgroup denominators differ")
        for name, position in ROW.items():
            total = counts(rows, 3 + position)
            first, second = (counts(rows, t + 1 + position) for t in (a, b))
            for j, arm in enumerate(ARMS):
                audits.append(
                    {
                        "split": key,
                        "endpoint": name,
                        "arm": arm,
                        "overall": total[j],
                        "first": first[j],
                        "second": second[j],
                        "extra": first[j] + second[j] - total[j],
                    }
                )
        f, s = (rr(rows[j + 2][7]) for j in (a, b))
        v, l, h, p = combine(f, s)
        interactions.append(
            {
                "split": key,
                "first": rows[a][0].strip(),
                "second": rows[b][0].strip(),
                "first_n": ns[0].sum(),
                "second_n": ns[1].sum(),
                "first_rr": f[0],
                "first_low": f[1],
                "first_high": f[2],
                "second_rr": s[0],
                "second_low": s[1],
                "second_high": s[2],
                "ratio": v,
                "low": l,
                "high": h,
                "p": p,
            }
        )
    scores = pd.DataFrame(interactions)
    scores["holm"] = holm(scores.p)
    return scores, pd.DataFrame(audits)


def decompose(table, rows):
    out = []
    for label, k in ROW.items():
        sample = table.loc[table.endpoint.eq(label)].set_index("arm").loc[list(ARMS)]
        n = sample.people.to_numpy()
        first = sample["first"].to_numpy()
        all_events = counts(rows, 3 + k)
        if not np.array_equal(n, populations(rows, 2)) or (first > all_events).any():
            raise ValueError("Not comparable")
        for name, x in [
            ("all episodes", all_events),
            ("first", first),
            ("additional", all_events - first),
        ]:
            rate = 100 * x / n
            out.append(
                {
                    "endpoint": label,
                    "type": name,
                    "control_count": x[0],
                    "NAC_count": x[1],
                    "control_per100": rate[0],
                    "NAC_per100": rate[1],
                    "difference_per100": rate[1] - rate[0],
                }
            )
    return pd.DataFrame(out)


def run(write):
    if not (HERE / "forecasts.csv").exists():
        raise ValueError("Missing committed forecasts")
    w = workbook()
    rows = list(w["Figure 4"].values)
    w.close()
    tab, audits = partitions(rows)
    info = []
    estimates = []
    hrs = []
    profiles = []
    for endpoint in BLOCKS:
        print(endpoint, flush=True)
        sample, stats, comparison, curves = describe(read_time(endpoint), endpoint)
        info.extend(sample)
        estimates.extend(stats)
        hrs.append(comparison)
        profiles.extend(curves)
    units = pd.DataFrame(info)
    report = pd.DataFrame(estimates)
    compare = pd.DataFrame(hrs)
    trails = pd.DataFrame(profiles)
    totals = decompose(units, rows)
    for name, frame in [
        ("contrasts", report),
        ("participants", units),
        ("hazards", compare),
        ("counts", totals),
        ("splits", audits),
        ("interactions", tab),
        ("curves", trails),
    ]:
        save(name + ".csv", frame, write)
    for frame in [
        compare,
        report,
        totals,
        tab.drop(columns=["first", "second"]),
        audits.loc[audits.extra != 0],
    ]:
        print(frame.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
