"""Score donor-held-out decisions against the measured airway currents."""

import argparse
from itertools import combinations

import numpy as np
import pandas as pd
from sources import DRUGS, HERE, table


def choices(g, ranking):
    best = max(0.0, g.increment.max())
    chosen = g.loc[ranking[0]]
    realized = chosen.increment
    return {
        "selected": ranking[0],
        "increment": realized,
        "best": best,
        "shortfall": best - realized,
        "fraction": realized / best if best > 0 else np.nan,
        "mae": abs(g.increment - g.predicted_increment).mean(),
        "prediction_span": g.predicted_increment.max() - g.predicted_increment.min(),
        "tied_at_top": (g.predicted_increment == g.predicted_increment.max()).sum(),
        "best_of_top_two": g.loc[ranking[:2]].increment.max(),
    }


def evaluate(write, separate=False):
    output = "separate/" if separate else ""
    d = pd.read_csv(HERE / "measured.csv")
    # Round differences to the source precision. A printed 1.00 meets a 1-unit cutoff.
    d["increment"] = (d.current - d.vehicle).round(2)
    f = pd.read_csv(HERE / output / "forecasts.csv")
    grouped = f.merge(d, on=["donor", "vehicle", "drug"], validate="many_to_one")
    rows = []
    for (method, step, donor), g in grouped.groupby(["method", "updates", "donor"]):
        g = g.set_index("drug").loc[list(DRUGS)]
        ranking = g.predicted_increment.sort_values(
            ascending=False, kind="stable"
        ).index.tolist()
        rows.append(
            dict(method=method, updates=step, donor=donor, **choices(g, ranking))
        )
    units = pd.DataFrame(rows)
    table(units, output + "donor_choices.csv", write)
    final_rows = units[units.updates.isin([0, 3000])]
    omissions = []
    for donor in d.donor.unique():
        remaining = (
            final_rows[final_rows.donor != donor]
            .groupby("method")[["shortfall", "mae"]]
            .mean()
            .reset_index()
        )
        remaining.insert(0, "omitted_from_scoring", donor)
        omissions.append(remaining)
    table(
        pd.concat(omissions, ignore_index=True), output + "donor_influence.csv", write
    )
    summaries = []
    for (method, step), g in units.groupby(["method", "updates"]):
        summaries.append(
            dict(
                method=method,
                updates=step,
                donors=len(g),
                best_picks=int((g.shortfall == 0).sum()),
                mean_shortfall=g.shortfall.mean(),
                mean_absolute_error=g.mae.mean(),
                donors_at_80pct=(g.fraction >= 0.8).sum(),
                mean_top_two_shortfall=(g.best - g.best_of_top_two).mean(),
                **{
                    key: int(((g.best >= v) & (g.increment < v)).sum())
                    for key, v in [
                        ("missed_at_half", 0.5),
                        ("missed_at_one", 1.0),
                        ("missed_at_two", 2.0),
                    ]
                },
            )
        )
    summary = pd.DataFrame(summaries)
    table(summary, output + "scores.csv", write)
    if not separate:
        observed_comparisons(d, write)
    final = summary[(summary.method == "primary") & (summary.updates == 3000)].iloc[0]
    baseline = summary[summary.method.isin(["training_mean", "nearest_vehicle"])]
    passed = (
        final.donors_at_80pct == sum(d.groupby("donor").increment.max() > 0)
        and final.missed_at_one == 0
        and final.mean_shortfall < baseline.mean_shortfall.min()
    )
    print(summary[(summary.updates.isin([0, 3000]))].to_string(index=False))
    print("One assay per donor qualified:", bool(passed))


def observed_comparisons(d, write):
    drug_sets = []
    for donor, g in d.groupby("donor"):
        current = g.set_index("drug").increment
        for size in [1, 2, 3]:
            for drugs in combinations(DRUGS, size):
                observed = current[list(drugs)].max()
                best = max(0.0, current.max())
                drug_sets.append(
                    (
                        donor,
                        " + ".join(drugs),
                        size,
                        observed,
                        best,
                        best - observed,
                        observed / best if best > 0 else np.nan,
                    )
                )
    panels = pd.DataFrame(
        drug_sets,
        columns=[
            "donor",
            "separate_assays",
            "slots",
            "best_in_panel",
            "best_overall",
            "shortfall",
            "fraction",
        ],
    )
    table(panels, "observed_panels.csv", write)
    # Exploratory after seeing Table S2: would a pair chosen by the other donors cover this donor?
    selections = []
    for donor in d.donor.unique():
        others = panels[(panels.donor != donor) & (panels.slots == 2)]
        stats = others.groupby("separate_assays", sort=False).shortfall.agg(
            ["max", "mean"]
        )
        selection = stats.sort_values(["max", "mean"], kind="stable").index[0]
        r = panels[
            (panels.donor == donor) & (panels.separate_assays == selection)
        ].iloc[0]
        selections.append(
            (donor, selection, r.best_in_panel, r.best_overall, r.shortfall, r.fraction)
        )
    table(
        pd.DataFrame(
            selections,
            columns=[
                "donor",
                "training_minimax_pair",
                "best_in_panel",
                "best_overall",
                "shortfall",
                "fraction",
            ],
        ),
        "pair_transfer.csv",
        write,
    )
    margins = []
    for donor, g in d.groupby("donor"):
        g = g.sort_values("current", ascending=False)
        top = g.iloc[0]
        rest = g.iloc[1:]
        margins.append(
            (
                donor,
                top.drug,
                top.current - rest.current.max(),
                top.current - top.current_sem - (rest.current + rest.current_sem).max(),
                top.increment,
                top.current - top.current_sem - (top.vehicle + top.vehicle_sem),
            )
        )
    table(
        pd.DataFrame(
            margins,
            columns=[
                "donor",
                "highest_drug",
                "margin_over_runner_up",
                "one_sem_lower_margin_over_any_other_drug",
                "margin_over_vehicle",
                "one_sem_lower_margin_over_vehicle",
            ],
        ),
        "measurement_margins.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--separate", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.write, a.separate)
