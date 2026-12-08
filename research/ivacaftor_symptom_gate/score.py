"""Evaluate the frozen symptom forecasts, observed threshold decisions and missing records."""

import argparse
from itertools import permutations

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from source import HERE, table


def summarize(g):
    improved = g.bcss_change <= -1
    keep = g.probability >= 0.5
    return {
        "n": len(g),
        "brier": ((improved - g.probability) ** 2).mean(),
        "mean_absolute_bcss_error": abs(g.bcss_change - g.mean_bcss_change).mean(),
        "missed": sum(improved & ~keep),
        "true_negative": sum(~improved & ~keep),
        "false_positive": sum(~improved & keep),
        "mean_predicted_change": g.mean_bcss_change.mean(),
        "mean_observed_change": g.bcss_change.mean(),
    }


def evaluate(write):
    scores, gates, decisions, influence, bounds, qualification = [], [], [], [], [], []
    sympt = pd.read_csv(HERE / "symptom_panel.csv")
    sweat = pd.read_csv(HERE / "sweat_panel.csv")
    for layout in ["published", "swap"]:
        root = HERE if layout == "published" else HERE / "swap"
        d = pd.read_csv(root / "paired_panel.csv")
        freeze = pd.read_csv(root / "forecasts.csv").assign(seed="ensemble")
        seed = pd.read_csv(root / "seed_forecasts.csv")
        all_f = pd.concat([freeze, seed[seed.seed != 0]], ignore_index=True)
        df = all_f.merge(d, on=["record", "arm"], validate="many_to_one")
        for group, g in df.groupby(
            ["method", "seed", "updates", "sweat_offset"], sort=False
        ):
            method, random_seed, step, offset = group
            for mode, p in [
                ("literal", "probability"),
                ("rounded", "rounded_probability"),
            ]:
                panel = g.copy()
                panel["probability"] = panel[p]
                for arm, sub in [("both", panel), *list(panel.groupby("arm"))]:
                    scores.append(
                        dict(
                            layout=layout,
                            method=method,
                            seed=random_seed,
                            updates=step,
                            sweat_offset=offset,
                            readout=mode,
                            arm=arm,
                            **summarize(sub),
                        )
                    )
                if (
                    random_seed == "ensemble"
                    and offset == 0
                    and mode == "literal"
                    and (step == 3000 or step == 0)
                ):
                    decisions.extend(
                        panel.assign(
                            layout=layout,
                            keep=panel.probability >= 0.5,
                            improved=panel.bcss_change <= -1,
                        ).to_dict("records")
                    )
        for arm, g in [("both", d), *list(d.groupby("arm"))]:
            for dx in [0, 5, 10]:
                high = g.sweat_change < 0 if dx == 0 else g.sweat_change <= -dx
                for dy in [1, 2, 3]:
                    y = g.bcss_change <= -dy
                    gates.append(
                        {
                            "layout": layout,
                            "arm": arm,
                            "sweat_drop": dx,
                            "bcss_drop": dy,
                            "n": len(g),
                            "gate_positive": sum(high),
                            "improved": sum(y),
                            "retained_improved": sum(high & y),
                            "missed": sum(~high & y),
                            "false_positive": sum(high & ~y),
                        }
                    )
            if arm == "both":
                continue
            total = 8 if arm == "ivacaftor" else 4
            y = g.bcss_change <= -1
            high = g.sweat_change <= -10
            missed = sum(y & ~high)
            nr = total - len(g)
            sy = sum(sympt.loc[sympt.arm == arm, "bcss_change"] <= -1)
            sc = sum(sweat.loc[sweat.arm == arm, "sweat_change"] <= -10)
            max_y = sy + total - sum(sympt.arm == arm)
            max_sc = sc + total - sum(sweat.arm == arm)
            bounds.append(
                {
                    "layout": layout,
                    "arm": arm,
                    "randomized": total,
                    "paired": len(g),
                    "min_missed_fixed_labels": missed,
                    "max_missed_fixed_labels": missed + nr,
                    "min_missed_margins_only": max(0, sy - max_sc),
                    "max_missed_margins_only": min(max_y, total - sc),
                }
            )
            if arm != "ivacaftor":
                continue
            for omission in [0, *g.record]:
                sub = g[g.record != omission]
                x = rankdata(sub.sweat_change)
                y = rankdata(sub.bcss_change)
                # The complete set of within-arm permutations includes ties with multiplicity.
                if np.std(y) == 0:
                    rho, pvalue = np.nan, np.nan
                else:
                    x = (x - x.mean()) / np.linalg.norm(x - x.mean())
                    y = (y - y.mean()) / np.linalg.norm(y - y.mean())
                    rho = x @ y
                    null = np.asarray(list(permutations(y))) @ x
                    pvalue = (abs(null) >= abs(rho) - 1e-12).mean()
                influence.append(
                    {
                        "layout": layout,
                        "omitted_record": omission,
                        "n": len(sub),
                        "spearman": rho,
                        "permutation_p": pvalue,
                    }
                )
    results = pd.DataFrame(scores)
    for layout in ["published", "swap"]:
        tests = results[
            (results.layout == layout)
            & (results.seed == "ensemble")
            & (results.arm == "both")
            & (results.sweat_offset == 0)
            & (results.readout == "literal")
        ]
        baseline = tests[tests.method.isin(["ridge", "arm_frequency"])]
        final = tests[(tests.method == "primary") & (tests.updates == 3000)].iloc[0]
        qualification.append(
            {
                "layout": layout,
                "better_brier": final.brier < baseline.brier.min(),
                "better_absolute_error": final.mean_absolute_bcss_error
                < baseline.mean_absolute_bcss_error.min(),
                "no_missed": final.missed == 0,
                "correct_nonresponder": final.true_negative >= 1,
            }
        )
    for rows, name in [
        (results, "accuracy"),
        (decisions, "decisions"),
        (gates, "biomarker_gates"),
        (bounds, "missing_bounds"),
        (influence, "influence"),
        (qualification, "criteria"),
    ]:
        table(pd.DataFrame(rows), name + ".csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    evaluate(p.parse_args().write)
