"""Check the two-slot result using each seed of the previously frozen drug models."""

import argparse
import itertools

import numpy as np
import pandas as pd
from panel import DONORS, DRUGS, HERE, table


def check(write):
    measured = pd.read_csv(HERE.parent / "measured.csv")
    measured["effect"] = measured.current - measured.vehicle
    actual = measured.pivot(index="donor", columns="drug", values="effect")
    rows = []
    for strategy, folder in [
        ("shared", HERE.parent),
        ("separate", HERE.parent / "separate"),
    ]:
        single = pd.read_csv(folder / "seed_forecasts.csv", dtype={"seed": str})
        ens = pd.read_csv(folder / "forecasts.csv").assign(seed="ensemble")
        for group, g in pd.concat([single, ens], ignore_index=True).groupby(
            ["donor", "method", "seed", "updates"]
        ):
            donor, method, seed, step = group
            if method not in ["primary", "challenger"]:
                continue
            predicted = g.set_index("drug").loc[list(DRUGS[1:]), "predicted_increment"]
            second = predicted.idxmax()
            m = actual.loc[donor]
            captured = max(0, m[DRUGS[0]], m[second])
            rows.append(
                (
                    strategy,
                    donor,
                    method,
                    seed,
                    step,
                    *predicted,
                    predicted.max() - predicted.min(),
                    second,
                    captured,
                    max(0, m.max()) - captured,
                )
            )
    out = pd.DataFrame(
        rows,
        columns=[
            "strategy",
            "donor",
            "method",
            "seed",
            "updates",
            "forecast_GLPG1837",
            "forecast_icenticaftor",
            "choice_margin",
            "second",
            "captured",
            "shortfall",
        ],
    )
    table(out, "earlier_model_choices.csv", write)
    games = []
    for allocation in itertools.product(DRUGS[1:], repeat=len(DONORS)):
        loss = [
            max(0, actual.loc[d].max())
            - max(0, actual.loc[d, DRUGS[0]], actual.loc[d, drug])
            for d, drug in zip(DONORS, allocation)
        ]
        games.append(
            (*allocation, np.mean(loss), max(loss), np.sum(np.isclose(loss, 0)))
        )
    table(
        pd.DataFrame(
            games, columns=[*DONORS, "mean_shortfall", "worst_shortfall", "exact_best"]
        ),
        "all_second_choices.csv",
        write,
    )

    # Post-scoring comparator: stop on a measured first response. Preserve
    # all thresholds and evaluate how little measurement error reverses it.
    frozen = out[
        (out.strategy == "separate")
        & (out.method == "primary")
        & (out.seed == "ensemble")
        & (out.updates == 3000)
    ].set_index("donor")
    result = []
    measured = measured.set_index(["donor", "drug"])
    for d, row in actual.iterrows():
        first = row[DRUGS[0]]
        m = measured.loc[(d, DRUGS[0])]
        for t in [0.5, 1, 2]:
            for rule, second in [
                ("fixed_glpg", DRUGS[1]),
                ("fixed_icenticaftor", DRUGS[2]),
                ("old_separate", frozen.loc[d, "second"]),
            ]:
                assay = first < t
                best = max(0, row.max())
                captured = max(0, first, row[second] if assay else 0)
                error = m.current_sem + m.vehicle_sem
                result.append(
                    (
                        d,
                        t,
                        rule,
                        first,
                        first - t,
                        abs(first - t) / error,
                        second if assay else "stop",
                        int(assay),
                        captured,
                        best - captured,
                        captured / best,
                    )
                )
    table(
        pd.DataFrame(
            result,
            columns=[
                "donor",
                "first_threshold",
                "fallback",
                "first_effect",
                "first_minus_threshold",
                "fraction_of_opposing_SEMs_to_boundary",
                "choice",
                "extra_assays",
                "captured",
                "shortfall",
                "fraction",
            ],
        ),
        "stop_on_measured_current.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    check(p.parse_args().write)
