"""Score predictions on additional chemical families after all three locks pass."""

import argparse

import numpy as np
import pandas as pd

import batch_control as bc
import batch_learn as bl
import batch_score as bs
import expanded_freeze as ef
import expanded_score as es
import head_check as hc
import matching_examples as mx
import matching_inputs as mi
import matching_pairs as mp
import matching_search as ms
import outside_freeze as of
import outside_inputs as oi
import proposal_model as pm
import proposal_score as ps
from common import PAIR, PINS, load, publish, same, scope


def flags(d, levels, used):
    # Only pre-specified, genuinely available two-amount questions. Never
    # connect levels that happen to appear in two different questions.
    requested = load(oi.OUT / d / "amounts.csv")
    all_pairs = es.flags_by_drug(levels)
    t = requested.merge(all_pairs, on=PAIR, how="left", validate="1:1")
    if t.isna().any().any() or not requested[PAIR].equals(t[PAIR]):
        raise ValueError("Missing requested amount")
    t["opponent"] = pd.MultiIndex.from_frame(t[PAIR]).isin(
        pd.MultiIndex.from_frame(used[PAIR])
    )
    if t.opponent.sum() != len(used):
        raise ValueError("Unlisted pair")
    sources = load(scope(d) / "extended/enrolled.csv")
    t = t.merge(
        sources[["key", "peak", "listing", "source_1", "id_2"]],
        on="key",
        how="left",
        validate="m:1",
        indicator=True,
    )
    if not t._merge.eq("both").all() or (t.peak.dropna() <= 0).any():
        raise ValueError("Invalid parent or exposure")
    t = t.drop(columns="_merge")
    t["within_estimate"] = t.high.le(t.peak).astype("boolean").mask(t.peak.isna())
    t["clear_and_in_range"] = t.growth.eq("clear") & t.distinct & t.within_estimate
    return t


def contrast(meta, results, forms):
    yield from bs.contrast(meta, results, forms, False)
    if bc.ALIGNED in forms[bs.EXTENDED]:
        for seed in pm.SEEDS:
            method = bs.EXTENDED + " " + bl.name(bc.ALIGNED, ms.GAN, seed)
            target = bs.EARLY + " " + bl.name(bc.ORIGINAL, ms.GAN, seed)
            yield dict(
                **meta,
                view=bs.EXTENDED,
                form=bc.ALIGNED,
                seed=seed,
                method=method,
                question="combined",
                reference=target,
                **ps.eligible(results[method], results[target], False),
            )


def choices(raw, pred):
    if not raw[ef.META].equals(pred[ef.META]):
        raise ValueError("Changed order")
    methods = of.names()
    credit = ps.held_credit(
        raw.rename(columns={"minimum": "minimum_order"}), pred, methods
    )
    if not credit.isna().all(axis=1).equals(raw.minimum.eq(0)):
        raise ValueError("Incorrect tie")
    return credit


def repeat_hits(t, raw, pred):
    rows = []
    for view in mx.VIEWS:
        for rule in ("split", "every"):
            col = rule + "_" + view
            index = t.set_index(PAIR, verify_integrity=True)

            def margin(side, index=index):
                return index.reindex(
                    pd.MultiIndex.from_frame(raw[[side, "low", "high"]])
                )

            a, b = [margin(k) for k in ("a", "b")]
            if a[col].isna().any() or b[col].isna().any():
                raise ValueError("Missing test")
            hit = a[col].astype(int).to_numpy() - b[col].astype(int).to_numpy()
            single = hit != 0
            if col == "split_direct" and not np.array_equal(single, raw.sole_hit):
                raise ValueError("Changed definition of sole hit")
            n = single.sum()
            ids = np.where(hit > 0, raw.a, raw.b)[single]
            warning = np.where(hit > 0, a.growth, b.growth)[single]
            for method in of.names():
                val = hit[single] * pred.loc[single, method].to_numpy()
                rows.append(
                    {
                        "view": view,
                        "rule": rule,
                        "method": method,
                        "sole": int(n),
                        "compounds": len(set(ids)),
                        "warning": int((warning == "warning").sum()),
                        "unknown": int((warning == "unknown").sum()),
                        "picked": int((val == 1).sum()),
                        "tied": int((val == 0).sum()),
                        "points": float((0.5 + 0.5 * val).sum()),
                    }
                )
    return pd.DataFrame(rows)


def score(d, raw, pred, used):
    design = mp.primary(d)
    valid = raw.minimum.ne(0)
    p, represented, covered = mp.weight(raw, design)
    if not p[ef.META].equals(pred.loc[valid, ef.META].reset_index(drop=True)):
        raise ValueError("Changed question order")
    values = choices(raw, pred)[valid].reset_index(drop=True)
    index, draw = es.sample(raw)
    repeated = p.repeatable
    if not repeated.any():
        raise ValueError("No repeat measurements")
    detail = (
        design.rename("requested")
        .to_frame()
        .join(
            p.groupby(mp.DOSES).agg(
                comparisons=("weight", "size"), weight=("weight", "sum")
            )
        )
        .fillna(0)
    )
    family_count = len(set(p.family_a) | set(p.family_b))
    meta = {
        "disease": d,
        "panel": bs.ANY,
        "comparisons": len(p),
        "total": len(p),
        "families": family_count,
        "complete": not values.isna().any().any(),
    }
    info = dict(
        **meta,
        all_comparisons=len(raw),
        ties=int((~valid).sum()),
        drugs=len(set(p.a) | set(p.b)),
        opponents=len(p[["a", "b"]].drop_duplicates()),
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
    rows, contrasts = [], []
    forms = of.panels()
    for tag, w in zip(es.WEIGHTS, [p.weight.to_numpy(), es.by_drug(p)], strict=True):
        n, estimates = es.evaluate(p, values.to_numpy(), w, index, draw)
        details = dict(**meta, weight=tag, family_pairs=n)
        results = dict(zip(values, estimates.T, strict=True))
        info["agreement_" + tag.replace(" ", "_")] = np.average(
            p.stable[repeated], weights=w[repeated]
        )
        for method, v in results.items():
            rows.append(
                dict(
                    **details,
                    method=method,
                    accuracy=v[0],
                    **hc.limits(v[1:]),
                    only_hits=p.sole_hit.sum(),
                    picked_single=values.loc[p.sole_hit, method].sum(),
                )
            )
        contrasts.extend(contrast(details, results, forms))
    return info, detail.reset_index(), rows, contrasts


def decisions(diffs):
    base = bs.conclusions(diffs, of.panels())
    for measure, category in (
        ("more_training", "extra training"),
        ("combined", "combined"),
    ):
        keys = ["disease", "panel", "weight", "view", "form"]
        results = []
        for _, group in diffs[diffs.question.eq(category)].groupby(keys, sort=False):
            if set(group.seed) != set(pm.SEEDS) or len(group) != len(pm.SEEDS):
                raise ValueError("Incomplete comparison")
            results.append(
                {**group.iloc[0][keys].to_dict(), measure: bool(group.passes.all())}
            )
        if results:
            base = base.merge(
                pd.DataFrame(results), on=keys, how="left", validate="1:1"
            )
            base[measure] = (
                base[measure].astype("boolean") & base.complete & base.enough
            )
    return base


def run(check=False):
    locked = {d: of.frozen(d) for d in PINS}
    scores, diffs, signals, counts, tests, choicesets = [], [], [], [], [], []
    for d, pred in locked.items():
        test, lines, _ = of.questions(d)
        levels = mx.measurement(d, test)
        raw, used = es.observed(d, pred, levels, lines)
        info, amounts, rows, contrasts = score(d, raw, pred, used)
        scores.extend(rows)
        diffs.extend(contrasts)
        table = flags(d, levels, used)
        for name, a in [("all", table), ("with opponent", table[table.opponent])]:
            tests.extend(es.counts(d, a, name))
        one = repeat_hits(table, raw, pred)
        primary = one[one.rule.eq("split") & one["view"].eq("direct")].set_index(
            "method"
        )
        same(
            primary.points.reindex(of.names()),
            [x["picked_single"] for x in rows if x["weight"] == es.WEIGHTS[0]],
        )
        choicesets.append(one.assign(disease=d))
        signals.append(
            table[table.filter(regex="^(split|every)_").any(axis=1)].assign(disease=d)
        )
        counts.append(
            dict(
                **info,
                eligible_amounts=len(test),
                eligible_drugs=test.key.nunique(),
                eligible_families=test.family.nunique(),
                known_peaks=table[table.peak.notna()].key.nunique(),
                in_range=table[table.within_estimate].key.nunique(),
            )
        )
        folder = oi.OUT / d
        mi.compressed(folder / "outcomes.csv.gz", raw, check)
        publish(folder / "coverage.csv", amounts, check)
        publish(folder / "observed.csv", levels, check)
        publish(folder / "checks.csv", table, check)
        print(
            d,
            info["comparisons"],
            "comparisons",
            info["families"],
            "families",
            info["unique_hits"],
            "repeat signals",
        )
    contrasts = pd.DataFrame(diffs)
    for tag, data in (
        ("results", pd.DataFrame(scores)),
        ("contrasts", contrasts),
        ("decisions", decisions(contrasts)),
        ("counts", pd.DataFrame(counts)),
        ("tests", pd.DataFrame(tests)),
        ("signals", pd.concat(signals, ignore_index=True)),
        ("choices", pd.concat(choicesets, ignore_index=True)),
    ):
        publish(oi.OUT / (tag + ".csv"), data, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
