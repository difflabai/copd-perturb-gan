"""Recover panel observations for the fixed retests. Never relabel an unknown as clear."""

import argparse
from pathlib import Path
import os

import numpy as np
import pandas as pd

import comparable_cells as c
import comparable_data as d
import comparable_freeze as f
import comparable_targets as target
from comparable_data import read, save, OUT
import sanger as sa

RESULT = Path("results")
FEATURES = ["ptc", "n_ptc", "lung_ptc", "bone_ptc"]
RAW = [*target.DESIGN, *FEATURES]
TAGS = [
    "id",
    "test",
    "key",
    "source",
    "prism_level",
    "level",
    "name",
    "family",
    "peak",
    "within",
]
PRED = OUT / "predictions"
BOTH = "whole"


def results(study, side):
    return RESULT / f"cells-{study}-{side}.csv"


def sanger():
    a = target.control(read("sanger_results.csv.gz"))
    return a.rename(columns={"n": "n_ptc", "A549": "lung_ptc", "THP1": "bone_ptc"})[RAW]


def label(v):
    valid = v.notna()
    if not np.isfinite(v[valid]).all():
        raise ValueError("Invalid result")
    return v.lt(80).astype(float).where(valid)


def prep(x):
    s = x.copy()
    s["warning"] = label(s.ptc)
    s["outcome"] = s.warning.map({1.0: "pass", 0.0: "fail"}).fillna("unknown")
    return s


def same(a, b, keys, columns):
    a = a.sort_values(keys).reset_index(drop=True)
    b = b.sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(a[keys], b[keys], check_exact=True)
    for k in columns:
        np.testing.assert_allclose(
            a[k], b[k], rtol=1e-12, atol=1e-12, equal_nan=True, err_msg=k
        )


def whole():
    q = read(PRED / "earlier_100.csv.gz")[TAGS]
    a = read("observations.csv")
    v = a.loc[a.test.eq(d.FIRST), RAW]
    b = pd.concat([v, sanger()], ignore_index=True)
    t = prep(q.merge(b, on=target.DESIGN, how="left", validate="1:1"))
    if len(t) != 1505 or not t.id.is_unique:
        raise ValueError("Full test layout")
    same(t[t.test.ne(d.OTHER)], a, ["id", "test"], [*FEATURES, "warning"])
    return t


def recover(series, folder, check):
    f.frozen()
    p = c.plates(folder, series, "listed")
    lines = read(OUT / c.DIR / "lines.csv")
    t = c.attach(p, lines)
    table = c.subset(series, "listed")
    keys = [*sa.RUN, "level"]
    agg = d.endpoints(p).rename(columns={"CONC": "level"})
    all_lines = table.merge(
        agg, on=keys, how="left", validate="1:1", suffixes=("_layout", "")
    )
    ref = sanger()
    same(
        all_lines,
        all_lines[target.DESIGN]
        .merge(ref, on=target.DESIGN, validate="1:1")
        .rename(columns={"n_ptc": "n"}),
        target.DESIGN,
        ["n", "ptc"],
    )
    if not (all_lines.n == all_lines.n_layout).all():
        raise ValueError("Panel coverage changed")
    h = []
    for side in c.HALF:
        z = c.by_half(table, t, side)
        z.loc[~z.n.ge(100), "ptc"] = np.nan
        out = prep(z[[*d.KEY, "ptc", "n"]].rename(columns={"n": "n_ptc"}))
        save(results(series, side), out, check)
        h.append(out.n_ptc.fillna(0).to_numpy())
    np.testing.assert_array_equal(sum(h), all_lines.n)
    print(series, len(table), "validated full and split records", flush=True)


def halves(side):
    q = read(PRED / f"{side}_100.csv.gz")[TAGS]
    x = pd.concat([read(OUT / results(i, side)) for i in d.PHASE], ignore_index=True)
    t = q.merge(x[[*d.KEY, "ptc", "n_ptc"]], on=d.KEY, how="left", validate="1:1")
    if (
        len(t) != len(c.cases())
        or not t.id.is_unique
        or set(t.test) != {d.SECOND, d.OTHER}
    ):
        raise ValueError("Lost split rows")
    return prep(t)


def agreed(a, b):
    # Positive agreement 2*shared / (positive calls in A + positive calls in B).
    x = a.merge(b, on="id", suffixes=("_A", "_B"), how="outer", validate="1:1")
    if not x.test_A.equals(x.test_B) or not x.key_A.equals(x.key_B):
        raise ValueError("Mismatched halves")
    rows = []
    for k, q in x.groupby("test_A"):
        obs = q[q.warning_A.notna() & q.warning_B.notna()]
        a = obs.warning_A.astype(bool)
        b = obs.warning_B.astype(bool)
        n = (a & b).sum()
        rows.append(
            {
                "test": k,
                "size": len(q),
                "unknown": len(q) - len(obs),
                "both": n,
                "only_A": (a & ~b).sum(),
                "only_B": (~a & b).sum(),
                "neither": (~a & ~b).sum(),
                "agreement": (a == b).mean(),
                "positive": 2 * n / (a.sum() + b.sum())
                if a.sum() + b.sum()
                else np.nan,
                "median_abs_diff": (obs.ptc_A - obs.ptc_B).abs().median(),
            }
        )
    return pd.DataFrame(rows)


def pair_report(q, external):
    # All matched concentrations, including measurements without an eligible PRISM input.
    a = q.merge(
        read("blood.csv")[["key", "peak", "lower_reference"]],
        how="left",
        on="key",
        validate="m:1",
    )
    for side in ("low", "high"):
        dose = side + "_test"
        x = external[RAW].rename(
            columns={"level": dose, **{k: side + "_" + k for k in FEATURES}}
        )
        a = a.merge(x, on=[*target.DESIGN[:2], dose], how="left", validate="m:1")
        a[side + "_line"] = np.select(
            [a.disease.eq("copd"), a.disease.eq("osteo")],
            [a[side + "_lung_ptc"], a[side + "_bone_ptc"]],
            default=np.nan,
        )
        for k in ("ptc", "line"):
            a[side + "_" + k + "_warning"] = label(a[side + "_" + k])
    for k in ("ptc", "line"):
        obs = a[["low_" + k + "_warning", "high_" + k + "_warning"]]
        a[k + "_pair"] = a.matched & obs.notna().all(axis=1)
        # Any hit has priority, including a single observed result in an incomplete pair.
        a[k + "_flag"] = obs.eq(1).any(axis=1)
    m = a[["high", "high_test", "low", "low_test"]].max(axis=1)
    a["both_in_range"] = a.matched & m.le(a.peak)
    a["both_lower"] = a.matched & m.le(a.lower_reference)
    return a


def summary(a):
    by = ["disease", "key"]
    fields = [
        "name",
        "family",
        "low",
        "high",
        "under_peak",
        "earlier_warning",
        "direct_open",
        "peak",
        "lower_reference",
    ]
    q = a.groupby(by, as_index=False)[fields].first()
    for k in [
        "ptc_pair",
        "ptc_flag",
        "line_pair",
        "line_flag",
        "both_in_range",
        "both_lower",
    ]:
        q = q.merge(a.groupby(by, as_index=False)[k].any(), on=by, validate="1:1")
    clear = a.ptc_pair & a.both_in_range
    z = (
        a.assign(covered=clear, with_line=clear & a.line_pair)
        .groupby(by, as_index=False)[["covered", "with_line"]]
        .any()
    )
    q = q.merge(z, on=by, validate="1:1")
    q["review"] = q.earlier_warning | q.ptc_flag | q.line_flag
    q["still_open"] = q.direct_open & ~q.review & q.under_peak
    q["rechecked"] = q.still_open & q.covered
    return q


def pairs(check):
    t = target.locked()
    other = target.outside()
    s = sanger()
    layout = pd.concat([x[target.DESIGN] for x in (other, s)], ignore_index=True)
    pd.testing.assert_frame_equal(
        t, target.nearest(target.inventory(), layout), check_exact=True
    )
    external = pd.concat([other, s], ignore_index=True)
    old = read("observations.csv")
    same(
        old,
        old[target.DESIGN].merge(external, on=target.DESIGN, validate="1:1"),
        target.DESIGN,
        FEATURES,
    )
    z = pair_report(t, external)
    save(RESULT / "pairs.csv", z, check)
    save(RESULT / "by_question.csv", summary(z), check)


def combine(check):
    f.frozen()
    v = {BOTH: whole(), **{side: halves(side) for side in c.HALF}}
    save(RESULT / "agreement.csv", agreed(v["A"], v["B"]), check)
    for side, a in v.items():
        save(RESULT / f"observed-{side}.csv", a, check)
        for k, x in a.groupby("test"):
            root = f.place(k, None if side == BOTH else side)
            save(root / "outcomes.csv", x[["id", "outcome"]], check)
    pairs(check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--series", type=int, choices=d.PHASE)
    a = p.parse_args()
    if a.series:
        recover(a.series, Path(os.environ["PRISM"]), a.check)
    else:
        combine(a.check)
