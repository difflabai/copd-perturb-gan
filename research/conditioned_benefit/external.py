"""Bound additional daily-activity responses and distinguish the external walking endpoints."""

import json
from math import lcm

import numpy as np
import pandas as pd

from learn import ARMS, FORMULATION, ROOT, cohort, fit_or_draw, split
from patient_events import risk_difference


def compatible_range(active, comparator, threshold):
    """Extremal couplings of two empirical marginals, with ties counted as successes."""
    n = lcm(len(active), len(comparator))
    a = np.repeat(np.sort(active), n // len(active))
    c = np.repeat(np.sort(comparator), n // len(comparator)) + threshold
    successes = failures = 0
    for x in a:
        if successes < n and x >= c[successes]:
            successes += 1
    for y in c:
        if failures < n and a[failures] < y:
            failures += 1
    return np.array([1 - failures / n, successes / n])


def run():
    data = cohort()
    data["change"] = data.after - data.before
    comparator, active = ARMS
    rows = []

    def record(method, fold, threshold, result):
        rows.append(
            dict(
                method=method,
                fold=fold,
                extra_lcadl_points=threshold,
                compatible_min=result[0],
                compatible_max=result[1],
            )
        )

    thresholds = [1, 3, 4]
    for t in thresholds:
        record(
            "Unstratified observed arms",
            "whole cohort",
            t,
            compatible_range(
                data.loc[data.arm == active, "change"],
                data.loc[data.arm == comparator, "change"],
                t,
            ),
        )
    for f in (0, 1):
        _, test, _, _ = split(data, f)
        blocks = dict(tuple(test.groupby("group")))
        observed = {
            name: {
                arm: block.loc[block.arm == arm, "change"].to_numpy() for arm in ARMS
            }
            for name, block in blocks.items()
        }
        inputs = {"Held-out observed arms": observed}
        for variant in FORMULATION["variants"]:
            by_seed = []
            for seed in FORMULATION["seeds"]:
                draws = {}
                fit_or_draw(data, f, variant, seed, True, observe_draws=draws.update)
                by_seed.append(draws)
            continuous = {
                name: {
                    arm: np.concatenate([out[arm + "/" + name] for out in by_seed])
                    for arm in ARMS
                }
                for name in blocks
            }
            inputs[variant + " continuous"] = continuous
            inputs[variant + " integer"] = {
                name: {arm: np.rint(draws) for arm, draws in arms.items()}
                for name, arms in continuous.items()
            }
        for method, groups in inputs.items():
            for t in thresholds:
                bound = sum(
                    len(blocks[name])
                    / len(test)
                    * compatible_range(arms[active], arms[comparator], t)
                    for name, arms in groups.items()
                )
                record(method, f, t, bound)
    # A simultaneous DKW bound for the two empirical CDFs. Each extremum
    # of a difference of CDFs moves by at most the sum of their radii.
    radius = sum(
        np.sqrt(np.log(4 / 0.05) / (2 * data.arm.eq(arm).sum())) for arm in ARMS
    )
    for row in rows:
        if row["fold"] == "whole cohort":
            row["population_outer_lower95"] = max(0.0, row["compatible_min"] - radius)
            row["population_outer_upper95"] = min(1.0, row["compatible_max"] + radius)
    by_fold = pd.DataFrame([row for row in rows if isinstance(row["fold"], int)])
    for (method, t), block in by_fold.groupby(["method", "extra_lcadl_points"]):
        weights = [data.fold.eq(f).sum() for f in block.fold]
        record(
            method,
            "both",
            t,
            np.average(
                block[["compatible_min", "compatible_max"]], axis=0, weights=weights
            ),
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "additional_response.csv", index=False, float_format="%.12g"
    )
    evidence = json.loads((ROOT / "external_evidence.json").read_text())
    q = evidence["quadriceps_stimulation"]
    effects = []
    for name, field, unit in [
        ("End of treatment", "six_week_contrast_m", "m in six minutes"),
        ("Six weeks after stopping", "twelve_week_contrast_m", "m in six minutes"),
        ("End of treatment", "six_week_steps_per_day", "steps/day"),
    ]:
        v, lo, hi = q[field]
        effects.append(
            dict(
                comparison=q["comparison"],
                assessment=name,
                unit=unit,
                estimate=v,
                lower95=lo,
                upper95=hi,
            )
        )
    for field in ["any_adverse_event", "persistent_erythema"]:
        a, c = q[field]
        lo, v, hi = 100 * risk_difference(a, q["active_n"], c, q["comparator_n"])
        effects.append(
            dict(
                comparison=q["comparison"],
                assessment=field,
                unit="per 100 people",
                estimate=v,
                lower95=lo,
                upper95=hi,
            )
        )
    resp = evidence["respiratory_stimulation"]
    effects.append(
        dict(
            comparison=resp["comparison"],
            assessment="Four weeks, reported",
            unit="m in six minutes",
            estimate=resp["reported_contrast_m"],
            lower95=resp["reported_lower95_m"],
            upper95=resp["reported_upper95_m"],
        )
    )
    a, c = resp["reported_mean_changes_m"]
    effects.append(
        dict(
            comparison=resp["comparison"],
            assessment="Four weeks, difference of reported changes",
            unit="m in six minutes",
            estimate=a - c,
            lower95=np.nan,
            upper95=np.nan,
        )
    )
    pd.DataFrame(effects).to_csv(
        ROOT / "external_effects.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    run()
