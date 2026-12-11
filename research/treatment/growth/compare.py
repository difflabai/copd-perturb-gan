"""Evaluate the fixed top-three rules and their sensitivity on known growth outcomes."""

import argparse
from math import comb
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def rank(measured, scores, methods):
    choices = scores.copy()
    choices["name"] = choices.exposure.str.removesuffix("@1")
    df = measured.merge(choices, on="name", validate="one_to_one")
    assert len(df) == len(measured) == len(choices) == 15
    df["screen_mean"] = df[["donor1", "donor2a"]].mean(axis=1)
    df["weaker_RNA"] = df[["delta_primary", "delta_adams"]].min(axis=1)
    results = []
    for score in methods:
        ranking = df.sort_values([score, "name"], ascending=[False, True]).reset_index(
            drop=True
        )
        ranking["method"] = score
        ranking["rank"] = ranking.index + 1
        ranking["score"] = ranking[score]
        results.append(ranking)
    return pd.concat(results)[
        [
            "method",
            "rank",
            "name",
            "score",
            "repurchase_increased_growth",
            "increased_bronchosphere_area",
        ]
    ]


def compare():
    measured = pd.read_csv(HERE / "observed.csv")
    summary = pd.read_csv(HERE / "summary.csv")
    assert summary.batches.eq(9).all()
    size = len(measured)
    hits = int(measured.repurchase_increased_growth.sum())
    print("Random expectation", 3 * hits / size)
    print(
        "Random probability of at least two",
        (comb(hits, 2) * (size - hits) + comb(hits, 3)) / comb(size, 3),
    )
    models = ["weaker_RNA", "delta_v17"]
    full = rank(measured, summary, ["screen_mean", *models])
    for name, first in full[full["rank"] <= 3].groupby("method"):
        print(
            name,
            ", ".join(first.name),
            first.repurchase_increased_growth.sum(),
            "growth increases",
        )

    # Post hoc sensitivity. Omit one prompt profile or one sampling seed at a time.
    draws = pd.read_csv(HERE / "paired.csv")
    omitted = []
    for key in ("profile", "seed"):
        for val in sorted(draws[key].unique()):
            keep = draws.loc[draws[key] != val]
            assert keep.groupby("exposure").size().eq(6).all()
            scores = keep.groupby("exposure", as_index=False)[
                ["delta_primary", "delta_adams", "delta_v17"]
            ].median()
            ranking = rank(measured, scores, models)
            top = ranking[ranking["rank"] <= 3].copy()
            top.insert(0, "omitted", f"{key}={val}")
            omitted.append(top)
    return {"choices.csv": full, "sensitivity.csv": pd.concat(omitted)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, frame in compare().items():
        result = frame.to_csv(index=False, float_format="%.9g")
        path = HERE / name
        if args.check:
            assert result == path.read_text()
        else:
            path.write_text(result)
