"""Estimate the cost and blind spots of requiring two positive donors."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from source import emit, entries, read

CUT = 1.96
DONORS = ["donor1", "donor2a"]
RETEST = "repurchase_increased_growth"
LARGER = "increased_bronchosphere_area"
COLONY = "increased_colony_formation"


def table():
    t = entries()
    v = read("../growth/observed.csv")
    if len(v) != 15 or v.entry.duplicated().any() or not v.entry.isin(t.entry).all():
        raise ValueError("Repurchase list")
    np.testing.assert_allclose(
        t.set_index("entry").loc[v.entry, DONORS], v[DONORS], rtol=0, atol=1e-10
    )
    x = t.merge(
        v[["entry", RETEST, LARGER, COLONY]], on="entry", how="left", validate="1:1"
    ).fillna("")
    for name in [RETEST, LARGER, COLONY]:
        x[name] = x[name].map(
            {True: 1.0, False: 0.0, "True": 1.0, "False": 0.0, "": np.nan}
        )
    x["both"] = x[DONORS].min(axis=1).gt(CUT)
    x["either"] = x[DONORS].max(axis=1).gt(CUT)
    x["mean_hit"] = x[DONORS].mean(axis=1).gt(CUT)
    x["either_low"] = x[DONORS].min(axis=1).lt(-CUT)
    x["both_low"] = x[DONORS].max(axis=1).lt(-CUT)
    if x[RETEST].notna().sum() != 15 or x[DONORS].isna().any().any():
        raise ValueError("Lost data")
    return x


def chance(n, h, k, x):
    return float(hypergeom.sf(x - 1, n, h, k))


def next_measurement(x):
    rows = []
    for name, other in (DONORS, DONORS[::-1]):
        z = x.sort_values([name, "entry"], ascending=[False, True])
        for budget in [5, 10, "all positives", "measure everyone"]:
            k = (
                int(z[name].gt(CUT).sum())
                if budget == "all positives"
                else len(z)
                if budget == "measure everyone"
                else budget
            )
            a = z.iloc[:k]
            rows.append(
                {
                    "first": name,
                    "second": other,
                    "rule": budget,
                    "entries": len(x),
                    "second_tests": k,
                    "tests": len(x) + k,
                    "second_saved": len(x) - k,
                    "two_hits": int(a.both.sum()),
                    "two_missed": int(z.both.sum() - a.both.sum()),
                    "second_positive": int(a[other].gt(CUT).sum()),
                    "second_missed": int(
                        z[other].gt(CUT).sum() - a[other].gt(CUT).sum()
                    ),
                    "missed_mean": int(x.mean_hit.sum() - a.mean_hit.sum()),
                    "missed_fresh": int(x[RETEST].sum() - a[RETEST].sum()),
                    "unconfirmed_skipped": int(z.iloc[k:][RETEST].isna().sum()),
                    "missed_low": int(z.either_low.sum() - a.either_low.sum()),
                    "missed_low_in_other": int(
                        z[other].lt(-CUT).sum() - a[other].lt(-CUT).sum()
                    ),
                    "chance": chance(len(z), z.both.sum(), k, a.both.sum()),
                }
            )
    return pd.DataFrame(rows)


def fresh(x):
    known = x[x[RETEST].notna()].copy()
    known["minimum"] = known[DONORS].min(axis=1)
    known["average"] = known[DONORS].mean(axis=1)
    rows = []
    for metric in [*DONORS, "minimum", "average"]:
        z = known.sort_values([metric, "entry"], ascending=[False, True])
        for k in [5, 10, 15]:
            a = z.iloc[:k]
            rows.append(
                {
                    "rule": metric,
                    "picks": k,
                    "entries": len(known),
                    "fresh": int(a[RETEST].sum()),
                    "organoid_growth": int(a[LARGER].sum()),
                    "organoid_unknown": int(a[LARGER].isna().sum()),
                    "colony_growth": int(a[COLONY].sum()),
                    "colony_unknown": int(a[COLONY].isna().sum()),
                    "chance": chance(len(z), z[RETEST].sum(), k, a[RETEST].sum()),
                    "selected": "|".join(a.entry),
                }
            )
    return pd.DataFrame(rows)


def run(check=False):
    x = table()
    a = next_measurement(x)
    b = fresh(x)
    emit("paired.csv", x, check)
    emit("cost.csv", a, check)
    emit("fresh.csv", b, check)
    print(
        len(x),
        x[["both", "either", "mean_hit", "either_low", "both_low"]].sum().to_dict(),
        int(x.loc[x.both, RETEST].sum()),
    )
    print(
        a[a.rule == "all positives"][
            [
                "first",
                "second_tests",
                "second_saved",
                "two_hits",
                "second_missed",
                "missed_mean",
                "missed_low_in_other",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
