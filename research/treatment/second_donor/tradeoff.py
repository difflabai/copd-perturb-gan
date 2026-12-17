"""Post-hoc trade-offs around the two-sided growth screen. Preserve unknowns."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from pairs import CUT, DONORS, RETEST, table
from source import emit, read


def scenarios(t):
    rows = []
    losses = []
    for first, second in [DONORS, DONORS[::-1]]:
        a, b = t[first], t[second]
        options = [
            ("positive", a > CUT),
            ("two sided", a.abs() > CUT),
            ("one SD", a.abs() > 1),
            ("half SD", a.abs() > 0.5),
            ("all", a.notna()),
        ]
        for rule, s in options:
            rest = ~s
            known = t.either_low & ((a < -CUT) | s)
            unseen = (b < -CUT) & rest
            hidden = unseen & (a >= -CUT)
            top = int(t.both[s].sum())
            k = int(s.sum())
            confirmed = int(t.loc[s, RETEST].sum())
            other = rest.sum()
            audit = min(int(np.ceil(other * 0.1)), other)
            miss = hidden.sum()
            rows.append(
                {
                    "first": first,
                    "second": second,
                    "rule": rule,
                    "first_tests": len(t),
                    "second_tests": k,
                    "total": len(t) + k,
                    "saved": len(t) - k,
                    "retained_hits": top,
                    "missed_hits": t.both.sum() - top,
                    "retained_fresh": confirmed,
                    "skipped_fresh_unknown": int(t.loc[rest, RETEST].isna().sum()),
                    "second_only_positive": int(((b > CUT) & rest & (a <= CUT)).sum()),
                    "low_in_any": int(t.either_low.sum()),
                    "known_low": int(known.sum()),
                    "hidden_low": int(hidden.sum()),
                    "second_low_unmeasured": int(unseen.sum()),
                    "both_low_observed": int((t.both_low & s).sum()),
                    "audit_ten_percent": audit,
                    "chance_find_any_hidden": 0
                    if not miss
                    else float(hypergeom.sf(0, other, miss, audit)),
                }
            )
            for j in t.index[rest & (b.abs() > CUT)]:
                losses.append(
                    {
                        "first": first,
                        "rule": rule,
                        "entry": t.at[j, "entry"],
                        "observed": a.at[j],
                        "skipped": b.at[j],
                        "negative_already_known": bool(a.at[j] < -CUT),
                        "new_warning": bool(hidden.at[j]),
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(losses)


def coverage():
    x = read("identity.csv")
    t = table()
    a = t.merge(x, left_on="entry", right_on="name", validate="1:1")
    if len(a) != 1277:
        raise ValueError("Labels lost")
    for col in ["listed", "verified", "previous", "repeat_labels"]:
        a[col] = a.key.map(read("compounds.csv").set_index("key")[col]).where(a.used)
    z = read("coverage.csv").set_index("key")
    a["rna"] = a.key.map(z.near).isin([True]) & a.used
    a["exact_level"] = a.key.map(z.exact).isin([True]) & a.used
    a["multiple"] = a.entry.isin(read("multiple.csv").entry)
    pools = {
        "all labels": a.name.ne(""),
        "previous labels": a.earlier,
        "retained": a.used & a.earlier,
        "new": a.used & ~a.earlier,
        "current": a.used,
        "two sources": a.used & a.two_sources,
        "parent copies": a.used | a.multiple,
        "near": a.rna,
        "exact level": a.exact_level,
        "two-source near": a.rna & a.two_sources,
        "matched product": a.listed.isin([True]),
        "verified": a.verified.isin([True]),
        "verified near": a.verified.isin([True]) & a.rna,
        "new near": a.rna & ~a.earlier,
    }
    data = []
    for name, mask in pools.items():
        u = a[mask]
        data.append(
            {
                "panel": name,
                "n": len(u),
                "dual": int(u.both.sum()),
                "fresh": int(u[RETEST].sum()),
                "missing_fresh": int(u[RETEST].isna().sum()),
                "larger": int(u.increased_bronchosphere_area.sum()),
                "missing_size": int(u.increased_bronchosphere_area.isna().sum()),
                "low": int(u.either_low.sum()),
            }
        )
    return a, pd.DataFrame(data)


def run(check=False):
    a, b = scenarios(table())
    t, c = coverage()
    emit("options.csv", a, check)
    emit("missed.csv", b, check)
    emit("counts.csv", c, check)
    cols = [
        "entry",
        "donor1",
        "donor2a",
        "both",
        "mean_hit",
        RETEST,
        "increased_bronchosphere_area",
        "increased_colony_formation",
        "earlier",
        "used",
        "reason",
        "multiple",
        "rna",
        "verified",
    ]
    emit("all_signals.csv", t[t.either][cols].sort_values("entry"), check)
    return a, b, c


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    a, b, c = run(p.parse_args().check)
    print(
        a.loc[
            a["first"] == "donor1",
            ["rule", "second_tests", "retained_hits", "hidden_low", "known_low"],
        ].to_csv(index=False)
    )
