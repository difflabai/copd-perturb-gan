"""Learn and lock equal-budget selections before joining listed measurements."""

import argparse
from unittest.mock import patch

import numpy as np
import pandas as pd

from common import HERE, LABELS, PINS, SEEDS, fingerprint, load, publish, scope, source
from coverage_inputs import CELLS
from coverage_scores import OUTCOME, PENDING
from gemma_features import COLS, DIRECT, NETWORK, REFS, run
from gemma_inputs import OUT, ROUND, SINGLE, SIZE

BASE = ["Mean", "Median", "Direct ridge", "Reference ridge", "Full ridge"]
GEM = "CellGemma only"
ABLATE = ["Without CellGemma 22", "Without CellGemma 251"]
CONTROLS = [f"{s} {n}" for s in ["Gaussian", "Uniform"] for n in [22, 251]]
METHODS = [*BASE, *NETWORK.values(), GEM, *SEEDS, *ABLATE, *CONTROLS]
BEFORE = ["Paired " + s for s in SEEDS]
KEYS = ["comparison", "key", "name", "family", "n"]
SIDES = ["low", "high"]
PINNED = [
    "prompts.csv",
    "roster.csv",
    "inputs.csv",
    "inference.json",
    "reference.csv",
    "lines.csv",
    "plates.csv",
    "states.npz",
    "features.csv",
    "transforms.csv",
    "training_22.json",
    "training_251.json",
    "proposals_22.csv.gz",
    "proposals_251.csv.gz",
    "search.csv",
    "weights.csv",
    "ridge.csv",
    "predictions.csv",
    "ranks.csv",
    "choices.csv",
]


def files(d):
    return [
        OUT / "design.csv",
        OUT / "reference_samples.csv",
        HERE / "coverage" / d / "ranks.csv",
        HERE / "GEMMA_PLAN.md",
        *[OUT / d / k for k in PINNED],
    ]


def hashes(d):
    return {str(p.relative_to(HERE)): fingerprint(p) for p in files(d)}


def proposal(d, x, check, replay):
    import fit
    from fixed import SEEDS as NUMBERS
    from fixed import emit

    f = OUT / d
    dev = x.fold.ge(0).to_numpy()
    raw = x[COLS].to_numpy()
    y = x.label.to_numpy()
    if np.isfinite(y[~dev]).any() or not np.isfinite(y[dev]).all():
        raise ValueError("Labels")
    z, mu, sd = fit.normalize(raw, dev)
    if not np.isfinite(z).all() or (sd <= 0).any():
        raise ValueError("Scale")
    publish(
        f / "transforms.csv",
        pd.DataFrame({"feature": COLS, "mean": mu, "scale": sd}),
        check,
    )
    log = []
    vectors = {}

    def emit_run(path, value, verify):
        emit(f / path, value, verify)

    with patch.multiple(fit, HERE=f, FEATURES=COLS, emit=emit_run):
        for seed in NUMBERS:
            v, s = fit.candidates(x, seed, check, replay)
            log.extend(s)
            # These two diagnostics in the previous study used a different set of columns.
            del v[f"Remove new {seed}"], v[f"Measured {seed}"]
            mask = v[f"ParticleGAN {seed}"].copy()
            mask[len(REFS) :] = 0
            v[f"Without CellGemma {seed}"] = mask
            vectors.update(v)
    publish(f / "search.csv", pd.DataFrame(log), check)
    publish(
        f / "weights.csv",
        pd.DataFrame(vectors, index=COLS).T.rename_axis("model").reset_index(),
        check,
    )
    scores = {m: z @ vectors[m] for m in SEEDS + ABLATE + CONTROLS}
    ridge = []
    for model, fields in zip(BASE[2:], [DIRECT, REFS, COLS], strict=True):
        b, intercept = fit.regression(raw, y, [COLS.index(k) for k in fields], dev)
        scores[model] = raw @ b + intercept
        ridge.append(
            {"model": model, "intercept": intercept, **dict(zip(COLS, b, strict=True))}
        )
    publish(f / "ridge.csv", pd.DataFrame(ridge), check)
    scores[GEM] = x[list(NETWORK.values())].mean(axis=1)
    a = x.assign(**scores)
    if not np.isfinite(a[METHODS]).all().all():
        raise ValueError("Scores")
    return a.loc[~dev, [*KEYS, "side", "pert_dose", *METHODS]].reset_index(drop=True)


def order(x, names):
    # No rounding or outcome tie breaks.
    out = x.copy()
    for m in names:
        if not np.isfinite(x[m]).all() or not x.key.is_unique:
            raise ValueError("Incomplete ranking")
        index = x.sort_values([m, "key"], ascending=[False, True]).index
        out.loc[index, "Rank " + m] = np.arange(1, len(x) + 1)
        out["Rank " + m] = out["Rank " + m].astype(int)
    return out


def rank(d, pred):
    results = []
    choices = []
    earlier = load(HERE / "coverage" / d / "ranks.csv")
    for group in [SINGLE, OUTCOME, PENDING]:
        a = pred[pred.comparison.eq(group)].copy()
        names = METHODS.copy()
        if group == SINGLE:
            r = a.drop(columns="side")
            if len(r) != SIZE[d] or not r.key.is_unique:
                raise ValueError("Single inputs")
        else:
            if not a.groupby("key").size().eq(2).all() or not set(a.side) == set(SIDES):
                raise ValueError("Pair")
            p = a.pivot(index=KEYS, columns="side", values="pert_dose")[SIDES]
            if not (p.low * 2 <= p.high).all():
                raise ValueError("Levels")
            r = p.join(a.groupby(KEYS)[METHODS].min()).reset_index()
            prev = earlier.loc[
                earlier.comparison.eq(group), ["key", "family", "n", *SIDES, *SEEDS]
            ]
            r = r.merge(
                prev.rename(columns=dict(zip(SEEDS, BEFORE, strict=True))),
                on=["key", "family", "n", *SIDES],
                validate="1:1",
            )
            if len(prev) != len(r) or len(r) * 2 != len(a):
                raise ValueError("Different comparisons")
            names += BEFORE
        r = order(r, names)
        results.append(r)
        for m in names:
            z = r.sort_values("Rank " + m).head(10)
            for i, k in enumerate(z.key):
                choices.append(
                    {"comparison": group, "model": m, "rank": i + 1, "key": k}
                )
    return pd.concat(results, ignore_index=True).sort_values(
        ["comparison", "key"], ignore_index=True
    ), pd.DataFrame(choices)


def register(d, picks, check):
    from fixed import emit

    where = scope(d).parent / "rounds" / ROUND
    h = picks[picks.comparison.eq(SINGLE)]
    lists = {m: t.key.tolist() for m, t in h.groupby("model")}
    if set(lists) != set(METHODS) or any(
        len(set(ids)) != min(10, SIZE[d]) for ids in lists.values()
    ):
        raise ValueError("Different budgets")
    emit(where / "PROTOCOL.md", (HERE / "GEMMA_PLAN.md").read_text(), check)
    emit(where / "picks.json", lists, check)
    extra = " All seven drugs must appear in each list." if d == "alz" else ""
    emit(
        where / "round.json",
        {
            "title": LABELS[d] + " · can we use one drug concentration?",
            "endpoint": f"At one concentration after 24 hours in {CELLS[d]}, the first RNA plate and the remaining plates combined must each beat the original gene threshold.",
            "design": f"Historical check. Each method picks {min(10, SIZE[d])} of {SIZE[d]} drugs without an eligible pair.{extra} This tests a prediction. Passing at one concentration cannot establish a two-level signal or a treatment benefit.",
            "source": f"research/rounds/{ROUND}/PROTOCOL.md",
        },
        check,
    )


def lock(d, check, replay):
    source(d)
    x = run(d, check)
    scores = proposal(d, x, check, replay)
    publish(OUT / d / "predictions.csv", scores, check)
    ranks, picks = rank(d, scores)
    publish(OUT / d / "ranks.csv", ranks, check)
    publish(OUT / d / "choices.csv", picks, check)
    register(d, picks, check)
    publish(OUT / d / "lock.json", hashes(d), check)
    print(
        d,
        "checked" if check else "locked",
        len(scores),
        len(ranks),
        len(picks),
        flush=True,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    lock(args.disease, args.check, args.replay)
