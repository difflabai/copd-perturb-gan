"""Refit the same CellGemma and ParticleGAN models after restoring training amounts."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import gemma_features as gf
import gemma_rank as baseline
from common import HERE, LABELS, PINS, fingerprint, load, publish, same, scope, source
from coverage_inputs import CELLS, GROUP
from coverage_scores import OUTCOME, PENDING, project_sources
from extend_inputs import ALL, LOW, OUT, prompts, roster
from extend_retry import retry
from gemma_inputs import DEV, LEVEL, SINGLE
from gemma_inputs import OUT as PRIOR
from gemma_rank import KEYS, METHODS

SHA = "eeeddcbfbb424c797162af8bb86146ecefd5bdb4ffaf857f4583958f69681610"
MAIN = "lowest tested"
OLD = "previous"
REG = "2026-12-18-lower-amounts"
BATCHES = [OLD, LOW, ALL]
SIZES = {"copd": 0, "osteo": 56, "alz": 4}
COLUMNS = [*KEYS, "side", "pert_dose"]
REF = [
    "comparison",
    "key",
    "family",
    "n",
    "pert_dose",
    "side",
    "fold",
    "name",
    *gf.REFS,
    "label",
]


def read_extra(d):
    a = roster(d)
    lines = load(OUT / d / "lines.csv")
    if (
        lines.line.eq(CELLS[d]).any()
        or d == "alz"
        and lines.line.eq("NEU").any()
        or lines.duplicated(GROUP).any()
        or lines.plates.lt(2).any()
        or not np.isfinite(lines[gf.SOURCES]).all().all()
    ):
        raise ValueError("Invalid added references")
    z = gf.summarize(lines.assign(comparison=DEV))
    x = a.drop(columns="comparison").merge(z, on=[*LEVEL, "n"], validate="1:1")
    source_levels = load(
        scope(d) / "wider_plates/levels.csv.gz",
        usecols=[*LEVEL, "held", "plates", "first", "later_direct"],
    )
    x = x.merge(
        source_levels[source_levels.held.eq(0)],
        on=[*LEVEL, "plates"],
        how="left",
        validate="1:1",
    )
    if (
        len(a) != len(x)
        or len(z) != len(x)
        or x.isna().any().any()
        or x.plates.lt(2).any()
    ):
        raise ValueError("Lost training levels")
    x["label"] = x[["first", "later_direct"]].min(axis=1)
    x["side"] = np.where(x.lower, "lower", "other")
    if not np.isfinite(x.label).all() or x.fold.lt(0).any():
        raise ValueError("New test cases in training")
    with patch.multiple(gf, OUT=OUT, prompts=prompts):
        states = gf.directions(d, x)
    return x[REF], states


def pool(d):
    if baseline.hashes(d) != json.loads((PRIOR / d / "lock.json").read_text()):
        raise ValueError("Changed baseline")
    fixed = load(PRIOR / d / "reference.csv")
    t = gf.directions(d, fixed)
    x, s = read_extra(d)
    if [*fixed.columns] != REF or not fixed.fold.ge(0).equals(fixed.label.notna()):
        raise ValueError("Unexpected columns")
    a = pd.concat([fixed, x], ignore_index=True)
    used = a[a.fold.ge(0)]
    if (
        used.duplicated(LEVEL).any()
        or used.groupby("family").fold.nunique().max() != 1
        or set(used.family) & set(a[a.fold.lt(0)].family)
        or not np.isfinite(used.label).all()
        or not np.isfinite(a[gf.REFS]).all().all()
    ):
        raise ValueError("Contaminated training set")
    return a, {name: np.vstack([t[name], s[name]]) for name in gf.NETWORK}


def lower_selection(p, minimum):
    h = p[p.comparison.isin([SINGLE, OUTCOME]) & p.pert_dose.lt(minimum)]
    if h.duplicated(LEVEL).any():
        raise ValueError("Duplicated held level")
    return h.sort_values(LEVEL).drop_duplicates("key").copy()


def collapse(pred, minimum):
    parts = []
    single = pred[pred.comparison.eq(SINGLE)]
    first = lower_selection(pred, minimum).assign(comparison=MAIN)
    for a in [single, first]:
        parts.append(a[[*KEYS, "pert_dose", *METHODS]])
    for group in (OUTCOME, PENDING):
        q = pred[pred.comparison.eq(group)]
        doses = q.pivot(index=KEYS, columns="side", values="pert_dose")[["low", "high"]]
        if len(doses) * 2 != len(q) or not (doses.low * 2 <= doses.high).all():
            raise ValueError("Different test pair")
        parts.append(doses.join(q.groupby(KEYS)[METHODS].min()).reset_index())
    return pd.concat(parts, ignore_index=True).sort_values(
        ["comparison", "key"], ignore_index=True
    )


def rank(d, results):
    complete = []
    choices = []
    k = load(PRIOR / d / "roster.csv")
    minimum = k.loc[k.comparison.eq(DEV), "pert_dose"].min()
    prior = load(PRIOR / d / "ranks.csv")
    for stage, p in zip(BATCHES, results, strict=True):
        t = collapse(p, minimum)
        if t.comparison.eq(MAIN).sum() != SIZES[d]:
            raise ValueError("Primary count")
        for group, g in t.groupby("comparison", sort=True):
            r = baseline.order(g, METHODS)
            if group != MAIN and stage == OLD:
                old = prior[prior.comparison.eq(group)].sort_values("key")
                if old.key.tolist() != r.key.tolist():
                    raise ValueError("Changed test drugs")
                same(r[METHODS].values, old[METHODS].values)
                same(
                    r[["Rank " + m for m in METHODS]].values,
                    old[["Rank " + m for m in METHODS]].values,
                )
            complete.append(r.assign(training=stage, disease=d))
            for m in METHODS:
                top = r.sort_values("Rank " + m).head(10)
                for j, key in enumerate(top.key, 1):
                    choices.append(
                        {
                            "training": stage,
                            "comparison": group,
                            "model": m,
                            "rank": j,
                            "key": key,
                        }
                    )
    return pd.concat(complete, ignore_index=True), pd.DataFrame(choices)


def register(d, picks, check):
    if not SIZES[d]:
        return
    f = scope(d).parent / "rounds" / REG
    t = picks[picks.comparison.eq(MAIN) & picks.training.isin([OLD, LOW])]
    pairs = {
        f"{m} · {stage}": h.key.tolist()
        for (m, stage), h in t.groupby(["model", "training"])
    }
    if len(pairs) != len(METHODS) * 2 or any(
        len(v) != min(10, SIZES[d]) for v in pairs.values()
    ):
        raise ValueError("Incomplete lower shortlists")
    # The two other repositories do not contain the original sibling files.
    # Only expand the link destinations in the copies, keeping the locked plan intact.
    report = "https://github.com/difflabai/copd-perturb-gan/blob/6425847ca16ca215faf60cafeaa760a9c38911aa/research/treatment/measurement_plan/"
    protocol = (HERE / "EXTEND_PLAN.md").read_text()
    for filename in ("GEMMA.md", "GEMMA_PLAN.md"):
        protocol = protocol.replace(f"]({filename})", f"]({report}{filename})")
    publish(f / "PROTOCOL.md", protocol, check)
    publish(f / "picks.json", pairs, check)
    publish(
        f / "round.json",
        {
            "title": f"{LABELS[d]} · can training at lower amounts help?",
            "endpoint": f"At the lowest earlier test amount below the original training range for each drug in {CELLS[d]}, the first plate and the combined remaining plates must both clear the direct gene threshold after 24 hours.",
            "design": f"Historical replay using {SIZES[d]} drugs. Each method gets {min(10, SIZES[d])} choices with the previous and expanded training data. This is a single-amount check."
            + (" Every list contains all four drugs." if SIZES[d] < 10 else ""),
            "source": f"research/rounds/{REG}/PROTOCOL.md",
        },
        check,
    )


def hashes(d):
    f = OUT / d
    names = [
        OUT / "design.csv",
        OUT / "parents.csv",
        OUT / "reference_samples.csv",
        HERE / "EXTEND_PLAN.md",
        PRIOR / d / "lock.json",
    ]
    names.extend(
        f / k
        for k in (
            "inputs.csv",
            "inference.json",
            "prompts.csv",
            "states.npz",
            "plates.csv",
            "lines.csv",
            "ranks.csv",
            "choices.csv",
            "training_support.csv",
        )
    )
    for tag in (LOW, ALL):
        names.extend(
            f / tag / k
            for k in baseline.PINNED
            if k
            in {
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
            }
        )
    return {str(path.relative_to(HERE)): fingerprint(path) for path in names}


def training_support(d, tag, x, more=None):
    a = x[x.fold.ge(0)]
    q = x[x.fold.lt(0)][COLUMNS].copy()
    if more is not None:
        q = pd.concat([q, more], ignore_index=True)
    n = a.groupby("pert_dose").family.nunique()
    q["same_families"] = q.pert_dose.map(n).fillna(0).astype(int)
    q["within"] = q.pert_dose.between(n.index.min(), n.index.max())
    q["minimum"] = n.index.min()
    q["maximum"] = n.index.max()
    q["training"] = tag
    q["disease"] = d
    return q


def run(d, check, replay):
    source(d)
    a, v = pool(d)
    f = OUT / d
    first = load(PRIOR / d / "predictions.csv")
    past = a[~a.side.isin(["lower", "other"])]
    if len(past) != len(load(PRIOR / d / "reference.csv")):
        raise ValueError("Unexpected added levels")
    extra = load(HERE / "support" / d / "roster.csv")
    support = [training_support(d, OLD, past, extra)]
    all_predictions = [first]
    for tag in [LOW, ALL]:
        inside = (
            a.side.ne("other").to_numpy() if tag == LOW else np.ones(len(a), dtype=bool)
        )
        data = a.loc[inside].reset_index(drop=True)
        x = gf.stack(data, {m: s[inside] for m, s in v.items()})
        if (
            not x.fold.ge(0).equals(x.label.notna())
            or not np.isfinite(x[gf.COLS]).all().all()
        ):
            raise ValueError("Ineligible label")
        path = f / tag
        publish(path / "features.csv", x, check)
        with patch.object(baseline, "OUT", f), retry(d, path, replay):
            pred = baseline.proposal(tag, x, check, replay)
        if not pred[COLUMNS].equals(first[COLUMNS]):
            raise ValueError("Test inputs changed")
        same(pred[["Median", "Mean"]].values, first[["Median", "Mean"]].values)
        publish(path / "predictions.csv", pred, check)
        all_predictions.append(pred)
        support.append(training_support(d, tag, x, extra))
        print(d, tag, "rows", x.fold.ge(0).sum(), "held", len(pred), flush=True)
    publish(f / "training_support.csv", pd.concat(support, ignore_index=True), check)
    scores, picks = rank(d, all_predictions)
    publish(f / "ranks.csv", scores, check)
    publish(f / "choices.csv", picks, check)
    register(d, picks, check)
    publish(f / "lock.json", hashes(d), check)
    print(d, len(scores), len(picks), "checked" if check else "locked")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    if args.cache:
        project_sources(
            args.disease, args.cache, args.check, out=OUT, expected=SHA, paired=False
        )
    else:
        run(args.disease, args.check, args.replay)
