"""Evaluate the frozen five-slot choices in the reserved emphysema donor."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from library import HERE, matches, paired, source, write_table
from predict import PRETRAINED, panels, shortlist
from scipy.stats import hypergeom, spearmanr

HIT = 1.96


def metrics(pred, y, selected, scaled):
    assert pred.index.equals(y.index) and len(selected) == 5
    positives = y > HIT
    k = int(positives.loc[selected].sum())
    return {
        "eligible": len(y),
        "eligible_hits": int(positives.sum()),
        "picked_hits": k,
        "picked_suppressed": int((y.loc[selected] < -HIT).sum()),
        "random_expected": 5 * positives.mean(),
        "random_p_ge": hypergeom.sf(k - 1, len(y), positives.sum(), 5),
        "mean_picked_z": y.loc[selected].mean(),
        "spearman": spearmanr(pred, y).statistic,
        "mae_z": abs(pred - y).mean() if scaled else np.nan,
    }


def confirmation_counts(choices, identity):
    """Count tested compounds separately from compounds with missing follow-up."""
    confirmation = pd.read_csv(HERE / "confirmation.csv").set_index("entry")
    assert len(confirmation) == 15 and confirmation.index.is_unique
    labels = identity.dropna(subset=["drug"]).set_index("drug").entry
    assert labels.index.is_unique
    rows = []
    for (panel, method), selected in choices.groupby(["panel", "method"]):
        names = selected.name if panel == "library" else selected.name.map(labels)
        assert names.notna().all()
        checks = confirmation.reindex(names)
        row = {"panel": panel, "method": method, "choices": len(selected)}
        for field, col in [
            ("repurchase", "repurchase_increased_growth"),
            ("organoid", "increased_bronchosphere_area"),
            ("colony", "increased_colony_formation"),
        ]:
            row[field + "_tested"] = checks[col].count()
            row[field + "_increased"] = checks[col].eq(True).sum()
        rows.append(row)
    return pd.DataFrame(rows)


def evaluate(cache, write):
    m = matches(cache)
    df = pd.read_csv(HERE / "forecasts.csv").set_index("drug")
    ps = panels(cache, df)
    choices = pd.read_csv(HERE / "choices.csv")
    pd.testing.assert_frame_equal(choices, shortlist(ps), rtol=1e-9, atol=1e-10)
    write_table("followup_counts.csv", confirmation_counts(choices, m), write)
    table = source(cache, "1").set_index("entry")[["z"]].rename(columns={"z": "donor1"})
    table["donor2a"] = source(cache, "2a").set_index("entry").z
    table = table.join(m.set_index("entry")[["drug", "match"]])
    table["two_positive"] = (table.donor1 > HIT) & (table.donor2a > HIT)
    table["opposite_thresholds"] = ((table.donor1 > HIT) & (table.donor2a < -HIT)) | (
        (table.donor2a > HIT) & (table.donor1 < -HIT)
    )
    write_table("assay_pairs.csv", table.sort_index().reset_index(), write)
    endpoints = {
        "library": table.donor2a,
        "matched": paired(cache, "2a", m),
        "exact": paired(cache, "2a", m[m.match == "exact"]),
    }
    endpoints["with_a549"] = endpoints["matched"]
    rows = []
    decisions = []
    counts = []
    for name, frame in ps.items():
        y = endpoints[name].loc[frame.index]
        a = frame.donor1 > HIT
        b = y > HIT
        counts.append(
            [
                name,
                len(y),
                a.sum(),
                b.sum(),
                (a & b).sum(),
                ((~a) & b).sum(),
                (a & (~b)).sum(),
                (y < -HIT).sum(),
            ]
        )
        names = choices[choices.panel == name]
        for method, g in names.groupby("method"):
            picked = g.name.tolist()
            pred = frame[method]
            rows.append(
                {
                    "panel": name,
                    "method": method,
                    **metrics(pred, y, picked, method not in PRETRAINED),
                }
            )
            for row in g.itertuples():
                decisions.append(
                    [
                        name,
                        method,
                        row.place,
                        row.name,
                        row.prediction,
                        y.at[row.name],
                        bool(y.at[row.name] > HIT),
                    ]
                )
    write_table("metrics.csv", pd.DataFrame(rows), write)
    write_table(
        "scored_choices.csv",
        pd.DataFrame(
            decisions,
            columns=[
                "panel",
                "method",
                "place",
                "name",
                "prediction",
                "observed_z",
                "hit",
            ],
        ),
        write,
    )
    write_table(
        "replication.csv",
        pd.DataFrame(
            counts,
            columns=[
                "panel",
                "n",
                "donor1_hit",
                "donor2a_hit",
                "both_hit",
                "only_donor2a",
                "only_donor1",
                "donor2a_suppressed",
            ],
        ),
        write,
    )
    fresh = pd.read_csv(HERE / "fresh.csv").set_index("drug")
    fresh_rows = []
    for method, s in fresh.items():
        orig = method.replace("fresh", "3000")
        old = choices[
            (choices.panel == "matched") & (choices.method == orig)
        ].name.tolist()
        pick = s.sort_index().sort_values(ascending=False, kind="stable").iloc[:5].index
        y = endpoints["matched"].loc[s.index]
        fresh_rows.append(
            {
                "method": method,
                "unchanged_top5": len(set(old) & set(pick)),
                "mean_sample_difference": abs(df[orig] - s).mean(),
                **metrics(s, y, pick, True),
            }
        )
    write_table("fresh_metrics.csv", pd.DataFrame(fresh_rows), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
