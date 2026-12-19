"""Evaluate fixed rules on identical pairs, accounting for repeated chemical families."""

import argparse

import numpy as np
import pandas as pd

import batch_control as bc
import batch_freeze as bf
import batch_inputs as bi
import batch_learn as bl
import expanded_score as es
import gemma_rank as gr
import head_check as hc
import matching_search as ms
import proposal_freeze as prev
import proposal_model as pm
import proposal_score as ps
from common import PINS, load, publish, same
from head_inputs import PRIMARY

ANY = "all"
SHARED = "matched"
SIMPLE = "simple"
CONTROL = "controls"
METHOD = "fit"
NEURAL = "network"
BATCH = "batch"
EARLY = "earlier"
EXTENDED = "extended"


def methods(forms):
    return [
        *bi.BASE,
        *[bl.name(k, ms.DIRECT) for k in forms],
        *[
            bl.name(k, m, s)
            for k in forms
            for s in pm.SEEDS
            for m in [ms.GAN, ms.BYPASS, *prev.CONTROLS]
        ],
    ]


def columns(view, names):
    return [view + " " + k for k in names]


def credit(raw, predictions, views, forms, target):
    # Use explicit missing values for any absent fit. Never compare a different
    # subset in one of the arms of a paired analysis.
    order = raw[target].to_numpy()
    if not set(order) <= {1, 0, -1}:
        raise ValueError("Unknown order")
    values = {}
    for view, frame in zip(views, predictions, strict=True):
        if not frame.index.equals(raw.index):
            raise ValueError("Different comparison order")
        for k in methods(forms[view]):
            name = view + " " + k
            pred = frame[k].to_numpy() if k in frame else np.full(len(order), np.nan)
            if np.isinf(pred).any():
                raise ValueError("Invalid margin")
            values[name] = 0.5 + 0.5 * order * np.sign(pred)
            values[name][order == 0] = np.nan
    z = pd.DataFrame(values, index=raw.index)
    if (
        not z.columns.is_unique
        or (z.filter(regex=" (Mean|Median)$").isna().any(axis=1) != (order == 0)).any()
    ):
        raise ValueError("Missing baseline or repeated method")
    return z


def bounds(z, base, meta):
    w = np.asarray(base, dtype=float)
    if (
        len(z) != len(w)
        or not np.isfinite(w).all()
        or (w <= 0).any()
        or abs(w.sum() - 1) > 1e-10
    ):
        raise ValueError("Inconsistent weights")
    for method in z:
        valid = z[method].notna()
        floor = w @ z[method].fillna(0).to_numpy()
        lost = w[~valid].sum()
        yield dict(
            **meta,
            method=method,
            available=valid.sum(),
            missing=(~valid).sum(),
            missing_weight=lost,
            lower=floor,
            upper=floor + lost,
        )


def contrast(info, proposals, forms, batch):
    order = list(forms)
    for j, (view, kinds) in enumerate(forms.items()):
        for form in kinds:
            for seed in pm.SEEDS:
                method = view + " " + bl.name(form, ms.GAN, seed)
                tests = [(SIMPLE, view + " " + ref) for ref in gr.BASE] + [
                    (SIMPLE, "chance")
                ]
                tests.extend(
                    (CONTROL, view + " " + bl.name(form, ref, seed))
                    for ref in prev.CONTROLS
                )
                tests.extend(
                    (CONTROL, view + " " + bl.name(k, ms.DIRECT)) for k in kinds
                )
                tests.extend(
                    [
                        (NEURAL, view + " " + bl.name(form, ms.BYPASS, seed)),
                        (NEURAL, view + " " + gr.GEM),
                    ]
                )
                if form == bc.ALIGNED:
                    tests.append(
                        (METHOD, view + " " + bl.name(bc.ORIGINAL, ms.GAN, seed))
                    )
                if j > 0 and form in forms[order[0]]:
                    tests.append(
                        (
                            BATCH if batch else "extra training",
                            order[0] + " " + bl.name(form, ms.GAN, seed),
                        )
                    )
                for question, ref in tests:
                    if (
                        method not in proposals
                        or ref != "chance"
                        and ref not in proposals
                    ):
                        continue
                    baseline = 0.5 if ref == "chance" else proposals[ref]
                    yield dict(
                        **info,
                        view=view,
                        form=form,
                        seed=seed,
                        method=method,
                        question=question,
                        reference=ref,
                        **ps.eligible(
                            proposals[method], baseline, ref in columns(view, gr.BASE)
                        ),
                    )


def conclusions(diffs, forms):
    rows = []
    for labels, x in diffs.groupby(
        ["disease", "panel", "weight", "view", "form"], sort=False
    ):
        d, panel, weight, view, form = labels

        def both(tag, n=1, x=x):
            a = x[x.question.eq(tag)]
            return (
                len(a) == len(pm.SEEDS) * n
                and set(a.seed) == set(pm.SEEDS)
                and a.passes.all()
            )

        simple = both(SIMPLE, len(gr.BASE) + 1)
        controls = both(CONTROL, len(prev.CONTROLS) + len(forms[view]))
        enough = x.families.min() >= 30
        complete = (
            panel == ANY and x.comparisons.min() == x.total.min() and x.complete.all()
        )
        gain = both(METHOD) if form == bc.ALIGNED else None
        rows.append(
            {
                "disease": d,
                "panel": panel,
                "weight": weight,
                "view": view,
                "form": form,
                "comparisons": x.comparisons.min(),
                "families": x.families.min(),
                "complete": complete,
                "enough": enough,
                "simple": simple,
                "controls": controls,
                "construction": gain,
                "prefer": complete and enough and simple,
                "credit": complete and enough and simple and controls,
                "better_fit": bool(complete and enough and gain)
                if form == bc.ALIGNED
                else None,
            }
        )
    return pd.DataFrame(rows)


def compute(d, measured, full, clean):
    design = load(hc.OUT / d / "design.csv")
    keys = list(design)
    for t in [full, clean]:
        ps.clean(measured, t, keys)
    index, draw = hc.sample([*measured.family_a, *measured.family_b])
    valid = measured.minimum_order.ne(0)
    y = measured[valid].reset_index(drop=True)
    forms = {k: bl.labels(bl.controls()) for k in bf.VIEWS}
    pred = credit(measured, [full, clean], bf.VIEWS, forms, "minimum_order")
    for view in bf.VIEWS:
        for k in gr.BASE[:2]:
            same(pred[view + " " + k], measured[k])
    predictions = pred[valid].reset_index(drop=True)
    complete = predictions.notna().all(axis=1)
    counts = {
        "disease": d,
        "questions": len(measured),
        "usable": len(y),
        "complete": int(complete.sum()),
        "drugs": len(set(y.a) | set(y.b)),
        "families": len(set(y.family_a) | set(y.family_b)),
        "any_plate": int(measured.shared.sum()),
        "sole_hits": int(y.sole_hit.sum()),
        "warnings": int(
            (
                y.sole_hit
                & ((y.pass_direct_a & y.warning_a) | (y.pass_direct_b & y.warning_b))
            ).sum()
        ),
        "matches_with_both_clear": int((y.sole_hit & y.both_clear).sum()),
    }
    masks = {ANY: np.ones(len(y), bool)}
    if not complete.all() and complete.any():
        masks[SHARED] = complete.to_numpy()
    rows = []
    missing = []
    differences = []
    for tag, mask in masks.items():
        used = y.loc[mask].reset_index(drop=True)
        z = predictions.loc[mask].reset_index(drop=True)
        known = z.dropna(axis=1, how="any")
        groups = np.sort(used[["family_a", "family_b"]].to_numpy(), axis=1)
        groups = pd.DataFrame(groups, columns=["left", "right"])
        size = groups.groupby(["left", "right"]).left.transform("size").to_numpy()
        for name, w in [("drugs", np.ones(len(size))), ("families", 1.0 / size)]:
            w = w / w.sum()
            n, results = es.evaluate(used, known.to_numpy(), w, index, draw)
            delta = dict(zip(known.columns, results.T, strict=True))
            meta = {
                "disease": d,
                "panel": tag,
                "weight": name,
                "comparisons": len(used),
                "total": len(y),
                "families": len(set(used.family_a) | set(used.family_b)),
                "family_pairs": n,
                "complete": complete.all(),
            }
            if tag == ANY:
                missing.extend(bounds(z, w, meta))
            for method, v in delta.items():
                rows.append(
                    dict(
                        **meta,
                        method=method,
                        accuracy=v[0],
                        **hc.limits(v[1:]),
                        only_hits=int(used.sole_hit.sum()),
                        picked_single=known.loc[used.sole_hit, method].sum(),
                    )
                )
            differences.extend(contrast(meta, delta, forms, True))
    return rows, differences, missing, counts, forms


def run(check=False):
    forecasts = {d: bf.frozen(d) for d in PINS}
    scores, diffs, missing, counts = [], [], [], []
    for d, views in forecasts.items():
        allrows = ps.prior(hc.OUT / d / "pairs.csv")
        primary = allrows[allrows.rule.eq(PRIMARY)].reset_index(drop=True)
        rows, tests, gaps, totals, forms = compute(d, primary, *views)
        scores.extend(rows)
        diffs.extend(tests)
        missing.extend(gaps)
        counts.append(totals)
    changes = pd.DataFrame(diffs)
    decisions = conclusions(changes, forms)
    for k, t in [
        ("results", pd.DataFrame(scores)),
        ("bounds", pd.DataFrame(missing)),
        ("counts", pd.DataFrame(counts)),
        ("decisions", decisions),
        ("contrasts", changes),
    ]:
        publish(bf.OUT / (k + ".csv"), t, check)
    print(pd.DataFrame(counts).to_string(index=False))
    print(decisions[decisions.weight.eq("drugs")].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
