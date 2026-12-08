"""Score the locked lookup table on reconstructed moderate-intensity participants."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from source import HERE, article, extract, table, training

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate

BASELINES = ["average", "three_neighbors", "ridge", "shortest"]


def metrics(group):
    weights = allocate(np.round(group.priority, 8), 4)
    event = (group.gain >= 8).to_numpy()
    sure = weights == 1
    tied = (weights > 0) & ~sure
    left = 4 - sure.sum()
    hits = event[sure].sum()
    return {
        "found8": weights @ event,
        "min_found8": hits + max(0, left - (~event & tied).sum()),
        "max_found8": hits + min(left, (event & tied).sum()),
        "found4": weights @ (group.gain >= 4),
        "mae": np.mean(np.abs(group.mean_gain - group.gain)),
        "brier8": np.mean((group.p8 - event) ** 2),
    }


def plot(frame, details, path):
    from matplotlib import pyplot as plt

    fig, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.3), layout="constrained")
    chosen = (
        details.query("method == 'primary_3000'").sort_values(["plb", "gain"]).copy()
    )
    ranks = np.arange(1, len(chosen) + 1)
    left.plot(ranks, chosen.gain, "o", color="#126467", label="Observed gain", zorder=3)
    left.plot(
        ranks, chosen.mean_gain, "x", color="#a54124", label="Predicted gain", zorder=4
    )
    left.axhline(8, linewidth=1, linestyle="--", color="#555", label="One interval")
    left.set(
        xticks=ranks,
        xticklabels=chosen.plb,
        xlabel="Control endurance for each person (min)",
        ylabel="Extra endurance with device (min)",
        title="Held moderate-intensity group",
    )
    left.legend(frameon=False, loc="upper left", fontsize=8)
    methods = ["primary_3000", "three_neighbors", "ridge", "shortest", "average"]
    ordered = frame.set_index("method").loc[methods]
    labels = [
        "ParticleGAN",
        "3 nearest people",
        "Ridge regression",
        "Shortest test first",
        "Random allocation",
    ]
    ys = np.arange(5)
    right.hlines(
        ys,
        ordered.min_found8,
        ordered.max_found8,
        color="#839499",
        linewidth=3,
        label="Possible with tied scores",
    )
    right.scatter(
        ordered.found8, ys, color="#126467", zorder=3, label="Average across ties"
    )
    right.set(
        yticks=ys,
        yticklabels=labels,
        xlabel="People gaining ≥8 min in four slots",
        xlim=(-0.2, 4.2),
        xticks=range(5),
        title="Who gets a supervised trial?",
    )
    right.invert_yaxis()
    right.set_ylim(4.95, -0.5)
    right.legend(frameon=False, loc="lower left", fontsize=8)
    for axis in (left, right):
        axis.spines[["right", "top"]].set_visible(False)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def score(cache, write, figure):
    held = extract(article(cache), 6, "/Im8", 271.5, 81.96, 636.8, 101.34, (10, 60), 11)
    table(held, "moderate_pairs.csv", write)
    train = training(cache)
    forecast = pd.read_csv(HERE / "forecasts.csv")
    assert not forecast.duplicated(["plb", "method"]).any()
    details = held.merge(forecast, on="plb")
    methods = forecast.method.nunique()
    assert len(details) == len(held) * methods
    scores, loo = [], []
    for method, group in details.groupby("method", sort=True):
        details.loc[group.index, "trial_share"] = allocate(
            np.round(group.priority, 8), 4
        )
        scores.append({"method": method, **metrics(group)})
        for identifier in held.path_id:
            loo.append(
                {
                    "removed": identifier,
                    "method": method,
                    **metrics(group[group.path_id != identifier]),
                }
            )
    totals = pd.DataFrame(scores)
    table(details, "held_predictions.csv", write)
    table(totals, "scores.csv", write)
    table(pd.DataFrame(loo), "leave_one_out.csv", write)
    for panel, group in [("High", train), ("Moderate", held)]:
        print(
            panel,
            group[["plb", "pniv", "gain"]].agg(["mean", "std"]).round(3).to_string(),
            sep="\n",
        )
    print(totals.round(3).to_string(index=False))
    if figure:
        plot(totals, details, figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    score(args.cache, args.write, args.plot)
