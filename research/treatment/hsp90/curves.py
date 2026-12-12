"""Test the predeclared low-dose consistency rule. No exposure interpolation."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from curve_input import SERIES, panel, raw_curve
from background import STUDIES
from patient import groups
from airway_input import HERE, CORE, save, arm, matrix
from paired_stats import unit, summary
from tissue import ACTIVE, SAMPLES
from responses import opposition
import itertools
# isort: on


def grouped(doses):
    """1% tolerance at each nominal set, with no chain of small increments."""
    anchor = None
    y = []
    for value in doses:
        if not value > 0 or (y and value < y[-1]):
            raise ValueError("Concentration order")
        if anchor is None or value > 1.01 * anchor:
            anchor = float(value)
        y.append(anchor)
    return np.asarray(y)


def flanks(g, level):
    if g.anchor.duplicated().any() or not np.isfinite(level) or level <= 0:
        raise ValueError("Bad exposure grid")
    q = g.set_index("anchor").sort_index()
    low, high = q[q.index <= level], q[q.index >= level]
    out = {}
    statuses = []
    for name, r in (("low", low.tail(1)), ("high", high.head(1))):
        if r.empty:
            statuses.append("unknown")
            continue
        value = r.iloc[0]
        out[name] = r.index[0]
        for c in ["A549", "panel"]:
            t = value[c]
            out[name + "_" + c] = t
            if pd.isna(t) or (c == "panel" and value.lines < 100):
                statuses.append("unknown")
            else:
                statuses.append("pass" if t > 0.8 else "fail")
    # No interpolation or extrapolation by the closest available observation.
    out["growth_check"] = (
        "fail" if "fail" in statuses else "unknown" if "unknown" in statuses else "pass"
    )
    return out


def collapse(t):
    """A nominal exposure is consistent only if every run meets each rule."""
    rows = []
    for (k, name), p in t.groupby(["key", "name"]):
        p = p.sort_values(["pert_dose", "sig_id"]).copy()
        p["group"] = grouped(p.pert_dose)
        for a, z in p.groupby("group"):
            y = z.pert_dose.max()
            # Round-to-one runs cannot establish a submicromolar effect.
            tested = y < 0.99
            checks = set(z.growth_check)
            growth = (
                "fail"
                if "fail" in checks
                else "unknown"
                if "unknown" in checks
                else "pass"
            )
            airway = bool(z.weakest.gt(0).all())
            human = bool(z.under_il13.gt(0).all())
            rows.append(
                {
                    "key": k,
                    "name": name,
                    "low": a,
                    "high": y,
                    "runs": len(z),
                    "eligible": tested,
                    "minimum_airway": z.weakest.min(),
                    "minimum_human": z.under_il13.min(),
                    "growth": growth,
                    "airway": airway,
                    "human": human,
                    "status": (
                        "outside"
                        if not tested
                        else "fail"
                        if not (airway and human)
                        else growth
                    ),
                }
            )
    return pd.DataFrame(rows)


def adjacency(k, p):
    status = p.status[p.eligible].to_list()
    pairs = list(itertools.pairwise(status))
    yes = sum(i == j == "pass" for i, j in pairs)
    maybe = sum("fail" not in (i, j) for i, j in pairs)
    return {
        "key": k,
        "levels": len(status),
        "confirmed": yes,
        "possible": maybe,
        "decision": "check" if yes else "unknown" if maybe or not pairs else "hold",
    }


def compare(data, write):
    q = panel()
    meta, signals = raw_curve(q, False, False)
    growth = pd.read_csv(HERE / "curve_growth.csv", float_precision="round_trip")
    growth = growth[growth.screen.eq("PRISM secondary")]
    t = meta[meta.key.isin(SERIES)].copy().reset_index(drop=True)
    x = signals.loc[t.sig_id]
    t = t.join(
        pd.DataFrame(
            [flanks(growth[growth.key.eq(r.key)], r.pert_dose) for r in t.itertuples()]
        )
    )
    direct = pd.read_csv(
        CORE / "direction.csv",
        float_precision="round_trip",
        keep_default_na=False,
        na_values=[""],
    )
    challenge = pd.read_csv(
        HERE / "challenge.csv",
        float_precision="round_trip",
        keep_default_na=False,
        na_values=[""],
    )
    np.testing.assert_array_equal(x.columns, direct.gene)
    np.testing.assert_array_equal(x.columns, challenge.gene)
    t["copd"] = opposition(x.values, direct.direct.values)
    t["il13"] = opposition(x.values, challenge.il13_minus_vehicle.values)
    strata = []
    for study, exposure, pos, neg in groups(data):
        if study not in STUDIES:
            continue
        use = x.columns[direct.direct.notna()].intersection(pos.columns)
        col = study + "_" + exposure
        if len(use) < 500:
            raise ValueError("Insufficient genes")
        t[col] = unit(x[use]) @ unit((pos[use].mean() - neg[use].mean()).values)
        strata.append(col)
    if len(strata) != 4 or not t[strata].notna().all().all():
        raise ValueError("Insufficient strata")
    t["weakest"] = t[strata].min(axis=1)
    human = np.log2(matrix(data / "hsp90", True) + 1)
    use = x.columns.intersection(human.columns)
    if len(use) != 971:
        raise ValueError("Landmarks")
    rows = []
    for state, col in [(ACTIVE, "under_il13"), ("drug alone", "alone")]:
        b, h, l = SAMPLES[state]
        change = (arm(human, b, h) - arm(human, b, l))[use].values
        for scale, y in [
            ("cosine", unit(change)),
            ("projection", change - change.mean(1, keepdims=True)),
        ]:
            r = summary(pd.DataFrame(y @ unit(x[use]).T, columns=t.sig_id))
            rows.append(r.reset_index().assign(state=state, scale=scale))
            if scale == "cosine":
                t[col] = r["mean"].to_numpy()
    save(HERE / "curve_people.csv", pd.concat(rows, ignore_index=True), write)
    save(HERE / "curves.csv", t, write)
    doses = collapse(t)
    verdict = pd.DataFrame(
        [adjacency(k, doses[doses.key == k]) for k in sorted(SERIES)]
    )
    verdict = verdict.merge(q[["key", "name"]], on="key", validate="1:1")
    save(HERE / "levels.csv", doses, write)
    save(HERE / "adjacent.csv", verdict, write)
    print(verdict.to_string(index=False))
    print(
        doses[doses.eligible][
            ["name", "low", "minimum_airway", "minimum_human", "growth", "status"]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    compare(args.root, args.write)
