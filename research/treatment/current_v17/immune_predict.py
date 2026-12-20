"""Lock immune cell predictions before reading the trial."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import immune_fit as fit
import matched_predict as earlier
from immune_fit import DRUGS, GROUPS, PEOPLE, ROOT, a, d, mf, save
from matched_predict import MAP, METHODS, PG, RAW, unit


def supported(f):
    states = [fit.load(f.space, d.ARM, seed) for seed in a.SEEDS]
    v = {RAW: f.direct, MAP: f.projected}
    for k in a.STEPS:
        x = []
        for seed, s in zip(a.SEEDS, states, strict=True):
            q = s[f"support_{k}"].astype(float)
            if q.shape != (2, 64, 8):
                raise ValueError("Unexpected shape")
            diff = (q[1].mean(0) - q[0].mean(0)) @ f.loading
            if k == a.STEPS[-1]:
                v[f"seed_{seed}"] = diff
            x.append(diff)
        v[PG if k == a.STEPS[-1] else f"step_{k}"] = np.mean(x, axis=0)
    if set(v) != set(METHODS) or not np.isfinite(list(v.values())).all():
        raise ValueError("Missing laboratory result")
    return v


def per_person(pairs):
    return {(p.name, int(i)): supported(mf.build(p, i)) for p in pairs for i in PEOPLE}


def margins(pairs, models):
    byname = {p.name: p for p in pairs}
    for group in GROUPS:
        for drug, other in [("mac", "steroid"), ("steroid", "mac")]:
            key = group + "-" + drug
            p = byname[key]
            for i in PEOPLE:
                y = p.delta()[p.donor == i][0]
                for rule in METHODS + ["zero"]:
                    if rule == "zero":
                        values = earlier.score(np.zeros_like(y), y)
                        wrong = diff = np.nan
                    else:
                        right = models[key, i][rule]
                        decoy = models[group + "-" + other, i][rule]
                        values = earlier.score(right, y)
                        wrong = unit(decoy) @ unit(y)
                        diff = values["cosine"] - wrong
                    yield dict(
                        group=group,
                        drug=drug,
                        held=i,
                        rule=rule,
                        **values,
                        other=wrong,
                        margin=diff,
                        identified=int(diff > 0) if np.isfinite(diff) else np.nan,
                    )


def pooled(pairs, models):
    out = {}
    for p in pairs:
        for rule in METHODS:
            x = np.mean([models[p.name, i][rule] for i in PEOPLE], axis=0)
            if rule == RAW:
                np.testing.assert_allclose(x, p.delta().mean(0), atol=1.0e-12, rtol=0)
            out[p.name + "_" + rule] = pd.Series(x, index=p.genes)
    t = pd.DataFrame(out).rename_axis("gene").reset_index()
    if (
        t.shape != (20532, len(GROUPS) * len(DRUGS) * len(METHODS) + 1)
        or t.isna().any().any()
    ):
        raise ValueError("Incomplete lab")
    return t


def lock(check=True):
    files = [
        ROOT / f
        for f in (
            "inputs.json",
            "models.json",
            "lab.csv.gz",
            "held.csv",
            "summary.csv",
            "learning.csv",
        )
    ]
    files += [
        a.HERE / f
        for f in ("matched_predict.py", "immune_predict.py", "airway_direction.py")
    ]
    files += [
        mf.OUT / f
        for f in (
            "lab.csv.gz",
            "trial.csv",
            "panels.csv.gz",
            "laboratory.json",
            "models.json",
        )
    ]
    save("lock.json", {str(f.relative_to(a.HERE)): a.cd.stamp(f) for f in files}, check)


def run(folder, az, disarm, check):
    pairs = fit.prepare(folder, az, disarm)
    fit.lock(pairs)
    models = per_person(pairs)
    t = pd.DataFrame(margins(pairs, models))
    if len(t) != 192 or t.duplicated(["group", "drug", "held", "rule"]).any():
        raise ValueError("Incomplete donors")
    s = (
        t.groupby(["group", "drug", "rule"])
        .agg(
            donors=("held", "size"),
            cosine=("cosine", "mean"),
            mse=("mse", "mean"),
            positive=("direction", "sum"),
            identified=("identified", lambda x: x.sum(min_count=1)),
            margin=("margin", "mean"),
        )
        .reset_index()
    )
    u = pd.DataFrame(
        [v for p in pairs for i in PEOPLE for v in earlier.curve(p, i, 24)]
    )
    for name, tab in [
        ("lab.csv.gz", pooled(pairs, models)),
        ("held.csv", t),
        ("summary.csv", s),
        ("learning.csv", u),
    ]:
        save(name, tab, check)
    lock(check)
    print(len(models), "held predictions", len(t), "checks")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["folder", "az", "disarm"]:
        p.add_argument(k, type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.folder, args.az, args.disarm, args.check)
