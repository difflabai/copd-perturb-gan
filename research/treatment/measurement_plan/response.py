"""Train the same 16-weight search with separate cell responses in place of amounts."""

import argparse
from unittest.mock import patch

import numpy as np
import pandas as pd

from common import (
    HERE,
    LABELS,
    MODELS,
    PAIR,
    PINS,
    SEEDS,
    fingerprint,
    load,
    publish,
    same,
    source,
)
from rank import ordering, predict

MAIN = "in range"
WIDE = "without cap"
UNKNOWN = "missing"
TRAIN = "development"
SIDE = ["Lower response", "Higher response"]
LEVEL = ["Log low", "Log high"]
REF = ["Median", "Direct ridge", "Full ridge"]
BASE = REF + SEEDS
PANELS = [MAIN, WIDE, UNKNOWN]
ROUND = "2026-12-17-cell-responses"


def columns(lines):
    # One vote per line, based on its weaker technical response at this level.
    a = lines[lines.scope.eq("all")].copy()
    if not a.plates.ge(2).all() or a.duplicated(PAIR + ["pert_dose", "line"]).any():
        raise ValueError("Duplicated or missing plate groups")
    if not (a.pert_dose.eq(a.low) | a.pert_dose.eq(a.high)).all():
        raise ValueError("Unexpected amount")
    if not a.groupby(PAIR + ["line"]).size().eq(2).all():
        raise ValueError("Unpaired cell line")
    a["endpoint"] = np.where(a.pert_dose.eq(a.low), SIDE[0], SIDE[1])
    a["weaker"] = a[["first_direct", "later_direct"]].min(axis=1, skipna=False)
    if a.weaker.isna().any():
        raise ValueError("Missing source response")
    return a.groupby(PAIR + ["endpoint"]).weaker.median().unstack().reset_index()


def prepare(d, root, make, check):
    folder = root / "paired_levels"
    out = HERE / d / "response"
    old = load(folder / "features.csv")
    old = old[old.scope.eq("all")].copy()
    missing = load(HERE / d / "features.csv")
    frozen = load(HERE / d / "predictions.csv")
    extra = missing.merge(frozen[PAIR + ["family"]], on=PAIR, validate="1:1")
    extra["fold"] = -1
    extra["panel"] = UNKNOWN
    extra["label"] = np.nan
    raw = pd.concat([old, extra], ignore_index=True)
    z = []
    for panels, f in [
        ([MAIN], folder / "cap_lines.csv.gz"),
        ([TRAIN, WIDE], folder / "all_lines.csv.gz"),
        ([UNKNOWN], root / "matched_cells/lines.csv.gz"),
    ]:
        lines = load(f)
        if UNKNOWN in panels:
            lines = lines[lines.purpose.eq("blood")].assign(purpose="benchmark")
        lines = lines[lines.scope.eq("all")]
        before = raw[raw.panel.isin(panels)]
        derived = make.measures(lines).merge(columns(lines), on=PAIR, validate="1:1")
        if len(before) != len(derived) or set(before.key) != set(derived.key):
            raise ValueError("Eligibility")
        sub = before.merge(derived[PAIR + SIDE], on=PAIR, validate="1:1")
        same(
            sub[make.VARS + ["n"]],
            derived.set_index("key").loc[sub.key, make.VARS + ["n"]],
        )
        z.append(sub)
    a = pd.concat(z, ignore_index=True).sort_values(["panel", "key"], ignore_index=True)
    a = a[
        [
            "panel",
            "key",
            "family",
            "fold",
            "n",
            "low",
            "high",
            "label",
            *make.VARS,
            *SIDE,
        ]
    ]
    cols = make.VARS[:-2] + SIDE
    if (
        not a.panel.eq(TRAIN).equals(a.label.notna())
        or not a.fold.ge(0).equals(a.label.notna())
        or a.family.isna().any()
        or a.groupby("family").fold.nunique().max() != 1
        or not a.n.ge(3).all()
        or (a.low * 2 > a.high).any()
        or not np.isfinite(a[cols]).all().all()
        or a[a.panel.eq(UNKNOWN)].key.isin(a[a.panel.eq(MAIN)].key).any()
        or set(a.fold) != set(range(-1, 5))
    ):
        raise ValueError("Split or input error")
    if len(cols) != 16 or set(LEVEL) & set(cols):
        raise ValueError("Amount feature in refit")
    publish(out / "features.csv", a, check)
    sources = (
        [
            folder / f
            for f in [
                "features.csv",
                "predictions.csv.gz",
                "transforms.csv",
                "weights.csv",
                "ridge.csv",
                "all_lines.csv.gz",
                "cap_lines.csv.gz",
                "make.py",
            ]
        ]
        + [
            root / "matched_cells" / k
            for k in ["lines.csv.gz", "features.py", "fixed.py", "fit.py"]
        ]
        + [root / "repurpose" / k for k in ["search.py", "release.py"]]
        + [root / "formulation.source.json"]
    )
    publish(
        out / "parents.json",
        {str(path.relative_to(root)): fingerprint(path) for path in sources},
        check,
    )
    return a, cols


def prior(d, root, make, a):
    folder = root / "paired_levels"
    u = a[a.panel.ne(TRAIN)]
    original = predict(root, u, make.VARS)
    target = load(folder / "predictions.csv.gz")
    pending = load(HERE / d / "predictions.csv").assign(panel=UNKNOWN)
    prev = pd.concat([target, pending], ignore_index=True).set_index(["panel", "key"])
    same(original[MODELS], prev.loc[u.set_index(["panel", "key"]).index, MODELS])
    original = original.add_prefix("Old ")
    fixed = u.copy()
    trans = load(folder / "transforms.csv").set_index("feature")
    fixed[LEVEL] = np.broadcast_to(trans.loc[LEVEL, "mean"].to_numpy(), (len(fixed), 2))
    diagnosis = predict(root, fixed, make.VARS)[BASE[1:]].add_prefix("Centered ")
    train = a[a.panel.eq(TRAIN)]
    support = set(train[["low", "high"]].itertuples(index=False, name=None))
    oldz = (u[LEVEL] - trans.loc[LEVEL, "mean"]) / trans.loc[LEVEL, "scale"]
    dist = pd.DataFrame(
        {
            "exact_training_pair": [
                t in support
                for t in u[["low", "high"]].itertuples(index=False, name=None)
            ],
            "outside_training_range": (
                u[LEVEL].gt(train[LEVEL].max()) | u[LEVEL].lt(train[LEVEL].min())
            ).any(axis=1),
            "max_abs_standardized_log": oldz.abs().max(axis=1),
        },
        index=u.index,
    )
    return pd.concat([dist, original, diagnosis], axis=1)


def lock(d, check, replay):
    root, make = source(d)
    import fit
    from fixed import LINE, emit
    from fixed import SEEDS as NUMBERS

    out = HERE / d / "response"
    a, cols = prepare(d, root, make, check)
    old = prior(d, root, make, a)
    use = a.fold.ge(0).to_numpy()
    raw = a[cols].to_numpy()
    y = a.label.to_numpy()
    z, mu, sd = fit.normalize(raw, use)
    if (sd <= 0).any() or not np.isfinite(z).all():
        raise ValueError("Invalid normalization")
    publish(
        out / "transforms.csv",
        pd.DataFrame({"feature": cols, "mean": mu, "scale": sd}),
        check,
    )
    w, log = {}, []

    def emit_run(path, value, verify):
        emit(out / path, value, verify)

    with patch.multiple(fit, HERE=out, FEATURES=cols, emit=emit_run):
        for seed in NUMBERS:
            v, results = fit.candidates(a, seed, check, replay)
            # The old swap diagnostic referred to different columns.
            del v[f"Remove new {seed}"], v[f"Measured {seed}"]
            swap = v[f"ParticleGAN {seed}"].copy()
            swap[:7] += swap[7:14]
            swap[7:14] = 0
            v[f"Direct swap {seed}"] = swap
            w.update(v)
            log.extend(results)
    publish(
        out / "weights.csv",
        pd.DataFrame(w, index=cols).T.rename_axis("model").reset_index(),
        check,
    )
    publish(out / "search.csv", pd.DataFrame(log), check)
    scores = {k: z @ v for k, v in w.items()}
    ridges = []
    for frac in [25, 50, 75, 100]:
        keep = fit.smaller(a, frac)
        if (keep & ~use).any():
            raise ValueError("Held labels used")
        for name, fields in [("Full ridge", cols), ("Direct ridge", make.VIEWS + SIDE)]:
            b, intercept = fit.regression(raw, y, [cols.index(k) for k in fields], keep)
            label = name if frac == 100 else f"{name} {frac}%"
            scores[label] = raw @ b + intercept
            ridges.append(
                dict(
                    model=label,
                    percent=frac,
                    drugs=keep.sum(),
                    families=a[keep].family.nunique(),
                    intercept=intercept,
                    **dict(zip(cols, b, strict=True)),
                )
            )
    publish(out / "ridge.csv", pd.DataFrame(ridges), check)
    for col in ["Mean", "Median", *SIDE]:
        scores[col] = a[col]
    scores["Weaker median"] = a[SIDE].min(axis=1)
    measured = pd.DataFrame(scores).loc[~use].copy()
    if not np.isfinite(measured.to_numpy()).all():
        raise ValueError("Invalid scores")
    detail = old.iloc[:, :3]
    scores = pd.concat([measured, old.iloc[:, 3:]], axis=1)
    output = pd.concat(
        [a.loc[~use, ["panel", "key", "family", "n", "low", "high"]], detail, scores],
        axis=1,
    )
    emit(out / "predictions.csv.gz", output, check)
    rows = []
    for panel, q in output.groupby("panel"):
        for label in scores:
            order = q.sort_values([label, "key"], ascending=[False, True])
            for i, (_, r) in enumerate(order.iloc[:10].iterrows(), 1):
                rows.append(
                    {
                        "panel": panel,
                        "model": label,
                        "rank": i,
                        "key": r.key,
                        "family": r.family,
                        "score": r[label],
                    }
                )
        if panel == UNKNOWN:
            v = ordering(q[["key", "family", "low", "high", "n", *MODELS]].copy())
            v.insert(0, "disease", d)
            publish(out / "missing.csv", v, check)
    lists = pd.DataFrame(rows)
    publish(out / "lists.csv", lists, check)
    primary = lists[lists.panel.eq(MAIN)]
    count = output.panel.eq(MAIN).sum()
    if count >= 10:
        report = root.parent / "rounds" / ROUND
        emit(
            report / "PROTOCOL.md",
            (HERE / "RESPONSE_PLAN.md")
            .read_text()
            .replace(
                "](PLAN.md)",
                "](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/PLAN.md)",
            )
            .replace(
                "](../paired_levels/PLAN.md)",
                "](../../treatment/paired_levels/PLAN.md)",
            ),
            check,
        )
        emit(
            report / "picks.json",
            {label: rows.key.tolist() for label, rows in primary.groupby("model")},
            check,
        )
        emit(
            report / "round.json",
            {
                "title": LABELS[d] + " · ranking by cell response at two levels",
                "endpoint": f"The first plate and the remaining plates together must each clear the earlier direct gene threshold at both levels in {LINE} at 24 hours.",
                "design": f"Historical replay of ten choices among {count} medicines with two repeated levels inside the blood estimate. Whole drug families held out. Cell response replaces concentration as a predictor. No treatment inference.",
                "source": f"research/rounds/{ROUND}/PROTOCOL.md",
            },
            check,
        )
    files = [
        "features.csv",
        "parents.json",
        "predictions.csv.gz",
        "missing.csv",
        "transforms.csv",
        "weights.csv",
        "ridge.csv",
        "search.csv",
        "lists.csv",
    ] + [
        f"{kind}_{seed}.{ext}"
        for seed in NUMBERS
        for kind, ext in [("training", "json"), ("proposals", "csv.gz")]
    ]
    publish(out / "lock.json", {f: fingerprint(out / f) for f in files}, check)
    print(
        d, len(a[use]), "development,", len(output), "scored", scores.shape[1], "rules"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("disease", choices=PINS)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    lock(args.disease, args.check, args.replay)
