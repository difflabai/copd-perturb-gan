"""One job for a plate group. Save the training draws before opening any test outcomes."""

import argparse
import gzip
import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import batch_control as bc
import batch_inputs as bi
import expanded_training as et
import gemma_features as gf
import matching_freeze as mf
import matching_inputs as mi
import matching_pairs as mp
import matching_search as ms
import proposal_model as pm
from common import HERE, PINS, fingerprint, load, publish, same


def controls():
    receipt = json.loads((bc.CONTROL / "lock.json").read_text())
    if (
        receipt["plan"] != bc.PLAN
        or receipt["wheel"] != pm.WHEEL
        or any(
            fingerprint(HERE / name) != digest
            for name, digest in receipt["hashes"].items()
        )
    ):
        raise ValueError("Changed artificial control")
    return receipt["passed"]


def full(d):
    # For the existing approach on the complete panel, reuse all six locked searches.
    # Only the matched search with fitted starting examples is relevant here.
    with et.expanded():
        records = mf.archived(d)
    return {s: {**records[d, "fitted", s], "form": bc.ORIGINAL} for s in pm.SEEDS}


def job_inputs(d, group, cache):
    folder = cache / group
    with patch.object(mi, "OUT", folder), patch.object(mp, "OUT", folder):
        train, levels = mi.inputs(d)
        if group == bi.ALL:
            ref = load(et.OUT / d / "training.csv.gz")
            same(ref[gf.COLS], train[gf.COLS])
        panels = dict(mp.panels(d, train))
    return train, levels, panels


def ordered(study, group):
    status = load(bc.OUT / study / "stages.csv", dtype={"group": "str"})
    stages = status[status.group.eq(group)]
    if len(stages) != len(mp.STAGES) or set(stages.stage) != set(mp.STAGES):
        raise ValueError("Incorrect training stages")
    return bool(stages.comparisons.min() > 0)


def name(form, method, seed=None):
    return f"{form} {method}" + (f" {seed}" if seed is not None else "")


def labels(with_aligned):
    return bc.FORMS if with_aligned else [bc.ORIGINAL]


def job(d, group, cache, check=False):
    permitted = controls()
    file = bc.OUT / d / group
    if not ordered(d, group):
        if file.exists():
            raise ValueError("Outputs assigned to unsupported training panel")
        print(d, group, "Missing training comparisons")
        return
    archive = file / mf.RECORD
    if not check and archive.exists():
        raise FileExistsError("Do not replace a run")
    previous = {}
    if check:
        with gzip.open(archive, "rt") as f:
            raw = json.load(f)
        previous = {(r["form"], r["seed"]): r for r in raw}
        if set(previous) != {
            (k, s) for k in labels(permitted) for s in pm.SEEDS
        } or len(previous) != len(raw):
            raise ValueError("Missing or repeated run")
    _train, _levels, data = job_inputs(d, group, cache)
    records = []
    diagnostics = []
    losses = []
    models = {}
    original = full(d) if group == bi.ALL else {}
    for seed in [None, *pm.SEEDS]:
        examples, rows = bc.directions(data["examples"], seed, permitted)
        losses.extend(rows)
        for form, ex in examples.items():
            if seed is None:
                models[name(form, ms.DIRECT)] = ex[0]
                continue
            old = previous.get((form, seed)) if check else None
            if original and form == bc.ORIGINAL:
                if check and old != original[seed]:
                    raise ValueError("Wrong earlier run")
                old = original[seed]
            record, picked, audit = bc.preferences(data, seed, form, d, ex, old)
            records.append(record)
            diagnostics.extend(audit)
            for method, v in picked.items():
                models[name(form, method, seed)] = v
                if method == ms.GAN:
                    masked = v.copy()
                    masked[len(gf.REFS) :] = 0
                    models[name(form, ms.BYPASS, seed)] = masked
    weights = pd.DataFrame(models, index=gf.COLS).T.rename_axis("method").reset_index()
    if group == bi.ALL:
        saved = load(et.OUT / d / "selected.csv").set_index("method")
        for key, val in models.items():
            if key.startswith(bc.ORIGINAL + " "):
                ref = (
                    key.replace(bc.ORIGINAL, "fitted", 1)
                    if key != name(bc.ORIGINAL, ms.DIRECT)
                    else ms.DIRECT
                )
                same(val, saved.loc[ref, gf.COLS])
    publish(file / "weights.csv", weights, check)
    publish(
        file / "loss.csv",
        pd.DataFrame(losses, columns=["seed", "example", "before", "after", "updates"]),
        check,
    )
    publish(file / "selection.csv", pd.DataFrame(diagnostics), check)
    mf.save_records(records, archive, check)
    print(
        d,
        group,
        len(records),
        "runs archived",
        sum(r["status"] == "completed" for r in records),
        "completed",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("group", choices=bi.GROUPS)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    job(a.disease, a.group, a.cache, a.check)
