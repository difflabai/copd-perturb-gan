"""Check the printed group summaries and test sensitivity to one misdrawn pair."""

import argparse
import itertools

import numpy as np
import pandas as pd
from score import BASELINES, metrics
from source import HERE, table

# Order matches the summary function: control, device and paired difference.
PRINTED = {
    "training": [26.2, 31.4, 5.2, 6.9, 8.3, 6.0],
    "moderate": [30.3, 36.1, 5.8, 11.3, 11.0, 6.7],
}


def summaries(pairs):
    columns = np.column_stack((pairs, pairs[:, 1] - pairs[:, 0]))
    return np.r_[columns.mean(axis=0), columns.std(axis=0, ddof=1)]


def possible_totals(n, mean):
    return range(int(np.ceil(n * (mean - 0.05))), int(np.floor(n * (mean + 0.05))) + 1)


def check(write):
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    rows, scenarios = [], []
    for panel, printed in PRINTED.items():
        frame = pd.read_csv(HERE / f"{panel}_pairs.csv")
        pairs = frame[["plb", "pniv"]].to_numpy()
        for name, actual, reference in zip(
            ("mean_plb", "mean_pniv", "mean_gain", "sd_plb", "sd_pniv", "sd_gain"),
            summaries(pairs),
            printed,
        ):
            rows.append((panel, name, actual, reference))
        for totals in itertools.product(
            *(possible_totals(len(pairs), m) for m in printed[:2])
        ):
            shift = totals - pairs.sum(axis=0)
            for i in range(len(pairs)):
                alternative = pairs.copy()
                alternative[i] += shift
                if (alternative[i] < 0).any() or not (
                    np.abs(summaries(alternative) - printed) < 0.050000001
                ).all():
                    continue
                entry = {
                    "panel": panel,
                    "path_id": int(frame.path_id.iloc[i]),
                    "original_plb": pairs[i, 0],
                    "original_pniv": pairs[i, 1],
                    "hypothetical_plb": alternative[i, 0],
                    "hypothetical_pniv": alternative[i, 1],
                }
                if panel == "moderate":
                    hypothetical = pd.DataFrame(alternative, columns=["plb", "pniv"])
                    hypothetical["gain"] = hypothetical.pniv - hypothetical.plb
                    merged = hypothetical.merge(forecasts, on="plb")
                    scores = {
                        method: metrics(group)
                        for method, group in merged.groupby("method")
                    }
                    entry.update(
                        model_found=scores["primary_3000"]["found8"],
                        best_baseline_found=max(scores[m]["found8"] for m in BASELINES),
                        model_mae=scores["primary_3000"]["mae"],
                        best_baseline_mae=min(scores[m]["mae"] for m in BASELINES),
                    )
                scenarios.append(entry)
    table(
        pd.DataFrame(rows, columns=["panel", "measure", "figure", "text"]),
        "source_comparison.csv",
        write,
    )
    table(pd.DataFrame(scenarios), "hypothetical_pairs.csv", write)
    print(pd.DataFrame(scenarios).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    check(parser.parse_args().write)
