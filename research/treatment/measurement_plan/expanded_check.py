"""Check gains from additional development families on the unchanged medicine pairs."""

import argparse
from unittest.mock import patch

import pandas as pd

import expanded_inputs as ei
import expanded_training as et
import family_fit as ff
import gemma_rank as gr
import head_check as hc
import matching_examples as mx
import matching_freeze as mf
import matching_inputs as mi
import matching_score as sc
import matching_search as ms
from common import PINS, load, same
from proposal_score import clean, held_credit, prior

EARLIER = "original "
SIZE = "additional families"
REFS = [*sc.REFS, ms.DIRECT]
COMPARATORS = [
    *REFS,
    *[mf.name(stage, ms.GAN, seed) for stage in et.SEARCHES for seed in mf.pm.SEEDS],
]


def merged(d):
    frozen = et.frozen(d)
    original = mf.frozen(d)
    design = load(hc.OUT / d / "design.csv")
    support = load(et.OUT / d / "coverage.csv.gz")
    measured = prior(hc.OUT / d / "pairs.csv")
    for other in [original, support, frozen]:
        clean(measured, other, list(design))
    earlier = original[COMPARATORS].add_prefix(EARLIER)
    scores = pd.concat([frozen.drop(columns=list(design)), earlier], axis=1)
    names = list(scores)
    if not scores.columns.is_unique:
        raise ValueError("Ambiguous methods")
    value = held_credit(measured, scores, names)
    for k in gr.BASE[:2]:
        same(measured[k], value[k])
        same(measured[k], value[EARLIER + k])
    t = measured.drop(columns=hc.METHODS).join(value)
    t["matched_families"] = support.full_three
    return t, names


def examine(info, change):
    for stage in et.SEARCHES:
        for seed in mf.pm.SEEDS:
            model = mf.name(stage, ms.GAN, seed)
            comparisons = [(sc.GAIN, EARLIER + model), ("against CellGemma", gr.GEM)]
            comparisons.extend(
                (q, k)
                for q, k in sc.tests(stage, seed)
                if q not in {sc.GAIN, sc.COMBINED}
            )
            for question, ref in comparisons:
                yield dict(
                    **info,
                    search=stage,
                    seed=seed,
                    method=model,
                    question=question,
                    reference=ref,
                    **sc.comparison(change, model, ref),
                )
    for model in REFS[2:]:
        refs = [(SIZE, EARLIER + model)]
        if model in gr.BASE[2:]:
            refs.extend(("learning", model + f" {pct}") for pct in mi.PCTS[:-1])
        for question, ref in refs:
            yield dict(
                **info,
                search="comparison",
                seed=0,
                method=model,
                question=question,
                reference=ref,
                **sc.comparison(change, model, ref),
            )


def both(d):
    return pd.concat([ff.full(d), ei.data(d)], ignore_index=True)


def run(check=False):
    # Keep the previous medicines, all family draws, subsets and decision checks.
    for d in PINS:
        et.frozen(d)
    with (
        patch.multiple(
            sc, OUT=et.OUT, merged=merged, examine=examine, EARLIER=EARLIER + "fitted"
        ),
        patch.object(ms, "SEARCHES", et.SEARCHES),
    ):
        sc.run(check)
    with patch.multiple(mx, OUT=et.OUT, full=both):
        mx.run(check)
    old = load(mi.OUT / "primary.csv")
    new = load(et.OUT / "primary.csv")
    for d in PINS:
        before = old[old.disease.eq(d)].set_index("method", verify_integrity=True)
        after = new[new.disease.eq(d)].set_index("method", verify_integrity=True)
        for col in [
            "comparisons",
            "families",
            "accuracy",
            "draws",
            "lo",
            "hi",
            "only_hits",
            "picked_single",
        ]:
            same(
                before.loc[COMPARATORS, col],
                after.loc[[EARLIER + k for k in COMPARATORS], col],
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
