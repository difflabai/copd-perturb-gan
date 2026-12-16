"""COPD only. Retry the two numerical failures from the six-hour search."""

import argparse

import numpy as np
import pandas as pd

from fit import engine
from sampling import STUDY, cuts, emit, read


def run(check):
    if STUDY != "copd":
        raise ValueError("No previous numerical failure for this project")
    import combination as timing
    from compare import verify as verify_timing

    verify_timing()
    _, diagnostic = engine()
    tr, te, _methods = timing.build()
    fit = tr.loc[tr.fold.lt(3), timing.SLOTS].to_numpy()
    xp = timing.transform(fit, tr[timing.SLOTS].to_numpy())[0]
    zp = timing.transform(fit, te[timing.SLOTS].to_numpy())[0]
    old = read("../other_times/proposals.csv.gz")
    save = te[["key", "name", "family"]].copy()
    steps = []
    trace = []
    for reverse, prior in [(False, 757), (True, 445)]:
        log = []
        with diagnostic(log):
            picked, records, banks = timing.proposals(
                xp,
                tr.target.to_numpy(),
                tr.fold.to_numpy(),
                cuts()["direct"],
                22,
                retry=reverse,
            )
        ready = pd.DataFrame(banks)
        prev = old[
            old.seed.eq(22)
            & old.method.str.startswith("Timing ParticleGAN")
            & old.method.str.endswith(" retry").eq(reverse)
        ]
        keep = ready.merge(
            prev, on=["seed", "method", "index"], validate="1:1", suffixes=("", "_old")
        )
        if len(keep) != len(prev) or not log or log[0]["step"] != prior:
            raise ValueError("Changed primary path")
        for slot in timing.SLOTS:
            np.testing.assert_array_equal(keep[slot], keep[slot + "_old"])
        name = timing.PRIMARY + (" retry" if reverse else "")
        if name in picked:
            save[name] = zp @ picked[name]
            swapped = zp.copy()
            swapped[:, timing.GENERATED] = swapped[:, timing.MEASURED]
            save[name + " substitute"] = swapped @ picked[name]
        for r in log:
            steps.append(
                {
                    "method": name,
                    "step": r["step"],
                    "failed_matrices": len(r["indices"]),
                    "saved_min": r["saved_min"],
                    "recomputed_min": r["recomputed_min"],
                }
            )
        trace.extend(r for r in records if r["method"].startswith(timing.PRIMARY))
    emit("earlier_steps.csv", pd.DataFrame(steps), check)
    emit("earlier_fit.csv", pd.DataFrame(trace), check)
    emit("earlier_scores.csv.gz", save, check)
    print(STUDY, save.shape, len(steps))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    run(not p.parse_args().write)
