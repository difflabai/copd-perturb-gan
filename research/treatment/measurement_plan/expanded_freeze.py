"""Transfer the earlier locked predictors to families outside every training roster."""

import argparse
import json
from itertools import combinations
from unittest.mock import patch

import numpy as np
import pandas as pd

import expanded_inputs as ei
import family_fit as prior
import family_panels as fp
import gemma_features as gf
import gemma_rank as gr
import head_rank as hr
import matching_freeze as mf
import matching_inputs as mi
import matching_pairs as mp
import proposal_fit as pf
from common import HERE, PINS, fingerprint, load, publish, same, scope
from gemma_inputs import LEVEL

TEST = "transfer"
TOTALS = {"copd": (34401, 110, 253), "osteo": (17484, 88, 79), "alz": (42, 7, 71)}
META = [*mp.EDGES, *mp.FAMILIES]


def shared_prompt_check(d):
    f = ei.OUT / d
    panel = ei.prompts(d)
    publish(f / "prompts.csv", panel, True)
    legacy = scope(d) / "mechanisms"
    inputs = load(f / "inputs.csv")
    report = json.loads((f / "inference.json").read_text())
    old = load(legacy / "prompts.csv")
    overlap = inputs.loc[inputs.key.str.endswith("@10") | inputs.key.eq("blank")].copy()
    overlap["key"] = overlap.key.str.removesuffix("@10")
    both = overlap.merge(
        old, on=["state", "key"], validate="1:1", suffixes=["", "_old"]
    )
    if (
        len(inputs) != 2 * (len(panel) + 1)
        or not inputs.token_sha.is_unique
        or not inputs["hash"].is_unique
        or not inputs.groupby("key").size().eq(2).all()
        or set(inputs.key) != {"blank", *panel.id}
        or report["model"]
        != json.loads((legacy / "inference.json").read_text())["model"]
        or report["matched_legacy_including_blanks"] != len(both)
        or len(both) != 2 * (TOTALS[d][2] + 1)
        or not both.token_sha.equals(both.token_sha_old)
        or not both["hash"].equals(both.hash_old)
    ):
        raise ValueError("Prompt drift")
    with (
        np.load(f / "states.npz", allow_pickle=False) as new,
        np.load(legacy / "states.npz", allow_pickle=False) as previous,
    ):
        ids = pd.Index(previous["keys"]).get_indexer(panel.key)
        changed = pd.Index(new["id"]).get_indexer(panel.id)
        common = (ids >= 0) & panel.pert_dose.eq(10).to_numpy()
        if changed.min() < 0 or int(common.sum()) != TOTALS[d][2]:
            raise ValueError("Lost common prompts")
        for k in gf.NETWORK:
            np.testing.assert_array_equal(
                new[k][changed[common]], previous[k][ids[common]]
            )
    return int(common.sum())


def inputs(d):
    # Check the previous fits and the complete chain of earlier input locks.
    mf.frozen(d)
    dev, _ = mi.inputs(d)
    design = dev[LEVEL].merge(prior.full(d), on=LEVEL, how="left", validate="1:1")
    if not design[mi.FIELDS].equals(dev[mi.FIELDS]):
        raise ValueError("Training order or family changed")
    add = ei.data(d)
    roster = ei.families()
    if (
        not add[[*ei.FIELDS, "fresh"]]
        .drop_duplicates()
        .sort_values("key", ignore_index=True)
        .equals(
            roster[roster.key.isin(add.key)][[*ei.FIELDS, "fresh"]].sort_values(
                "key", ignore_index=True
            )
        )
    ):
        raise ValueError("Incorrect family or split")
    combined = pd.concat([dev, add], ignore_index=True)
    if (
        combined.duplicated(LEVEL).any()
        or combined.groupby("family").fold.nunique().max() != 1
    ):
        raise ValueError("Family split across training folds")
    lines = ei.verify_lines(d, add)
    shared_prompt_check(d)
    return dev, add, lines, prior.embeddings(d, design), ei.states(d, add)


def representations(dev, test, old, new):
    # Only the old panel has labels. Recover the earlier readouts from their states.
    mi.disjoint(dev, test)
    fields = [*mi.FIELDS, "label"]
    joined = pd.concat([dev[fields], test[fields]], ignore_index=True)
    x = gf.stack(joined, {k: np.vstack([old[k], new[k]]) for k in gf.NETWORK})
    same(x.iloc[: len(dev)][mi.REP], dev[mi.REP])
    return x.iloc[len(dev) :].reset_index(drop=True)


def comparisons(test, lines, design):
    if test.duplicated(LEVEL).any() or test.groupby("key").family.nunique().max() != 1:
        raise ValueError("Ambiguous drug identity")
    groups = fp.grids(lines[lines.key.isin(test.key)])
    family = dict(zip(test.key, test.family, strict=True))
    if set(groups) != set(family) or sum(map(len, groups.values())) != len(test):
        raise ValueError("Missing test amounts")
    edges = []
    for low, high in design.index:
        panels = fp.matched(groups, low, high, 1).get((low, high), {})
        for a, b in combinations(sorted(panels), 2):
            common = panels[a] & panels[b]
            if family[a] != family[b] and len(common) >= 3:
                edges.append(
                    (a, b, low, high, "|".join(sorted(common)), family[a], family[b])
                )
    return pd.DataFrame(edges, columns=META)


def predict(d, dev, levels):
    if not np.isfinite(levels[gf.COLS]).all().all():
        raise ValueError("Incomplete inputs")
    raw = levels[gf.COLS].to_numpy()
    _, mu, sd = pf.scaled(dev[gf.COLS].to_numpy(), np.ones(len(dev), bool))
    z = (raw - mu) / sd
    base = load(mi.OUT / d / "ridge.csv")
    fit = base[base.percent.eq(100)].set_index("model", verify_integrity=True)
    models = load(mi.OUT / d / "selected.csv").set_index(
        "method", verify_integrity=True
    )
    models = models[~models.index.str.startswith("lines ")]
    if set(fit.index) != set(gr.BASE[2:]) or len(models) != 43:
        raise ValueError("Missing archived fit")
    scores = {k: raw @ v[gf.COLS].to_numpy() + v.intercept for k, v in fit.iterrows()}
    scores[gr.GEM] = levels[mi.REP].mean(axis=1)
    scores.update({k: z @ v[gf.COLS].to_numpy() for k, v in models.iterrows()})
    return levels.assign(**scores), [*gr.BASE[:2], *scores]


def replay(d, dev, methods):
    # Compare all transferred coefficients with the archived predictions on the original test.
    old = load(mi.OUT / d / "levels.csv.gz")
    base = load(hr.OUT / d / "design.csv")
    scores, names = predict(d, dev, old)
    forecast = mi.predict_pairs(base, scores, names)
    archived = load(mi.OUT / d / mf.OUTPUT)
    if names != methods or not archived[base.columns].equals(forecast[base.columns]):
        raise ValueError("Method or held pair drift")
    same(archived[methods], forecast[methods])


def lock(d):
    f = ei.OUT / d
    files = [
        HERE / "EXPANDED_PLAN.md",
        HERE / "expanded_freeze.py",
        HERE / "expanded_inputs.py",
        HERE / "family_panels.py",
        HERE / "gemma_inputs.py",
        HERE / "gemma_forward.py",
        mi.OUT / d / "lock.json",
        *[ei.OUT / p for p in ("parents.csv", "design.csv", "reference_samples.csv")],
        *[
            f / p
            for p in (
                "lines.csv",
                "plates.csv",
                "inputs.csv",
                "inference.json",
                "prompts.csv",
                "states.npz",
            )
        ],
        f / TEST / mf.OUTPUT,
    ]
    return {
        "plan": ei.PLAN,
        "release": mf.pm.RELEASE,
        "wheel": mf.pm.WHEEL,
        "hashes": {str(p.relative_to(HERE)): fingerprint(p) for p in files},
    }


def frozen(d):
    f = ei.OUT / d / TEST
    mf.frozen(d)
    if lock(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("New prediction or inputs changed")
    pred = load(f / mf.OUTPUT)
    if (
        len(pred) != TOTALS[d][0]
        or pred.isna().any().any()
        or pred.duplicated(mp.EDGES).any()
        or pred.family_a.eq(pred.family_b).any()
    ):
        raise ValueError("Invalid comparison")
    return pred


def run(d, check=False):
    dev, add, lines, old, new = inputs(d)
    use = add.fresh.to_numpy()
    test = add.loc[use, mi.FIELDS].assign(fold=-1, label=np.nan).reset_index(drop=True)
    q = representations(dev, test, old, {k: v[use] for k, v in new.items()})
    pairs = comparisons(q, lines, mp.primary(d))
    families = set(pairs.family_a) | set(pairs.family_b)
    if (len(pairs), len(families)) != TOTALS[d][:2]:
        raise ValueError("Comparison design has changed")
    with patch.object(hr, "OUT", ei.OUT):
        levels = hr.summarize(d, hr.inputs(pairs), q)
    scores, methods = predict(d, dev, levels)
    replay(d, dev, methods)
    prediction = mi.predict_pairs(pairs, scores, methods)
    f = ei.OUT / d / TEST
    mi.compressed(f / mf.OUTPUT, prediction, check)
    publish(f / "lock.json", lock(d), check)
    print(
        d,
        len(test),
        "eligible rows",
        len(frozen(d)),
        "comparisons",
        len(families),
        "families",
        len(methods),
        "methods",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    run(args.disease, args.check)
