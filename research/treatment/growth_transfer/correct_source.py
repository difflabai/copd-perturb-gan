"""Restore the missing lab flags in component three while replaying every other input."""

import argparse
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import comparable_cells as cells
import comparable_freeze as f
import comparable_half as half
import comparable_inputs as ci
import comparable_search as search
import model
from comparable_data import KEY, OUT, read, save

ROOT = Path("source")
CHANGED = ("matched", "disjoint", *cells.HALF)
PREVIOUS = ("earlier", "distinct")
OLD = ci.COMP[2]
ORIG = ["log", "displacement", "legacy", "next"]
EXTRA = ["Sanger", "GDSC1-a-3", "GDSC1-s-3", "GDSC1-s-NA", "GDSC2-Glo-4"]
REPAIR = "7e3d6874224cbf27d353b1f73920993756d8b011"


def size(panel):
    return [100] if panel in cells.HALF else list(ci.sizes(panel))


def tool(panel):
    return ROOT / original_subdir(panel) if panel in CHANGED else original_subdir(panel)


def logistic(t, x, tr, te, add_labs):
    train = t.iloc[tr]
    if (
        not len(te)
        or set(t.family.iloc[te]) & set(train.family)
        or not train.role.eq("development").all()
    ):
        raise ValueError("Invalid training rows")
    w = model.sample_weights(train)
    cols = ORIG
    standardized = model.standardize(x.to_numpy(), tr, w)
    if add_labs:
        lab = standardized[:, x.columns.get_indexer(EXTRA)]
        if not set(EXTRA) <= set(x):
            raise ValueError("Missing new source")
        if x.Sanger.iloc[tr].sum() > 0:
            cols = [*ORIG, *EXTRA]
        elif np.any(lab):
            raise ValueError("New source without training variation")
    if not set(cols) <= set(x):
        raise ValueError("Lost original feature")
    design = standardized[:, x.columns.get_indexer(cols)]
    reg = LogisticRegression(C=1.0, max_iter=1500, solver="lbfgs", tol=1e-7)
    reg.fit(design[tr], train.warning.to_numpy(dtype=float), sample_weight=w)
    return reg.predict_proba(design[te])[:, 1]


def component(panel, frac):
    if panel in cells.HALF:
        table, n = half.prepare(panel)
    else:
        table, n = ci.setup(panel)
    x, _ = ci.features(table, panel)
    train = np.flatnonzero(table.cv.ge(0) & table.order.lt(round(n * frac / 100)))
    hold = np.flatnonzero(table.cv.eq(-1))
    z = read(OUT / original_subdir(panel) / f"inputs_{frac}.csv.gz")
    union = np.r_[train, hold]
    pd.testing.assert_frame_equal(
        z[["test", *KEY]],
        table.iloc[union][["test", *KEY]].reset_index(drop=True),
        check_exact=True,
    )
    a = np.full((len(table), 2), np.nan)
    for fold in range(6):
        keep = table.cv.to_numpy()[train] == fold
        tr, te = (train[~keep], train[keep]) if fold < 5 else (train, hold)
        a[te, 0] = logistic(table, x, tr, te, False)
        a[te, 1] = logistic(table, x, tr, te, panel != "earlier")
    base, fixed = a[union].T
    np.testing.assert_allclose(z[OLD], base, atol=1e-12, rtol=0)
    if panel in PREVIOUS:
        np.testing.assert_array_equal(base, fixed)
        fixed = z[OLD].to_numpy()
    if not np.isfinite(fixed).all():
        raise ValueError("Unknown forecast")
    return z[["test", *KEY, OLD]].assign(corrected=fixed)


def prepare(check):
    f.frozen()
    records = []
    for panel in (*PREVIOUS, *CHANGED):
        for frac in size(panel):
            t = component(panel, frac)
            if panel in CHANGED:
                save(tool(panel) / f"third_{frac}.csv.gz", t, check)
            for name, q in t.groupby("test"):
                diff = (q.corrected - q[OLD]).abs()
                records.append(
                    dict(
                        panel=panel,
                        percent=frac,
                        test=name,
                        rows=len(q),
                        changed=int((diff > 1e-12).sum()),
                        max_difference=diff.max(),
                    )
                )
            print(panel, frac, round(records[-1]["max_difference"], 5), flush=True)
    save(ROOT / "audit.csv", pd.DataFrame(records), check)


# Retain bound functions for loading the original masked data when the
# generator is called with a patched data source.
original_source = ci.source
original_half = half.source
original_subdir = f.subdir


@lru_cache(maxsize=12)
def source(panel, frac):
    if panel in cells.HALF:
        with patch.object(ci, "source", original_source):
            dev, test = original_half(panel)
    else:
        dev, test = original_source(panel, frac)
    if panel in PREVIOUS:
        return dev, test
    t = read(OUT / tool(panel) / f"third_{frac}.csv.gz")

    def updated(rows, vals):
        cols = ["test", *KEY, OLD]
        pd.testing.assert_frame_equal(
            rows[cols], vals[cols].reset_index(drop=True), check_exact=True
        )
        return rows.assign(**{OLD: vals.corrected.to_numpy()})

    return updated(dev, t.iloc[: len(dev)]), updated(test, t.iloc[len(dev) :])


def jobs():
    for panel in CHANGED:
        for frac in size(panel):
            for form in search.FORMS:
                for seed in search.SEEDS:
                    yield panel, frac, form, seed


def run(job, check):
    panel, frac, form, seed = job
    training = source(panel, frac)
    with patch.object(ci, "source", return_value=training):
        search.run((tool(panel), frac, form, seed), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    m = p.add_mutually_exclusive_group(required=True)
    m.add_argument("--prepare", action="store_true")
    m.add_argument("--worker", nargs=2, type=int, metavar=("INDEX", "COUNT"))
    p.add_argument("--check", action="store_true")
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    search.worked()
    if args.prepare:
        prepare(args.check)
    else:
        i, n = args.worker
        if not 0 <= i < n:
            raise ValueError("Worker index")
        f.frozen()
        if not search.control(True, False):
            raise ValueError("Artificial control failed")
        for job in list(jobs())[i::n]:
            path = search.archive(tool(job[0]), *job[1:])
            if not args.check and args.resume and (OUT / path).exists():
                search.load(path)
                print("Retaining", path, flush=True)
            else:
                run(job, args.check)
