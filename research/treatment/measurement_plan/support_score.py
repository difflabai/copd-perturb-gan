"""Use the saved one-amount model where only reference measurements exist."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

import gemma_features as gf
from common import PINS, SEEDS, load, publish, same, scope
from coverage_inputs import CELLS, GROUP
from coverage_scores import project_sources
from gemma_inputs import LEVEL
from gemma_inputs import OUT as FROZEN
from gemma_rank import ABLATE, BASE, CONTROLS, GEM, METHODS, hashes
from support_inputs import NEAR, ONE, OUT, PLAN, prompts, roster, source_plans

SHA = "917414a67485817758912dbd9620a022856e87fc9209c4c9c3c2fa3479ce3c1e"
NO_LINE = [*gf.NETWORK.values(), GEM]


def raw_features(d):
    x = load(OUT / d / "lines.csv")
    if (
        x.plates.lt(2).any()
        or not x.scope.eq("all").all()
        or x.duplicated(GROUP).any()
        or x.line.eq(CELLS[d]).any()
        or (d == "alz" and x.line.eq("NEU").any())
    ):
        raise ValueError("Incomplete references")
    ref = gf.summarize(x.assign(comparison=ONE))
    a = roster(d)
    b = a.merge(ref, on=gf.IDS, how="left", validate="1:1")
    have = b.comparison.eq(ONE)
    if (
        len(b) != len(a)
        or len(ref) != have.sum()
        or not b[gf.REFS].notna().all(axis=1).equals(have)
        or b.loc[~have, gf.REFS].notna().any().any()
    ):
        raise ValueError("Do not invent other-cell measurements")
    old = load(OUT / "design.csv")
    job = old[old.disease.eq(d)]
    if (
        len(b[have].merge(job, on=[*LEVEL, "family", "n", "name"], validate="1:1"))
        != len(job)
        or len(job) != have.sum()
    ):
        raise ValueError("Reference counts")
    plans = source_plans(d)
    z = load(scope(d) / "matched_cells/lines.csv.gz")
    z = z[z.scope.eq("all") & z.purpose.isin(["near plan", "exact plan"])]
    if not z.empty:
        if (
            z.plates.lt(2).any()
            or z.duplicated(GROUP).any()
            or z.line.eq(CELLS[d]).any()
            or (d == "alz" and z.line.eq("NEU").any())
            or not z.groupby(["key", "line"]).size().eq(2).all()
        ):
            raise ValueError("Invalid plan references")
        p = gf.summarize(
            z.assign(comparison=np.where(z.purpose.eq("exact plan"), PLAN, NEAR))
        )
        if len(p) != 2 * len(plans) or len(
            p.merge(plans[["key", "n"]], on=["key", "n"], validate="m:1")
        ) != len(p):
            raise ValueError("Incomplete plan")
        match = b[gf.IDS].merge(p, on=gf.IDS, how="left", validate="1:1")
        if len(p) != match.n.notna().sum() or (match.n.notna() & have).any():
            raise ValueError("Ambiguous references")
        b.update(match[["n", *gf.REFS]])
    with patch.multiple(gf, OUT=OUT, prompts=prompts):
        states = gf.directions(d, b)
    return b, states


def infer(x, states, query, extra):
    # Only the reference frame contains a training outcome. Check that the
    # original held CellGemma scores are also reproduced by this path.
    dev = x.fold.ge(0).to_numpy()
    train = np.flatnonzero(dev)
    known = np.flatnonzero(~dev)
    if (
        set(x.family.iloc[train]) & set(query.family)
        or not np.array_equal(np.isfinite(x.label.to_numpy()), dev)
        or "label" in query
    ):
        raise ValueError("Leaking development label")
    both = {}
    original = {}
    tests = np.r_[known, np.arange(len(x), len(x) + len(query))]
    for k, m in gf.NETWORK.items():
        v = np.vstack([states[k], extra[k]])
        y = gf.predict(v, train, tests, x.label.to_numpy())
        original[m] = y[: len(known)]
        both[m] = y[len(known) :]
    return x.iloc[known].assign(**original), query.assign(**both)


def save_scores(f, x):
    t = load(f / "transforms.csv").set_index("feature")
    w = load(f / "weights.csv").set_index("model")
    r = load(f / "ridge.csv").set_index("model")
    if (
        t.index.to_list() != gf.COLS
        or w.columns.to_list() != gf.COLS
        or r.columns.to_list() != ["intercept", *gf.COLS]
        or (t.scale <= 0).any()
    ):
        raise ValueError("Wrong feature order")
    raw = x[gf.COLS].to_numpy()
    y = (raw - t["mean"].to_numpy()) / t.scale.to_numpy()
    scores = {m: y @ w.loc[m, gf.COLS].to_numpy() for m in [*SEEDS, *ABLATE, *CONTROLS]}
    for m in BASE[2:]:
        scores[m] = raw @ r.loc[m, gf.COLS].to_numpy() + r.at[m, "intercept"]
    scores[GEM] = x[list(gf.NETWORK.values())].mean(axis=1)
    result = x.assign(**scores)
    missing = x[gf.REFS].isna().all(axis=1)
    if (
        not result[METHODS].isna().any(axis=1).equals(missing)
        or not np.isfinite(result[NO_LINE]).all().all()
        or result.loc[missing, [m for m in METHODS if m not in NO_LINE]]
        .notna()
        .any()
        .any()
    ):
        raise ValueError("Unsupported inference")
    return result


def annotations(d, s):
    root = scope(d)
    w = load(
        root / "individual_wells/levels.csv.gz",
        usecols=["role", *LEVEL, "plates", "first", "first_pg"],
    )
    s = s.merge(
        w[w.role.eq("listed")].drop(columns="role"),
        on=LEVEL,
        how="left",
        validate="m:1",
    )
    s["target_plates"] = s.plates.fillna(0).astype(int)
    if s.target_plates.gt(1).any():
        raise ValueError("Should have been covered")
    cut = load(root / "individual_wells/cutoffs.csv").set_index("view").cutoff
    s["single_direct_above"] = s["first"].gt(cut.direct).where(s.target_plates.eq(1))
    s["single_generated_above"] = s.first_pg.gt(cut.separate).where(
        s.target_plates.eq(1)
    )
    s["disease"] = d
    s["result"] = "Missing repeat"
    s.loc[s.target_plates.eq(0), "result"] = "Unmeasured"
    return s.drop(columns="plates")


def run(d, check):
    f = FROZEN / d
    if hashes(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("Training weights changed")
    x = load(f / "reference.csv")
    states = gf.directions(d, x)
    extra, new = raw_features(d)
    base, result = infer(x, states, extra, new)
    old = load(f / "predictions.csv")
    prev = save_scores(f, base).reset_index(drop=True)
    if not old[gf.IDS].equals(prev[gf.IDS]):
        raise ValueError("Previous input order")
    same(prev[METHODS].values, old[METHODS].values)
    t = save_scores(f, result)
    training = x.loc[x.fold.ge(0), "pert_dose"]
    t["within_training"] = t.pert_dose.between(training.min(), training.max())
    t["exact_training"] = t.pert_dose.isin(training)
    t = annotations(d, t)
    one = t[t.comparison.eq(ONE)]
    plan = t[t.comparison.ne(ONE)]
    if (
        not plan.groupby(["comparison", "key"]).size().eq(2).all()
        or not one.key.is_unique
    ):
        raise ValueError("Count one result per amount")
    if (
        not plan.groupby(["comparison", "key"])
        .n.apply(lambda s: s.isna().all() or s.notna().all())
        .all()
    ):
        raise ValueError("Half pair")
    for key, value in [("extra", one), ("plan", plan)]:
        publish(OUT / d / (key + ".csv"), value, check)
    print(
        d,
        len(one),
        one.target_plates.sum(),
        one.within_training.sum(),
        len(plan),
        plan.exact_training.sum(),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--cache", type=Path)
    a = cli.parse_args()
    if a.cache:
        project_sources(
            a.disease, a.cache, a.check, out=OUT, expected=SHA, paired=False
        )
    run(a.disease, a.check)
