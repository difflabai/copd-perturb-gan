"""Replay the corrected source comparison against exactly the same observations."""

import argparse
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import comparable_score as sc
import comparable_outcomes as o
import comparable_search as search
import comparable_freeze as f
import correct_freeze as new
import correct_source as fix
from comparable_data import save, read, OUT

RESULT = fix.ROOT / "results"
BASE = sc.RESULT


@lru_cache(maxsize=32)
def forecasts(panel, frac):
    return read(new.forecast_file(panel, frac))


def route(path, v, check):
    # Only the predictions changed. Reuse outcomes from the original locations.
    return save(RESULT / Path(path).name, v, check)


def metrics(folder, kind):
    return read(OUT / folder / f"{kind}.csv.gz")


def same_rows(check):
    before = metrics(BASE, "scores")
    after = metrics(RESULT, "scores")
    keys = ["layout", "side", "test", "scope", "panel", "percent", "method"]
    keep = [*f.RAW, *[k for k in f.COMP if k != fix.OLD]]

    def unchanged(table):
        q = table[table.panel.isin(fix.PREVIOUS) | table.method.isin(keep)]
        return q.sort_values(keys).reset_index(drop=True)

    pd.testing.assert_frame_equal(unchanged(before), unchanged(after), check_exact=True)
    t = after.merge(
        before, on=keys, how="outer", validate="1:1", suffixes=("", "_before")
    )
    if (
        t.rows.isna().any()
        or not t.rows.eq(t.rows_before).all()
        or not t.warnings.eq(t.warnings_before).all()
    ):
        raise ValueError("Outcome or method changed")
    for k in ["brier", "hits", "average_precision"]:
        t[k + "_change"] = t[k] - t[k + "_before"]
    keep = t.method.isin(
        [
            *f.candidates("fitted"),
            *f.candidates("original"),
            fix.OLD,
            f.STACK,
            f.WITHOUT,
            f.SINGLE,
            "Curve",
        ]
    )
    z = t[keep][
        keys
        + [
            "rows",
            "warnings",
            "hits_before",
            "hits",
            "hits_change",
            "brier_before",
            "brier",
            "brier_change",
            "average_precision_before",
            "average_precision",
            "average_precision_change",
        ]
    ]
    save(RESULT / "correction.csv", z, check)


def overlap(pick, q):
    # IDs include drug, protocol and both levels. Two concentration guesses are different tests.
    keep = pick[pick.warning.eq(1)]
    other = q[q.warning.eq(1)]
    return {
        "same_drug": len(set(pick.key) & set(q.key)),
        "same_test": len(set(pick.id) & set(q.id)),
        "same_warning": len(set(keep.id) & set(other.id)),
        "unique_left": len(set(keep.id) - set(other.id)),
        "unique_right": len(set(other.id) - set(keep.id)),
    }


def shared(check):
    rows = []
    picks = metrics(RESULT, "picks")
    methods = [*f.candidates("fitted"), "Curve", f.WITHOUT, f.STACK]
    keys = ["layout", "side", "test", "scope", "panel"]
    for ident, q in picks[picks.method.isin(methods)].groupby(keys):
        now = dict(zip(keys, ident, strict=True))
        for i, m in enumerate(methods[:2]):
            first = q[q.method.eq(m)]
            a = forecasts(now["panel"], 100)
            a = a[a.test.eq(now["test"])]
            if now["layout"] == "split":
                a = a[a.id.isin(forecasts(f.AV, 100).id)]
            if now["scope"] == "within":
                a = a[a.within]
            for n in methods[i + 1 :]:
                second = q[q.method.eq(n)]
                if len(first) != 10 or len(second) != 10:
                    raise ValueError("Missing list")
                h = a.groupby("key")[[m, n]].max()
                # Distance of the changed drugs to each method's tenth-place score
                unique = sorted(set(first.key) ^ set(second.key))
                cut = h.apply(lambda x: x.nlargest(10).min())
                distance = (h.loc[unique] - cut).abs()
                rows.append(
                    {
                        **now,
                        "method": m,
                        "other": n,
                        **overlap(first, second),
                        "changed_drugs": len(unique),
                        "median_gap": np.median(distance.to_numpy())
                        if unique
                        else np.nan,
                        "max_gap": np.max(distance.to_numpy()) if unique else np.nan,
                        "range_left": cut[m],
                        "range_right": cut[n],
                    }
                )
    save(RESULT / "shared.csv", pd.DataFrame(rows), check)


def evaluate(check):
    new.frozen()
    for k in f.GROUPS:
        for side in [None] if k == f.FIRST else [None, *f.cells.HALF]:
            original = f.place(k, side) / "outcomes.csv"
            current = new.corrected_place(k, side) / "outcomes.csv"
            save(current, read(original), check)
            if current.read_bytes() != original.read_bytes():
                raise ValueError("Changed outcome")
    with (
        patch.object(sc, "forecasts", forecasts),
        patch.object(sc, "save", route),
        patch.object(o, "PRED", OUT / new.PRED),
    ):
        sc.evaluate(check)
    same_rows(check)
    shared(check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    search.worked()
    evaluate(p.parse_args().check)
