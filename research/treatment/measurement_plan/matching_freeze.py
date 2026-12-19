"""Lock all four searches and the baselines before allowing scores to be calculated."""

import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

import family_fit as ff
import gemma_features as gf
import head_rank as hr
import matching_inputs as mi
import matching_search as search
import proposal_fit as pf
import proposal_freeze as prev
import proposal_model as pm
from common import HERE, PINS, fingerprint, load, publish, same
from matching_inputs import OUT

INPUTS = [
    "training",
    "restored",
    "levels",
    "prior",
    "coverage",
    "baseline",
    *[f"{s}_{k}" for s in search.mp.STAGES for k in ("edges", "levels")],
]
SUMMARIES = [
    "ridge",
    "learning",
    "stages",
    "amounts",
    "diagnostics",
    "completion",
    "selected",
]
RECORD = "proposals.json.gz"
OUTPUT = "predictions.csv.gz"


def name(stage, model, seed):
    return f"{stage} {model} {seed}"


def read_record(src, d, search, seed):
    if isinstance(src, dict):
        return src[d, search, seed]
    return json.loads((src / f"{d}-{search}-{seed}.json").read_text())


def checkpoints(record, d, stage, seed, examples):
    order, train = search.order(d, seed, examples)
    if (record["study"], record["search"], record["examples"], record["order"]) != (
        d,
        stage,
        pf.digest(train),
        order,
    ):
        raise ValueError("Wrong training input or order")
    return prev.verify_run(record, prev.LINEAR, seed, train)


def block(d, stage, src, draws, diagnostics, completion):
    x, test, data = search.prepare(d, stage)
    raw = x[gf.COLS].to_numpy()
    _, mu, sd = pf.scaled(raw, np.ones(len(raw), dtype=bool))
    z = (test[gf.COLS].to_numpy() - mu) / sd
    choices = {}
    for seed in pm.SEEDS:
        ex = search.examples(x, data, stage, seed)
        record = read_record(src, d, stage, seed)
        steps = checkpoints(record, d, stage, seed, ex)
        draws.append(record)
        base = {"search": stage, "seed": seed, "order": record["order"]}
        completion.append(
            {
                **base,
                "status": record["status"],
                "failed_at": record.get("failed_at"),
                "examples": record["examples"],
            }
        )
        candidates = search.controls(ex, steps[0], seed)
        for step, value in steps.items():
            w = value.clip(-1, 1)
            v, r = search.choice(x, data, w)
            if data is None:
                same(prev.choose(x, w)[0], v)
            diagnostics.append(
                {
                    **base,
                    "model": search.GAN,
                    "step": step,
                    **r,
                    **pm.metrics(ex, value),
                }
            )
            if step == pm.STEPS[-1] and record["status"] == "completed":
                choices[name(stage, search.GAN, seed)] = v
                masked = v.copy()
                masked[len(gf.REFS) :] = 0
                choices[name(stage, search.BYPASS, seed)] = masked
        if set(candidates) != set(prev.CONTROLS):
            raise ValueError("Incomplete controls")
        for model, w in candidates.items():
            v, r = search.choice(x, data, w)
            diagnostics.append(
                {**base, "model": model, "step": 0, **r, **pm.metrics(ex, w)}
            )
            choices[name(stage, model, seed)] = v
    if stage == "fitted":
        choices[search.DIRECT] = search.fitted(data["examples"])[0]
    predictions = test[hr.INDEX].assign(**{k: z @ v for k, v in choices.items()})
    fitted = pd.DataFrame(choices, index=gf.COLS).T.rename_axis("method").reset_index()
    return predictions, fitted


def save_records(records, file, check):
    raw = json.dumps(
        records, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    if check:
        if gzip.decompress(file.read_bytes()) != raw:
            raise ValueError("Changed raw proposals")
    else:
        file.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))


def archived(d):
    with gzip.open(OUT / d / RECORD, "rt") as f:
        records = json.load(f)
    keys = {(d, stage, seed) for stage in search.SEARCHES for seed in pm.SEEDS}
    mapping = {(r["study"], r["search"], r["seed"]): r for r in records}
    if set(mapping) != keys or len(keys) != len(records):
        raise ValueError("Expected one fit per search and seed")
    return mapping


def dependencies(d):
    root = OUT / d
    files = [
        HERE / "MATCHING_PLAN.md",
        HERE / "common.py",
        HERE / "gemma_features.py",
        HERE / "head_rank.py",
        HERE / "family_fit.py",
        HERE / "proposal_fit.py",
        HERE / "proposal_freeze.py",
        HERE / "proposal_model.py",
        HERE.parent / "repurpose/release.py",
        *[HERE / f"matching_{s}.py" for s in ("inputs", "pairs", "search", "freeze")],
        hr.OUT / d / "lock.json",
        ff.OUT / d / "lock.json",
        pm.ROOT / "lock.json",
        pm.ROOT / "completion.csv",
        pm.ROOT / d / "pairs.csv",
        *[root / f"{s}.csv.gz" for s in INPUTS],
        *[root / f"{s}.csv" for s in SUMMARIES],
        root / RECORD,
        root / OUTPUT,
    ]
    for f, fn in [
        (hr.OUT, hr.lock),
        (ff.OUT, ff.lock),
        (hr.er.OUT, hr.er.hashes),
        (hr.er.PRIOR, ff.baseline.hashes),
    ]:
        if fn(d) != json.loads((f / d / "lock.json").read_text()):
            raise ValueError("Changed prior inputs")
    return {str(f.relative_to(HERE.parent)): fingerprint(f) for f in files}


def lock(d):
    return {
        "release": pm.RELEASE,
        "wheel": pm.WHEEL,
        "search": prev.LINEAR,
        "plan": mi.PLAN,
        "hashes": dependencies(d),
    }


def frozen(d):
    if lock(d) != json.loads((OUT / d / "lock.json").read_text()):
        raise ValueError("Changed input, fit or prediction")
    pred = load(OUT / d / OUTPUT)
    targets = load(hr.OUT / d / "design.csv")
    if not targets.equals(pred[targets.columns]) or pred.isna().any().any():
        raise ValueError("Incomplete forecasts")
    return pred


def run(d, directory, check=False):
    root = OUT / d
    records = []
    diagnostics = []
    completion = []
    sourced = archived(d) if directory is None else directory
    if directory is None and not check:
        raise ValueError("Use a fresh fit directory for writing")
    design = load(hr.OUT / d / "design.csv")
    base = load(root / "baseline.csv.gz")
    if not base[list(design)].equals(design):
        raise ValueError("Wrong questions")
    forecasts = []
    weights = []
    for stage in search.SEARCHES:
        frame, chosen = block(d, stage, sourced, records, diagnostics, completion)
        forecasts.append(frame)
        weights.append(chosen)
    x = forecasts[0]
    for right in forecasts[1:]:
        if not x[hr.INDEX].equals(right[hr.INDEX]):
            raise ValueError("Question order")
        x = pd.concat([x, right.drop(columns=hr.INDEX)], axis=1)
    names = [k for k in x if k not in hr.INDEX]
    compared = mi.predict_pairs(design, x, names)
    saved = pd.concat([base, compared[names]], axis=1)
    if not saved.columns.is_unique or saved.isna().any().any():
        raise ValueError("Duplicate or missing prediction")
    mi.compressed(root / OUTPUT, saved, check)
    publish(root / "completion.csv", pd.DataFrame(completion), check)
    publish(root / "diagnostics.csv", pd.DataFrame(diagnostics), check)
    publish(root / "selected.csv", pd.concat(weights, ignore_index=True), check)
    save_records(records, root / RECORD, check)
    publish(root / "lock.json", lock(d), check)
    print(
        d,
        len(frozen(d)),
        "decisions across both rules",
        len(records),
        "fits",
        pd.DataFrame(completion).status.value_counts().to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--directory", type=Path)
    p.add_argument("--check", action="store_true")
    options = p.parse_args()
    run(options.disease, options.directory, options.check)
