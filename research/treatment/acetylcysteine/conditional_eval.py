"""Grade the locked time forecasts on exactly the original held rows."""

import argparse
import json

import accuracy as original
import conditional_fit as c
import numpy as np
import pandas as pd
from survival import ARMS, HERE, HORIZONS, save

P = c.RECORDS
TARGET = f"{c.PRIMARY} {c.KNOWN} {c.STEPS[-1]}"
SHUFFLED = f"{c.PRIMARY} {c.SHUFFLE} {c.STEPS[-1]}"
CHECKS = [*original.SIMPLE, c.BASE]
LOCK = "fa38fdd761bcfdb34cb270d061caf79ec8d6543c"


def inputs(extra):
    columns = [*c.KEYS, "days365", "risk365", "days700", "risk700"]
    old = original.frozen()
    other = pd.read_csv(HERE / "alternative.csv", float_precision="round_trip")
    if set(other.model) != {"prevalence", "fractional"}:
        raise ValueError("Missing earlier controls")
    combined = pd.concat(
        [old[columns], other[columns], extra[columns]], ignore_index=True
    )
    expected = pd.MultiIndex.from_product(
        [range(3), c.SIZES, ARMS, combined.model.unique()], names=c.KEYS
    )
    if len(expected) != 372 or not combined.set_index(
        c.KEYS, verify_integrity=True
    ).index.sort_values().equals(expected.sort_values()):
        raise ValueError("Unequal comparison")
    if not all(
        combined[f"risk{h}"].between(0, 1).all()
        and combined[f"days{h}"].between(0, h).all()
        for h in HORIZONS
    ):
        raise ValueError("Invalid forecast")
    return combined


def reverse(name):
    # Use the unmodified grader with an exchange of the two model names.
    return {TARGET: original.FINAL, original.FINAL: TARGET}.get(name, name)


def original_scores(data):
    errors, contrasts, support = original.losses(data, original.frozen())
    summary, _ = original.evaluate(data, errors)
    for key, x in [
        ("brier", summary),
        ("arm_contrasts", contrasts),
        ("censoring", support),
    ]:
        save(key + ".csv", x, False)
    return errors


def decision(t):
    full = t[t["size"].eq("full")].set_index("model", verify_integrity=True)
    checks = full.loc[CHECKS].copy()
    x = full.loc[TARGET]
    if not (x.advantage == x.low == x.high == x.relative_gain == 0):
        raise ValueError("Wrong challenger")
    both = all(x[f"brier{h}"] < checks.at["arm", f"brier{h}"] for h in HORIZONS)
    clear = (checks.relative_gain >= 0.05) & (checks.low > 0)
    clear.loc["arm"] &= both
    if not checks.passes.equals(clear):
        raise ValueError("Incorrect decision")
    ordered = bool(x.average < full.at[SHUFFLED, "average"])
    return {
        "primary": TARGET,
        "all_simple": bool(clear.loc[list(original.SIMPLE)].all()),
        "both_horizons": bool(both),
        "resample": bool(clear.loc[c.BASE]),
        "beats_shuffle": ordered,
        "next_dataset": bool(clear.all() and ordered),
        "paired_draws": 5000,
        "passes": dict(zip(clear.index, clear.tolist(), strict=True)),
    }


def grade(data, forecasts):
    old = original_scores(data)
    errors, contrasts, support = original.losses(data, forecasts)
    for k, v in old.items():
        np.testing.assert_array_equal(v, errors[k])
    save("censoring.csv", support, False)
    if len(errors) != 62 or len(contrasts) != 744:
        raise ValueError("Missing score")
    swap = {(s, reverse(k)): v for (s, k), v in errors.items()}
    summary, simple = original.evaluate(data, swap)
    summary["model"] = summary.model.map(reverse)
    summary = summary.sort_values(["size", "average", "model"]).reset_index(drop=True)
    if not np.isfinite(summary.select_dtypes("number")).all().all():
        raise ValueError("Nonfinite score")
    result = decision(summary)
    if result["all_simple"] != simple:
        raise ValueError("Original grader disagrees")
    return summary, contrasts, result


def contrast_table(contrasts):
    out = []
    for values, g in contrasts.groupby(["size", "model", "metric", "day"]):
        if set(g.fold) != {0, 1, 2} or len(g) != 3:
            raise ValueError("Incomplete contrasts")
        scale = 100 if values[2] == "risk" else 1
        out.append(
            dict(
                zip(["size", "model", "metric", "day"], values, strict=True),
                observed=scale * g.actual.mean(),
                forecast=scale * g.pred.mean(),
                mae=scale * g.error.abs().mean(),
                worst=scale * g.error.abs().max(),
                same_direction=int((np.sign(g.actual) == np.sign(g.pred)).sum()),
            )
        )
    return pd.DataFrame(out)


def summarize():
    h = pd.read_csv(P / "diagnostics.csv", float_precision="round_trip")
    t = h.groupby(["size", "recipe", "mode", "step"], as_index=False).agg(
        draw_sets=("seed", "size"),
        negative=("negative", "mean"),
        beyond=("beyond", "mean"),
        max_negative=("negative", "max"),
        max_beyond=("beyond", "max"),
        zero=("hard", lambda a: int(a.eq(0).sum())),
        one=("hard", lambda a: int(a.eq(1).sum())),
    )
    if len(t) != 30 or not t.draw_sets.eq(12).all():
        raise ValueError("Missing training runs")
    return t


def evaluate(check):
    data = c.read_time()
    c.check_source(data)
    pred = inputs(c.frozen())
    summary, contrasts, result = grade(data, pred)
    files = {
        "brier": summary,
        "contrasts": contrasts,
        "differences": contrast_table(contrasts),
        "diagnostics_summary": summarize(),
    }
    for key, table in files.items():
        save("conditional/" + key + ".csv", table, not check)
    names = [
        "lock.json",
        "../conditional_eval.py",
        "../accuracy.py",
        *(s + ".csv" for s in files),
    ]
    record = {
        "lock": LOCK,
        "decision": result,
        "files": {n: c.stamp(P / n) for n in names},
    }
    path = P / "evaluation.json"
    if check:
        if json.loads(path.read_text()) != record:
            raise ValueError("Changed evaluation")
    else:
        path.write_text(
            json.dumps(record, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )
    print(
        summary[
            summary.model.isin(
                [TARGET, c.BASE, SHUFFLED, *original.SIMPLE, original.FINAL]
            )
        ]
        .round(6)
        .to_string(index=False)
    )
    print(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    evaluate(**vars(p.parse_args()))
