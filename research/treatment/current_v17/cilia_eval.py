"""Reapply paired donor, airway, exposure and processing controls to locked directions."""

import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import cilia_decode as cd
import cilia_fit as c
from cilia_fit import a, pm
from cilia_fit import validation as val

PRIMARY = "mixed21"
MEASURED = "direct"
BASIC = [
    "direct",
    "projected",
    "pg3000",
    "conditional643000",
    "separate3000",
    "ridge",
    "foxj1",
]
TESTS = ["direct", "projected", "pg3000", "separate3000", "mixed17", PRIMARY]
SEEDS = ("mean", *a.SEEDS)
MIXED = ("mixed21", "mixed17")


def by_step(label, step):
    return label if step == a.STEPS[-1] else f"{label}_{step}"


def mean_shift(state, step, beta):
    x = state[f"support_{step}"].astype(float)
    return (x[1].mean(0) - x[0].mean(0)) @ beta


def profile(f, arm):
    models = [c.load(f.space, arm, k) for k in a.SEEDS]
    for step in a.STEPS:
        v = np.stack([mean_shift(s, step, f.loadings) for s in models])
        yield step, np.stack([v.mean(0), *v])


def axes(x):
    c.lock(x)
    previous = pd.concat(
        [
            pd.read_csv(c.OLD / name, index_col="gene", float_precision="round_trip")
            for name in ["axes.csv.gz", "separate_axes.csv.gz"]
        ],
        axis=1,
        verify_integrity=True,
    )
    if not previous.index.equals(x.columns) or not previous.index.is_unique:
        raise ValueError("Order changed")
    out = {}
    train = []
    for k, n, f in c.folds(x):
        prefix = f"pair{k}_size{n}_"
        for m in ["zero", *BASIC]:
            out[prefix + m] = previous[prefix + m].to_numpy()
        for m, v in [
            (MEASURED, f.direct),
            ("projected", f.mean),
            ("ridge", f.ridge),
            ("foxj1", f.marker),
        ]:
            np.testing.assert_allclose(out[prefix + m], v, rtol=2e-10, atol=1e-11)
        for arm, label in zip(c.ARM, MIXED, strict=True):
            for step, v in profile(f, arm):
                name = by_step(label, step)
                out[prefix + name] = v[0]
                for seed, b in zip(SEEDS, v, strict=True):
                    train.append(
                        {
                            "fold": k,
                            "limit": n,
                            "training": len(f.train),
                            "held": len(f.hold),
                            "model": label,
                            "step": step,
                            "seed": seed,
                            "ratio": val.norm(b) / val.norm(f.mean),
                            "cosine": val.unit(f.mean) @ val.unit(b),
                            "between": val.unit(v[1]) @ val.unit(v[2]),
                        }
                    )
    t = pd.DataFrame(out, index=previous.index)
    if not np.isfinite(t).all().all():
        raise ValueError("Invalid references")
    return t, pd.DataFrame(train)


def reference(d, n, names=None):
    if names is None:
        names = [*BASIC, *(by_step(m, k) for m in MIXED for k in a.STEPS)]
    refs = {}
    for profile in cd.rules.PROFILES:
        refs[profile] = d[[f"{profile}_size{n}_{label}" for label in names]].set_axis(
            names, axis=1
        )
    return refs


def old_equal(df, previous, keys, fields, names):
    def view(df):
        return (
            df[df.method.isin(names)]
            .set_index(keys, verify_integrity=True)
            .sort_index()[fields]
        )

    x, y = view(df), view(pd.read_csv(c.OLD / previous))
    pd.testing.assert_frame_equal(x, y, check_dtype=False, atol=5.0e-10, rtol=5.0e-9)


def validate(folder, x, d):
    root = folder / "cilia"
    timeline, days = val.trajectories(val.course(root), d)
    people = pd.DataFrame(
        [*val.held(x, d), *timeline, *val.atlas(root, d), *val.atlas(root, d, "rustam")]
    )
    people["donor"] = people.donor.astype(str)
    old_equal(
        people,
        "validation.csv",
        ["study", "donor", "method", "limit"],
        ["cosine", "mse", "direction", "ordered"],
        ["direct", "ridge", "pg3000", "zero", "projected", "foxj1"],
    )
    table = pd.DataFrame(val.summarize(people))
    old_equal(
        table,
        "summary.csv",
        ["study", "subset", "method", "limit"],
        ["n", "genes", "cosine", "mse", "direction", "ordered"],
        ["direct", "ridge", "pg3000", "zero", "projected", "foxj1"],
    )
    full = table[(table["limit"] == 12) & (table.subset == "all")]
    if (
        full[(full.study == "differentiation") & (full.method == PRIMARY)].n.item()
        != 12
    ):
        raise ValueError("Paired donors")
    return table, people, days


def choices(states, d):
    detail = []
    rows = []
    measured = pd.read_csv(cd.BASE / "paired.csv").set_index(
        "drug", verify_integrity=True
    )
    if len(measured) != 4 or set(measured.higher_fraction) != {"low"}:
        raise ValueError("Original measurements")
    for n in pm.SIZES:
        ref = reference(d, n)
        pred = cd.rules.predictions(states, ref)
        picked = cd.choose(pred, list(ref["pair0"]))
        if n == 12:
            cd.match(
                picked,
                "choices.csv",
                [
                    "pg3000",
                    "direct",
                    "ridge",
                    "foxj1",
                    "separate3000",
                    "projected",
                    "lower",
                    "constant",
                ],
                ["drug", "rule", "check"],
                ["low_score", "high_score"],
                ["selected_low", "tie"],
            )
        picked = picked.join(
            measured, on="drug", validate="many_to_one", rsuffix="_pair"
        )
        if (
            picked.registered.isna().any()
            or not picked.high_disruption_reported.eq(True).all()
        ):
            raise ValueError("Different structure calls")
        picked["disrupted"] = ~picked.selected_low & picked.high_disruption_reported
        rows.append(picked.assign(limit=n))
        detail.append(pred.assign(limit=n))
    return pd.concat(rows, ignore_index=True), pd.concat(detail, ignore_index=True)


def quercetin(folder, d):
    with patch.object(sys, "path", [str(cd.BASAL), str(c.OLD), *sys.path]):
        import evaluate

        if Path(evaluate.__file__).parent != cd.BASAL:
            raise ImportError("Wrong basal loader")
        _, older, v, q, shared, _ = evaluate.experiment(folder)
    rows = []
    refs = reference(d, 12)
    for profile, _, test in pm.cohort.split():
        f = int(profile[-1])
        donors = v.columns[test].to_list()
        train, hold = pm.split(f, 12)
        if set(donors) & set(np.array(pm.SUBJECTS)[train]) or set(donors) & set(
            pm.SUBJECTS
        ) != {pm.SUBJECTS[i] for i in hold if i >= 6}:
            raise ValueError("Training overlap")
        reference_df = refs[profile]
        if not v.index.equals(reference_df.index):
            raise ValueError("Different symbols")
        for name, delta in [("quercetin", q - v), ("reprocessed_vehicle", v - older)]:
            keys = [v.columns[j] for j in test if name == "quercetin" or shared[j]]
            if not keys:
                continue
            for row in cd.rules.scores(delta[keys], reference_df).itertuples():
                u = reference_df[row.rule].to_numpy()
                z = delta[row.exposure].to_numpy()
                scale = (
                    (u @ z) / (u @ u) if row.rule not in ("foxj1", "ridge") else np.nan
                )
                rows.append(
                    {
                        "profile": profile,
                        "donor": row.exposure,
                        "contrast": name,
                        "rule": row.rule,
                        "genes": row.genes,
                        "cosine": row.score,
                        "fraction": scale,
                    }
                )
    frame = pd.DataFrame(rows)
    keep = frame[(frame.rule == "direct") | (frame.rule == "pg3000")].reset_index(
        drop=True
    )
    keys = ["profile", "donor", "contrast", "rule"]
    old = pd.read_csv(c.OLD / "quercetin.csv")
    old = old[old.rule.isin(keep.rule.unique())]
    pd.testing.assert_frame_equal(
        keep.set_index(keys).sort_index(),
        old.set_index(keys).sort_index(),
        check_dtype=False,
        rtol=1.0e-8,
        atol=1.0e-10,
    )
    return frame


def decide(table, train, picked):
    t = train[
        (train["limit"] == 12)
        & (train.model == PRIMARY)
        & (train.step == 3000)
        & (train.seed == "mean")
    ]
    if len(t) != 4:
        raise ValueError("Incomplete training")
    full = table[(table["limit"] == 12) & (table.subset == "all")].set_index(
        ["study", "method"], verify_integrity=True
    )

    def lookup(study, metric, m=PRIMARY):
        return float(full.loc[(study, m), metric])

    answers = {
        "norm": 0.80 <= t.ratio.mean() <= 1.20,
        "cosine": t.cosine.mean() >= 0.90,
        "held": lookup("differentiation", "mse")
        < lookup("differentiation", "mse", "direct"),
        "independent": lookup("cilia_vs_Basal", "cos_low") > 0,
        "time": lookup("time", "ordered") >= lookup("time", "ordered", "direct"),
    }
    votes = (
        picked[(picked["limit"] == 12) & (picked.check == "full")]
        .groupby("rule")
        .selected_low.sum()
    )
    full_panel = bool(
        votes[PRIMARY] == 4 and votes[PRIMARY] > max(votes["direct"], votes["lower"])
    )
    return {
        "control": bool(answers["norm"] and answers["cosine"]),
        "transfer": bool(all(answers.values())),
        "checks": {k: bool(v) for k, v in answers.items()},
        "beat_exposure_rule": full_panel,
        "numerical_choices": int(votes[PRIMARY]),
        "eligible_pairs": int(
            picked[
                (picked.rule == PRIMARY)
                & (picked["limit"] == 12)
                & (picked.check == "full")
            ]
            .registered.ne("unknown")
            .sum()
        ),
    }


def run(folder, gemma, check):
    x = c.matrices(folder)
    d, train = axes(x)
    c.save("training.csv", train, check)
    table, people, days = validate(folder, x, d)
    c.save("summary.csv", table, check)
    c.save("validation.csv.gz", people, check)
    c.save("timeline.csv.gz", days, check)
    c.save("quercetin.csv", quercetin(folder, d), check)
    picked, detail = choices(cd.run(gemma, True), d)
    c.save("choices.csv.gz", picked, check)
    c.save("scores.csv.gz", detail, check)
    c.save("decision.json", decide(table, train, picked), check)
    print("Verified", len(people), "validation rows and", len(picked), "choices")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("gemma", type=Path)
    p.add_argument("--check", action="store_true")
    arg = p.parse_args()
    run(arg.src, arg.gemma, arg.check)
