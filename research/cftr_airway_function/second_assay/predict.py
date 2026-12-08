"""Use the first measurement and other donors to predict the remaining assays."""

import argparse
import hashlib
from functools import partial

import numpy as np
import pandas as pd
from panel import DONORS, DRUGS, HERE, STEPS, source, table

THRESHOLDS = (0.5, 1.0, 2.0)
VIEWS = {"vehicle": [0], "first": [1], "both": [0, 1]}


def nearest(x, test, scale, idx, n):
    distances = np.sum(((x[:, idx] - test[idx]) / scale[idx]) ** 2, axis=1)
    if n == 1:
        return x[np.isclose(distances, distances.min(), rtol=0, atol=1e-12)]
    return x[np.argsort(distances, kind="stable")[:n]]


def forecasts(write):
    rows = []

    def record(assay, donor, method, view, seed, step, drug, hurdle, values):
        gain = values - hurdle
        rows.append(
            [
                assay,
                donor,
                method,
                view,
                seed,
                step,
                drug,
                values.mean(),
                gain.mean(),
                np.maximum(gain, 0).mean(),
                *(np.mean(gain >= t) for t in THRESHOLDS),
            ]
        )

    def record_panel(
        assay, subject, hurdle, drugs, start, method, view, seed, step, values
    ):
        for j, drug in enumerate(drugs):
            record(
                assay,
                subject,
                method,
                view,
                seed,
                step,
                drug,
                hurdle,
                values[:, start + j],
            )

    for tissue, measurements in [
        ("current", "first_measurements.csv"),
        ("transport", "mucus_first.csv"),
    ]:
        for row in pd.read_csv(HERE / measurements).itertuples():
            donor = row.donor
            if tissue == "current":
                tr, digest = source(donor)
                inputs = np.array([row.vehicle, row.ivacaftor])
                alternatives = DRUGS[1:]
                views = VIEWS
                offset = 2
            else:
                path = HERE / f"mucus_train_{donor}.csv"
                df = pd.read_csv(path)
                assert donor not in set(df.donor)
                tr = df[["ivacaftor", "SK-POT1"]].to_numpy()
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                inputs = np.array([row.ivacaftor])
                alternatives = ("SK-POT1",)
                views = {"first": [0]}
                offset = 1
            hurdle = max(0, row.ivacaftor)
            scale = tr.std(axis=0)
            summarize = partial(
                record_panel, tissue, donor, hurdle, alternatives, offset
            )
            summarize("empirical", "all", "source", 0, tr)
            for view, idx in views.items():
                nearest_real = nearest(tr, inputs, scale, idx, 1)
                summarize("nearest", view, "source", 0, nearest_real)
                if tissue == "transport":
                    for name, raw in [
                        ("paired_empirical", tr),
                        ("paired_nearest", nearest_real),
                    ]:
                        predicted = row.ivacaftor + raw[:, 1] - raw[:, 0]
                        record(
                            tissue,
                            donor,
                            name,
                            view,
                            "source",
                            0,
                            alternatives[0],
                            hurdle,
                            predicted,
                        )
            models = ["primary", "challenger"]
            if tissue == "transport":
                models.extend(["gain_primary", "gain_challenger"])
            for method in models:
                joined = {(view, step): [] for view in views for step in STEPS}
                for seed in (22, 251):
                    with np.load(
                        HERE / "weights" / f"{donor}-{method}-{seed}.npz"
                    ) as fit:
                        assert str(fit["input_sha256"]) == digest
                        if method.startswith("gain_"):
                            np.testing.assert_allclose(
                                fit["sd"], [scale[0], np.std(tr[:, 1] - tr[:, 0])]
                            )
                        else:
                            np.testing.assert_allclose(fit["sd"], scale)
                        for step in STEPS:
                            x = (
                                fit[f"draws_{step}"].astype(float) * fit["sd"]
                                + fit["mean"]
                            )
                            for view, idx in views.items():
                                subset = nearest(x, inputs, scale, idx, len(x) // 4)
                                if method.startswith("gain_"):
                                    subset[:, 1] += row.ivacaftor
                                joined[view, step].append(subset)
                                summarize(method, view, str(seed), step, subset)
                for (view, step), parts in joined.items():
                    summarize(method, view, "ensemble", step, np.concatenate(parts))
    names = [
        "assay",
        "donor",
        "method",
        "view",
        "seed",
        "updates",
        "drug",
        "predicted_effect",
        "predicted_signed_gain",
        "expected_positive_gain",
        "p_gain_0_5",
        "p_gain_1",
        "p_gain_2",
    ]
    df = pd.DataFrame(rows, columns=names)
    table(df, "predictions.csv", write)
    plan = []

    def decision(tissue, donor, method, view, seed, step, policy, threshold, choice):
        plan.append(
            (tissue, donor, method, view, seed, step, policy, threshold, choice)
        )

    for group, raw in df.groupby(names[:6], sort=False):
        best = raw.loc[raw.expected_positive_gain.idxmax()]
        for t in THRESHOLDS:
            decision(*group, "two_assays", t, best.drug)
            decision(
                *group,
                "conditional",
                t,
                best.drug if best.expected_positive_gain >= t else "stop",
            )
    # Earlier models were frozen before scoring. Retain their original baseline-only ordering.
    for name, file in [
        ("old_shared", HERE.parent / "forecasts.csv"),
        ("old_separate", HERE.parent / "separate" / "forecasts.csv"),
    ]:
        old = pd.read_csv(file)
        for (donor, step), g in old[
            (old.method == "primary") & (old.drug != DRUGS[0])
        ].groupby(["donor", "updates"]):
            best = g.set_index("drug").loc[list(DRUGS[1:])].predicted_increment.idxmax()
            for t in THRESHOLDS:
                decision(
                    "current",
                    donor,
                    name,
                    "vehicle",
                    "ensemble",
                    step,
                    "two_assays",
                    t,
                    best,
                )
    for donor in DONORS:
        for t in THRESHOLDS:
            for name, choice in [
                ("fixed_glpg", DRUGS[1]),
                ("fixed_icenticaftor", DRUGS[2]),
                ("ivacaftor_only", "stop"),
                ("full_panel", "both"),
                ("random_second", "random"),
            ]:
                decision(
                    "current", donor, name, "fixed", "fixed", 0, "fixed", t, choice
                )
    for row in pd.read_csv(HERE / "mucus_first.csv").itertuples():
        for t in THRESHOLDS:
            for name, choice in [
                ("ivacaftor_only", "stop"),
                ("measure_both", "SK-POT1"),
                ("stop_on_first_response", "stop" if row.ivacaftor >= t else "SK-POT1"),
            ]:
                decision(
                    "transport",
                    row.donor,
                    name,
                    "fixed",
                    "fixed",
                    0,
                    "fixed",
                    t,
                    choice,
                )
    table(
        pd.DataFrame(plan, columns=names[:6] + ["policy", "threshold", "choice"]),
        "selections.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecasts(p.parse_args().write)
