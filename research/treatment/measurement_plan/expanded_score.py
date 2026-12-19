"""Score transferred predictions without reusing the same family as an independent vote."""

import argparse

import numpy as np
import pandas as pd

import expanded_freeze as ef
import expanded_inputs as ei
import gemma_rank as gr
import head_check as hc
import matching_examples as mx
import matching_freeze as mf
import matching_inputs as mi
import matching_pairs as mp
import matching_score as sc
import matching_search as ms
from common import PAIR, PINS, publish
from proposal_score import held_credit

DRAWS = 2000
SEED = 20261219
STAGES = ms.SEARCHES[1:]
WEIGHTS = ("design", "drug pairs")


def observed(d, forecast, levels, lines):
    # Enumerate independently from the actual measurements, using the earlier training routine.
    design = mp.primary(d)
    test = levels.assign(fold=0, first=levels.first_direct)
    raw = mp.metadata(test, lines, design, (0,))
    if not raw[ef.META].equals(forecast[ef.META]):
        raise ValueError("Predicted and measured pairs differ")
    keys = pd.concat(
        [raw[[s, "low", "high"]].rename(columns={s: "key"}) for s in ("a", "b")],
        ignore_index=True,
    ).drop_duplicates()
    flags = flags_by_drug(levels)
    used = keys.merge(flags, on=PAIR, how="left", validate="1:1")
    if len(used) != len(keys) or used.isna().any().any():
        raise ValueError("Missing drug or amount")
    for s in ("a", "b"):
        link = (
            raw[[s, "low", "high"]]
            .rename(columns={s: "key"})
            .merge(used, on=PAIR, how="left", validate="m:1")
        )
        if not link.family.equals(raw["family_" + s]) or not link.split_direct.equals(
            raw["minimum_" + s].gt(levels.cut_direct.unique().item())
        ):
            raise ValueError("Changed cutoff or family")
        raw["split_" + s] = link.split_direct
    raw["sole_hit"] = raw.split_a.ne(raw.split_b)
    raw["repeatable"] = raw.initial.ne(0) & raw.later.ne(0)
    raw["stable"] = raw.repeatable & raw.initial.eq(raw.later)
    one = raw[raw.sole_hit]
    if not one.minimum.gt(0).equals(one.split_a) or one.minimum.eq(0).any():
        raise ValueError("Wrong side identified as the only hit")
    return raw, used


def flags_by_drug(levels):
    if levels[levels.growth.eq("clear")].anchor.isna().any():
        raise ValueError("Missing growth measurement")
    a, b = [
        mx.amounts(levels, k)
        .drop(columns="view")
        .rename(columns={"split": "split_" + k, "every": "every_" + k})
        for k in mx.VIEWS
    ]
    flags = a.merge(
        b, on=[*PAIR, "family", "name", "growth", "distinct"], validate="1:1"
    )
    if len(flags) != len(a) or len(flags) != len(b):
        raise ValueError("Disagreeing growth results")
    return flags


def counts(d, t, name):
    rows = []
    for view in mx.VIEWS:
        for k in ("split", "every"):
            used = t[t[k + "_" + view]]
            clear = used[used.growth.eq("clear")]
            rows.append(
                {
                    "disease": d,
                    "view": view,
                    "test": k,
                    "panel": name,
                    "drugs": t.key.nunique(),
                    "families": t.family.nunique(),
                    "amount_pairs": len(t),
                    "positive_pairs": len(used),
                    "positive_drugs": used.key.nunique(),
                    "positive_families": used.family.nunique(),
                    "clear": clear.key.nunique(),
                    "distinct_growth": clear[clear.distinct].key.nunique(),
                    "all_warnings": sum(
                        g.growth.eq("warning").all() for _, g in used.groupby("key")
                    ),
                    "unknown": used[used.growth.eq("unknown")].key.nunique(),
                }
            )
    return rows


def sample(p, n=DRAWS):
    ids = pd.Index(sorted(set(p.family_a) | set(p.family_b)))
    if len(ids) < 2:
        raise ValueError("No comparison")
    return ids, np.random.default_rng(SEED).multinomial(
        len(ids), np.full(len(ids), 1 / len(ids)), size=n
    )


def evaluate(p, credit, weights, index, draw):
    labels = np.stack([index.get_indexer(p[k]) for k in mp.FAMILIES], axis=1)
    if (
        (labels < 0).any()
        or (labels[:, 0] == labels[:, 1]).any()
        or len(p) != len(credit)
        or not np.isfinite(credit).all()
    ):
        raise ValueError("Unknown, overlapping or unscored families")
    if len(weights) != len(p) or not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError("Invalid weights")
    pairs, ix = np.unique(np.sort(labels, axis=1), axis=0, return_inverse=True)
    sums = np.zeros((len(pairs), credit.shape[1] + 1))
    np.add.at(sums, ix.ravel(), np.column_stack([weights, weights[:, None] * credit]))
    # One draw per family. The counts apply to every occurrence of either family,
    # including comparisons of another compound or amount.
    out = np.full((len(draw) + 1, credit.shape[1]), np.nan)
    out[0] = np.average(credit, weights=weights, axis=0)
    for start in range(0, len(draw), 128):
        block = draw[start : start + 128]
        totals = (block[:, pairs[:, 0]] * block[:, pairs[:, 1]]) @ sums
        good = totals[:, 0] > 0
        result = out[start + 1 : start + len(block) + 1]
        result[good] = totals[good, 1:] / totals[good, :1]
    return len(pairs), out


def by_drug(p):
    weights = 1.0 / p.groupby(["a", "b"]).a.transform("size").to_numpy()
    return weights / weights.sum()


def changes(info, change):
    for stage in STAGES:
        for seed in mf.pm.SEEDS:
            model = mf.name(stage, ms.GAN, seed)
            for question, ref in sc.tests(stage, seed):
                if question == sc.COMBINED or (question == sc.GAIN and stage == "rows"):
                    continue
                yield dict(
                    **info,
                    search=stage,
                    seed=seed,
                    method=model,
                    question=question,
                    reference=ref,
                    **sc.comparison(change, model, ref),
                )
            yield dict(
                **info,
                search=stage,
                seed=seed,
                method=model,
                question="against CellGemma",
                reference=gr.GEM,
                **sc.comparison(change, model, gr.GEM),
            )


def score(d, raw, forecast, used):
    design = mp.primary(d)
    valid = raw.minimum.ne(0)
    p, represented, covered = mp.weight(raw, design)
    if not p[ef.META].equals(forecast.loc[valid, ef.META].reset_index(drop=True)):
        raise ValueError("Scores no longer match observed order")
    methods = [k for k in forecast if k not in ef.META]
    x = forecast.loc[valid, methods].reset_index(drop=True)
    credit = held_credit(p.rename(columns={"minimum": "minimum_order"}), x, methods)
    index, draw = sample(raw)
    repeated = p.repeatable
    families = len(set(p.family_a) | set(p.family_b))
    if not repeated.any():
        raise ValueError("No repeat measurement")
    detail = design.rename("requested").to_frame()
    detail = detail.join(
        p.groupby(mp.DOSES).agg(
            comparisons=("weight", "size"), weight=("weight", "sum")
        )
    ).fillna(0)
    meta = {
        "disease": d,
        "rule": "transfer",
        "group": "all",
        "comparisons": len(p),
        "families": families,
        "drugs": used.key.nunique(),
        "opponents": len(p[["a", "b"]].drop_duplicates()),
    }
    info = dict(
        **meta,
        all_pairs=len(raw),
        ties=int((~valid).sum()),
        dose_pairs=covered,
        total_dose_pairs=len(design),
        represented=represented,
        requested=int(design.sum()),
        missing_weight=1 - represented / design.sum(),
        repeatable=repeated.sum(),
        agreements=p.stable.sum(),
        only_hits=p.sole_hit.sum(),
        unique_hits=used[used.split_direct].key.nunique(),
    )
    rows = []
    contrasts = []
    for tag, w in zip(WEIGHTS, [p.weight.to_numpy(), by_drug(p)], strict=True):
        count, results = evaluate(p, credit.to_numpy(), w, index, draw)
        details = dict(**meta, weight=tag, family_pairs=count)
        change = dict(zip(methods, results.T, strict=True))
        info["agreement_" + tag.replace(" ", "_")] = np.average(
            p.stable[repeated], weights=w[repeated]
        )
        for method, v in change.items():
            rows.append(
                dict(
                    **details,
                    method=method,
                    accuracy=v[0],
                    **hc.limits(v[1:]),
                    only_hits=p.sole_hit.sum(),
                    picked_single=credit.loc[p.sole_hit, method].sum(),
                )
            )
        contrasts.extend(changes(details, change))
    return info, detail.reset_index(), rows, contrasts


def run(check=False):
    # Refuse to read an outcome until every transfer forecast is locked.
    predictions = {d: ef.frozen(d) for d in PINS}
    scores, contrasts, signals, tests, summary = [], [], [], [], []
    for d, forecast in predictions.items():
        all_rows = ei.data(d)
        test = all_rows[all_rows.fresh]
        lines = ei.verify_lines(d, all_rows)
        levels = mx.measurement(d, test)
        raw, used = observed(d, forecast, levels, lines)
        info, detail, rows, changeset = score(d, raw, forecast, used)
        scores.extend(rows)
        contrasts.extend(changeset)
        scope = ei.OUT / d / ef.TEST
        mi.compressed(scope / "outcomes.csv.gz", raw, check)
        publish(scope / "amounts.csv", detail, check)
        publish(scope / "observed.csv", levels, check)
        all_tests = flags_by_drug(levels)
        all_tests["eligible"] = pd.MultiIndex.from_frame(all_tests[PAIR]).isin(
            pd.MultiIndex.from_frame(used[PAIR])
        )
        for name, a in [("all", all_tests), ("with opponent", used)]:
            tests.extend(counts(d, a, name))
        signals.append(
            all_tests[all_tests.filter(regex="^(split|every)_").any(axis=1)].assign(
                disease=d
            )
        )
        summary.append(
            dict(
                **info,
                eligible_rows=len(test),
                eligible_drugs=test.key.nunique(),
                eligible_families=test.family.nunique(),
            )
        )
        print(
            d,
            len(raw),
            "pairs",
            info["families"],
            "usable families",
            info["unique_hits"],
            "hits",
        )
    root = ei.OUT / ef.TEST
    table = pd.DataFrame(contrasts)
    # Stage gain for 'rows' is undefined here. There is no lines baseline on the transfer set.
    decisions = sc.decisions(table).drop(columns="combined_gain")
    decisions["stage_gain"] = decisions.stage_gain.astype("boolean").mask(
        decisions.search.eq("rows")
    )
    for name, data in (
        ("results", pd.DataFrame(scores)),
        ("contrasts", table),
        ("decisions", decisions),
        ("counts", pd.DataFrame(summary)),
        ("tests", pd.DataFrame(tests)),
        ("signals", pd.concat(signals, ignore_index=True)),
    ):
        publish(root / (name + ".csv"), data, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
