"""Adjudicate the archived cell-state forecasts against the same measurement rules."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lincs"))
from evaluate import (
    OUTCOMES,
    intervals,
    learning,
    observed,
    omit,
    overlap,
    report,
    results,
)

from features import METHODS, ROUND, Bench, folders, register, write_or_check

PRIMARY = "chem_separate"


def outcomes(root, main, write):
    unique = main[["id", "slot"]].drop_duplicates().copy()
    assert unique.id.is_unique
    unique["outcome"] = np.select(
        [unique.slot == 1, unique.slot == 0], ["pass", "fail"], default="unknown"
    )
    path = root.parents[1] / "rounds" / ROUND / "outcomes.csv"
    write_or_check(path, unique[["id", "outcome"]].sort_values("id"), write)


def measures(t):
    out = report(t)
    errors = {}
    for r, g in t.groupby("rule"):
        if r in METHODS:
            errors[r] = (g.score - g.target).abs().mean()
    out["mae_score"] = out.rule.map(errors)
    return out


def paired(t):
    # Reuse exactly the same bootstrap by giving the prespecified method
    # the internal name expected by the paired resampling helper.
    assert "mix" not in set(t.rule)
    x = t.copy()
    x["rule"] = x.rule.replace({PRIMARY: "mix"})
    scores = intervals(x)
    scores = scores[scores.reference.eq("mix")].copy()
    scores["reference"] = PRIMARY
    scores["rule"] = scores.rule.replace({"mix": PRIMARY})
    return scores


def error_table(d, y):
    rows = []
    for r, g in y.groupby("rule"):
        if r not in METHODS:
            continue
        for name in OUTCOMES[d]:
            err = (g[name] - g["seen_" + name]).dropna()
            rows.append(
                {
                    "rule": r,
                    "outcome": name,
                    "n": len(err),
                    "mae": err.abs().mean(),
                    "rmse": np.sqrt(err.pow(2).mean()),
                    "bias": err.mean(),
                }
            )
    return pd.DataFrame(rows)


def cross(root, matched):
    comp = pd.read_csv(root.parent / "lincs/performance.csv")
    baseline = comp[comp.variant.eq("main")].copy()
    z = measures(matched)
    for name in ("structure", "mean", "structure3"):
        x = z[z.rule.eq(name)]
        y = baseline[baseline.rule.eq(name)]
        for k in ("readable", "families", "hits", "unknown", "ap", "mae_score"):
            np.testing.assert_allclose(
                x[k], y[k], rtol=1e-8, atol=1e-10, equal_nan=True
            )
    out = pd.concat(
        [z.assign(panel="state"), baseline.assign(panel="lincs")], ignore_index=True
    )
    return out[
        [
            "panel",
            "rule",
            "pool",
            "readable",
            "positives",
            "families",
            "ap",
            "ap_ties",
            "hits",
            "hit_families",
            "unknown",
            "suppressed",
            "mae_score",
        ]
    ]


def evaluate(d, root, write):
    table = pd.read_csv(root / "predictions.csv", dtype={"number": str})
    register(d, root, table[table.variant.eq("main")], False)
    truth = observed(Bench.build(d, root))
    full = table.merge(truth, on=["key", "number"], validate="m:1")
    assert len(full) == len(table)
    full = results(d, full)
    groups = dict(tuple(full.groupby("variant", sort=False)))
    main = groups["main"]
    if d == "osteo":
        for t in [0.6, 0.8]:
            groups[f"cutoff_{t}"] = results(d, main, t)
        x = main[~main.mts_warning].copy().sort_values(["rule", "rank"])
        if x.key.nunique() >= 5:
            x["rank"] = x.groupby("rule").cumcount() + 1
            x["selected"] = x["rank"] <= 5
            groups["preserved_MTS"] = x
    perf = pd.concat(
        [measures(g).assign(variant=k) for k, g in groups.items()], ignore_index=True
    )
    write_or_check(root / "observed.csv", truth, write)
    write_or_check(root / "performance.csv", perf, write)
    write_or_check(root / "intervals.csv", paired(main), write)
    write_or_check(root / "slots.csv", main[main.selected], write)
    write_or_check(root / "errors.csv", error_table(d, main), write)
    write_or_check(root / "matched.csv", cross(root, groups["matched"]), write)
    write_or_check(root / "overlap.csv", overlap(main), write)
    write_or_check(root / "omitted.csv", omit(main), write)
    curves = learning(d, root, truth, main)
    # Only compare continuous scores for models predicting the corresponding readout.
    small = pd.read_csv(root / "subsamples.csv.gz").merge(
        truth, on="key", validate="m:1"
    )
    observations = pd.concat(
        [small.assign(f=small.fraction), main.assign(f=1)], ignore_index=True
    )
    e = observations[observations.rule.isin(METHODS)].copy()
    e["err"] = (e.score - e.target).abs()
    errors = e.groupby(["rule", "f"]).err.mean()
    curves["mae_score"] = errors.reindex(
        pd.MultiIndex.from_frame(curves[["rule", "fraction"]])
    ).values
    write_or_check(root / "learning.csv", curves, write)
    outcomes(root, main, write)
    print(
        d,
        perf.query("variant=='main'")[
            ["rule", "pool", "hits", "unknown", "ap", "mae_score"]
        ]
        .round(4)
        .to_string(index=False),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--project")
    a = p.parse_args()
    for d, f in folders().items():
        if not a.project or a.project == d:
            evaluate(d, f, a.write)
