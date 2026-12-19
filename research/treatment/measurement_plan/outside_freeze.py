"""Freeze every comparison on the new families with both panels before scoring."""

import argparse
import json
from unittest.mock import patch

import numpy as np
import pandas as pd

import batch_control as bc
import batch_freeze as bf
import batch_inputs as bi
import batch_learn as bl
import batch_score as bs
import expanded_freeze as ef
import expanded_inputs as ei
import expanded_training as et
import gemma_features as gf
import head_rank as hr
import matching_inputs as mi
import matching_pairs as mp
import matching_search as ms
import outside_forward as of
import outside_inputs as oi
import proposal_fit as pf
import proposal_model as pm
from common import HERE, PINS, fingerprint, load, publish, same

CHOICES = "choices.csv.gz"
TOTALS = {
    "copd": (81066, 11693, 250, 231),
    "osteo": (49957, 6188, 183, 181),
    "alz": (2068, 1034, 46, 45),
}


def panels():
    return {bs.EARLY: [bc.ORIGINAL], bs.EXTENDED: bl.labels(bl.controls())}


def names():
    return [
        k
        for view, forms in panels().items()
        for k in bs.columns(view, bs.methods(forms))
    ]


def questions(d):
    t = oi.panel(d)
    with patch.object(ei, "OUT", oi.OUT):
        lines = ei.verify_lines(d, t)
    questions = ef.comparisons(t, lines, mp.primary(d))
    verify(d, questions)
    return t, lines, questions


def verify(d, questions):
    sizes = (
        len(questions),
        len(questions[["a", "b"]].drop_duplicates()),
        len(set(questions.a) | set(questions.b)),
        len(set(questions.family_a) | set(questions.family_b)),
    )
    if (
        sizes != TOTALS[d]
        or questions[ef.META].isna().any().any()
        or questions.duplicated(["a", "b", *mp.DOSES]).any()
        or (questions.a >= questions.b).any()
        or questions.family_a.eq(questions.family_b).any()
        or questions.lines.str.count(r"\|").lt(2).any()
    ):
        raise ValueError(f"Unexpected design {sizes}")


def levels(d, training, test, states, fresh, question):
    unknown = test[mi.FIELDS].assign(label=np.nan)
    stack = ef.representations(training, unknown, states, fresh)
    with patch.object(hr, "OUT", oi.OUT):
        return hr.summarize(d, hr.inputs(question), stack)


def original(d, training, x, folder):
    with patch.object(mi, "OUT", folder):
        y, _ = ef.predict(d, training, x)
    labels = {ms.DIRECT: bl.name(bc.ORIGINAL, ms.DIRECT)}
    labels.update(
        {
            k: k.replace("fitted ", bc.ORIGINAL + " ", 1)
            for k in y
            if k.startswith("fitted ")
        }
    )
    return y.rename(columns=labels)[[*hr.INDEX, *bs.methods([bc.ORIGINAL])]]


def full(d, training, x, forms):
    # Recompute the old fitted-example scores independently with the batch
    # coefficients. Any changed transform, column or seed stops the transfer.
    y = original(d, training, x, et.OUT)
    fit = load(bc.OUT / d / bi.ALL / "weights.csv").set_index(
        "method", verify_integrity=True
    )
    targets = bs.methods(forms)
    if set(fit.index) != set(targets) - set(bi.BASE):
        raise ValueError("Missing fitted search")
    raw = training[gf.COLS].to_numpy()
    _, mu, sd = pf.scaled(raw, np.ones(len(raw), bool))
    z = (x[gf.COLS].to_numpy() - mu) / sd
    for k, v in fit[gf.COLS].iterrows():
        values = z @ v.to_numpy()
        if k in y:
            same(y[k], values)
        else:
            y[k] = values
    return y[[*hr.INDEX, *targets]]


def predict(d):
    bf.frozen(d)
    test, _, plan = questions(d)
    dev, add, _, old, new = ef.inputs(d)
    combined = load(et.OUT / d / "training.csv.gz")
    if not combined[mi.FIELDS].equals(
        pd.concat([dev[mi.FIELDS], add[mi.FIELDS]], ignore_index=True)
    ):
        raise ValueError("Training order changed")
    fresh = of.states(d)
    states = {k: np.vstack([old[k], new[k]]) for k in gf.NETWORK}
    a = levels(d, dev, test, old, fresh, plan)
    b = levels(d, combined, test, states, fresh, plan)
    if not a[[*hr.INDEX, *gf.REFS]].equals(b[[*hr.INDEX, *gf.REFS]]):
        raise ValueError("Changed shared reference")
    scores = [original(d, dev, a, mi.OUT), full(d, combined, b, panels()[bs.EXTENDED])]
    predictions = [plan]
    for (view, forms), y in zip(panels().items(), scores, strict=True):
        names = bs.methods(forms)
        margins = mi.predict_pairs(plan, y, names)
        if (
            not plan.equals(margins[ef.META])
            or not np.isfinite(margins[names]).all().all()
        ):
            raise ValueError("Missing or reordered choice")
        predictions.append(
            np.sign(margins[names]).astype("int8").add_prefix(view + " ")
        )
    return pd.concat(predictions, axis=1)


def lock(d):
    base = oi.OUT / d
    files = [
        HERE / "OUTSIDE_PLAN.md",
        *[HERE / f"outside_{stage}.py" for stage in ("inputs", "forward", "freeze")],
        HERE / "batch_score.py",
        bc.OUT / d / "lock.json",
        *[
            oi.OUT / (k + ".csv")
            for k in ("eligibility", "parents", "reference_samples", "design")
        ],
        *[
            base / p
            for p in (
                "amounts.csv",
                "lines.csv",
                "plates.csv",
                "prompts.csv",
                "tokens.csv",
                "states.npz",
                "inference.json",
                CHOICES,
            )
        ],
    ]
    return {
        "plan": oi.PLAN,
        "release": pm.RELEASE,
        "wheel": pm.WHEEL,
        "aligned": bl.controls(),
        "hashes": {str(f.relative_to(HERE)): fingerprint(f) for f in files},
    }


def validate(t, expected):
    methods = names()
    if (
        list(t) != [*ef.META, *methods]
        or not t.columns.is_unique
        or not t[ef.META].equals(expected)
        or not t[methods].isin([-1, 0, 1]).all().all()
    ):
        raise ValueError("Changed comparison or missing choice")
    for k in bi.BASE[:2]:
        if not t[bs.EARLY + " " + k].equals(t[bs.EXTENDED + " " + k]):
            raise ValueError("Changed measured baseline")
    return t


def frozen(d):
    bf.frozen(d)
    if json.loads((oi.OUT / d / "lock.json").read_text()) != lock(d):
        raise ValueError("Changed transfer input or prediction")
    return validate(load(oi.OUT / d / CHOICES), questions(d)[2])


def run(d, check=False):
    panel = predict(d)
    validate(panel, panel[ef.META])
    mi.compressed(oi.OUT / d / CHOICES, panel, check)
    publish(oi.OUT / d / "lock.json", lock(d), check)
    n = len(frozen(d))
    print(d, n, "comparisons", len(names()), "methods fixed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.disease, args.check)
