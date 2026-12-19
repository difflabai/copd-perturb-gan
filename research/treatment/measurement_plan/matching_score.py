"""Evaluate fixed predictions with the original correlated family draws."""

import argparse
from unittest.mock import patch

import numpy as np
import pandas as pd

import gemma_rank as gr
import head_check as hc
import matching_freeze as mf
import matching_inputs as mi
import matching_search as ms
import proposal_freeze as prev
import proposal_model as pm
import proposal_score as ps
from common import PINS, load, publish, same
from head_inputs import PRIMARY
from matching_freeze import name
from matching_inputs import OUT, compressed

SNAPSHOT = "368484da424649b2e2fa01cbc9eecaffc6dd257d"
SUPPORTED = "at least 30 matching training families"
REFS = [*gr.BASE, gr.GEM]
EARLIER = "prior"
PREVIOUS = {"lines": "prior", "rows": "lines", "pairs": "rows", "fitted": "pairs"}
GAIN = "gain over prior stage"
COMBINED = "all additional data"
SELECTION = "over baselines"
CREDIT = "over controls"
MASK = "with CellGemma"
METHODS = ["method", "accuracy", "lo", "hi", "draws"]
CONTEXT = ["disease", "rule", "group", "weight"]


def merged(d):
    forecasts = mf.frozen(d)
    ps.locked()
    design = load(hc.OUT / d / "design.csv")
    old = load(pm.ROOT / d / "pairs.csv")
    earlier = hc.frozen(d)
    support = load(OUT / d / "coverage.csv.gz")
    measured = ps.prior(hc.OUT / d / "pairs.csv")
    for other in (support, earlier, forecasts, old):
        ps.clean(measured, other, list(design))
    # All scores on this round are margins until this join.
    historical = {name(EARLIER, ms.GAN, s): old[f"{prev.LINEAR} {s}"] for s in pm.SEEDS}
    historical.update({"Earlier " + k: earlier[k] for k in REFS[2:]})
    margins = forecasts.drop(columns=list(design)).assign(**historical)
    labels = list(margins)
    score = ps.held_credit(measured, margins, labels)
    for k in REFS[:2]:
        same(measured[k], score[k])
    for k in REFS[2:]:
        same(measured[k], score["Earlier " + k])
    t = measured.drop(columns=hc.METHODS).join(score)
    t["matched_families"] = support.full_three
    return t, labels


def tests(stage, seed):
    other = name(PREVIOUS[stage], ms.GAN, seed)
    yield GAIN, other
    if stage == "rows":
        yield COMBINED, name("prior", ms.GAN, seed)
    for k in [*gr.BASE, "chance"]:
        yield SELECTION, k
    for k in prev.CONTROLS:
        yield CREDIT, name(stage, k, seed)
    yield CREDIT, ms.DIRECT
    yield MASK, name(stage, ms.BYPASS, seed)


def comparison(change, method, ref):
    if method not in change or ref != "chance" and ref not in change:
        return {"gain": np.nan, "draws": 0, "lo": np.nan, "hi": np.nan, "passes": False}
    b = 0.5 if ref == "chance" else change[ref]
    return ps.eligible(change[method], b, ref in gr.BASE)


def examine(info, change):
    for stage in ms.SEARCHES:
        for seed in pm.SEEDS:
            model = name(stage, ms.GAN, seed)
            for question, ref in tests(stage, seed):
                yield dict(
                    **info,
                    search=stage,
                    seed=seed,
                    method=model,
                    question=question,
                    reference=ref,
                    **comparison(change, model, ref),
                )
    for model in gr.BASE[2:]:
        for ref in [
            "Earlier " + model,
            model + " restored",
            *[f"{model} {p}" for p in mi.PCTS[:-1]],
        ]:
            yield dict(
                **info,
                search="regression",
                seed=0,
                method=model,
                question="training size",
                reference=ref,
                **comparison(change, model, ref),
            )
    for method, ref in [
        (gr.BASE[3], gr.BASE[2]),
        (gr.BASE[4], gr.BASE[3]),
        (gr.GEM, "chance"),
        (ms.DIRECT, gr.BASE[4]),
    ]:
        yield dict(
            **info,
            search="regression",
            seed=0,
            method=method,
            question="representation",
            reference=ref,
            **comparison(change, method, ref),
        )


def score(d):
    t, methods = merged(d)
    index, draw = hc.sample([*t.family_a, *t.family_b])
    rows = []
    contrasts = []
    counts = []
    with patch.object(hc, "METHODS", methods):
        for rule, a in t.groupby("rule"):
            groups = hc.subsets(a)
            groups[SUPPORTED] = a[a.matched_families.ge(30)]
            for group, q in groups.items():
                base = {"disease": d, "rule": rule, "group": group}
                valid = q[q.minimum_order.ne(0)]
                usable = hc.counts(valid)
                single = valid.loc[valid.sole_hit]
                counts.append(
                    dict(
                        **base,
                        **hc.counts(q),
                        usable_families=usable["families"],
                        unique_hits=len(
                            set(single.a[single.pass_direct_a])
                            | set(single.b[single.pass_direct_b])
                        ),
                    )
                )
                for weight, opponents, results in hc.evaluate(valid, index, draw):
                    info = dict(
                        **base,
                        weight=weight,
                        comparisons=len(valid),
                        families=usable["families"],
                        family_pairs=opponents,
                    )
                    change = dict(zip(methods, results.T, strict=True))
                    for method, v in change.items():
                        rows.append(
                            dict(
                                **info,
                                method=method,
                                accuracy=v[0],
                                **hc.limits(v[1:]),
                                correct_drug_pairs=valid[method].sum(),
                                only_hits=len(single),
                                picked_single=single[method].sum(),
                            )
                        )
                    contrasts.extend(examine(info, change))
    return pd.DataFrame(rows), pd.DataFrame(contrasts), pd.DataFrame(counts)


def decisions(contrasts):
    groups = []
    # Keep secondary choices descriptive. No change to the primary rule, seed or weight.
    for key, p in contrasts[contrasts.search.isin(ms.SEARCHES)].groupby(
        [*CONTEXT, "search"], sort=False
    ):
        meta = dict(zip([*CONTEXT, "search"], key, strict=True))

        def win(question, needed, p=p):
            part = p[p.question.eq(question)]
            return bool(
                set(part.seed) == set(pm.SEEDS)
                and len(part) == len(pm.SEEDS) * needed
                and part.passes.all()
            )

        large = bool(p.families.min() >= 30)
        gain = win(GAIN, 1)
        baseline = win(SELECTION, len(gr.BASE) + 1)
        controls = win(CREDIT, len(prev.CONTROLS) + 1)
        groups.append(
            dict(
                **meta,
                comparisons=p.comparisons.min(),
                families=p.families.min(),
                enough_held=large,
                stage_gain=gain,
                combined_gain=win(COMBINED, 1) if meta["search"] == "rows" else None,
                leads_simple=baseline,
                beats_controls=controls,
                prefer=large and baseline,
                credit=large and baseline and controls,
            )
        )
    return pd.DataFrame(groups)


def headline(q):
    return q[q.rule.eq(PRIMARY) & q.group.eq("all") & q.weight.eq("drugs")]


def run(check):
    all_scores = []
    changes = []
    counts = []
    for d in PINS:
        scored, comparisons, n = score(d)
        all_scores.append(scored)
        changes.append(comparisons)
        counts.append(n)
        table = headline(scored).set_index("method")
        print(d, "all pairs")
        for prefix in (EARLIER, *ms.SEARCHES):
            print(
                prefix,
                *(
                    round(100 * table.accuracy.get(name(prefix, ms.GAN, s), np.nan), 2)
                    for s in pm.SEEDS
                ),
            )
        print((100 * table.loc[[*REFS, ms.DIRECT], "accuracy"]).round(2).to_dict())
    results = pd.concat(all_scores, ignore_index=True)
    contrasts = pd.concat(changes, ignore_index=True)
    verdict = decisions(contrasts)
    compressed(OUT / "scores.csv.gz", results, check)
    compressed(OUT / "contrasts.csv.gz", contrasts, check)
    publish(OUT / "counts.csv", pd.concat(counts, ignore_index=True), check)
    publish(OUT / "decisions.csv", verdict, check)
    publish(OUT / "primary.csv", headline(results), check)
    publish(OUT / "changes.csv", headline(contrasts), check)
    print(
        headline(verdict)[
            [
                "disease",
                "search",
                "stage_gain",
                "leads_simple",
                "beats_controls",
                "credit",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
