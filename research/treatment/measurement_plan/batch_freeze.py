"""Record predictions from the same search with and without overlapping RNA batches."""

import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

import batch_control as bc
import batch_inputs as bi
import batch_learn as bl
import expanded_training as et
import gemma_features as gf
import head_rank as hr
import matching_freeze as mf
import matching_inputs as mi
import matching_search as ms
import proposal_fit as pf
import proposal_model as pm
from common import HERE, PINS, fingerprint, load, publish, same
from head_inputs import PRIMARY

CLEAN = "excluded"
VIEWS = [bi.ALL, CLEAN]
OUT = bc.OUT
FILES = [
    "design.csv",
    "training.csv.gz",
    "levels.csv.gz",
    "ridge.csv",
    "baseline.csv.gz",
    "lines.csv",
]


def digests(f, supported):
    files = [*FILES]
    if supported:
        files.extend(
            f"{s}_{k}.csv.gz" for s in ms.mp.STAGES for k in ("edges", "levels")
        )
    # Digest uncompressed CSV bytes to avoid changes from gzip headers.
    import hashlib

    return {
        p: hashlib.sha256(gzip.decompress((f / p).read_bytes())).hexdigest()
        if p.endswith(".gz")
        else fingerprint(f / p)
        for p in files
    }


def predict(d, group, cache):
    f = cache / group / d
    folder = OUT / d / group
    log = load(f / "design.csv")
    design = log.drop(columns="position")
    base = load(f / "baseline.csv.gz")
    if not design.equals(base[list(design)]) or base.isna().any().any():
        raise ValueError("Changed design")
    supported = bl.ordered(d, group)
    inputs = digests(f, supported)
    entries = []
    if supported:
        # Verify the examples, checkpoints, selection and digests without refitting.
        bl.job(d, group, cache, True)
        data = load(f / "training.csv.gz")
        levels = load(f / "levels.csv.gz")
        models = load(folder / "weights.csv").set_index("method", verify_integrity=True)
        raw = data[gf.COLS].to_numpy()
        _, mu, sd = pf.scaled(raw, np.ones(len(raw), bool))
        z = (levels[gf.COLS].to_numpy() - mu) / sd
        scores = levels[hr.INDEX].assign(
            **{k: z @ v.to_numpy() for k, v in models[gf.COLS].iterrows()}
        )
        margins = mi.predict_pairs(design, scores, list(models.index))
        names = list(models.index)
        if margins.isna().any().any():
            raise ValueError("Missing prediction")
        base = pd.concat([base, margins[names]], axis=1)
        with gzip.open(folder / mf.RECORD, "rt") as stream:
            runs = json.load(stream)
        for r in runs:
            entries.append(
                {
                    "group": group,
                    "form": r["form"],
                    "seed": r["seed"],
                    "status": r["status"],
                    "failed_at": r.get("failed_at"),
                    "order": r["order"],
                    "origin": "previous"
                    if group == bi.ALL and r["form"] == bc.ORIGINAL
                    else "new",
                    "choices": len(design),
                    "examples": r["examples"],
                }
            )
    return (
        base.assign(position=log.position, block=group, supported=supported),
        entries,
        inputs,
    )


def lock(d):
    base = OUT / d
    files = [
        HERE / "BATCH_PLAN.md",
        *[
            HERE / f"batch_{k}.py"
            for k in ("control", "metadata", "inputs", "learn", "freeze")
        ],
        bc.CONTROL / "lock.json",
        et.OUT / d / "lock.json",
        *[
            base / p
            for p in (
                "pairs.csv",
                "masks.csv",
                "support.csv",
                "stages.csv",
                "completion.csv",
                "inputs.json",
            )
        ],
        *[base / (k + ".csv.gz") for k in VIEWS],
    ]
    for group in bi.GROUPS:
        if bl.ordered(d, group):
            files.extend(
                base / group / k
                for k in ("selection.csv", "loss.csv", "weights.csv", mf.RECORD)
            )
    return {
        "plan": bc.PLAN,
        "release": pm.RELEASE,
        "wheel": pm.WHEEL,
        "controls": bl.controls(),
        "hashes": {str(f.relative_to(HERE)): fingerprint(f) for f in files},
    }


def earlier(d):
    z = et.frozen(d)
    return z[z.rule.eq(PRIMARY)].reset_index(drop=True)


def verify(d, a, b):
    planned = load(OUT / d / "pairs.csv")
    if not (
        planned.block.equals(b.block)
        and a.block.eq(bi.ALL).all()
        and a.position.equals(b.position)
        and np.array_equal(a.position, np.arange(len(planned)))
        and len(a) == len(b) == len(planned)
        and len(a) > 0
        and a.columns.is_unique
        and b.columns.is_unique
    ):
        raise ValueError("Missing comparisons")
    old = earlier(d)
    keys = list(load(hr.OUT / d / "design.csv"))
    for t in (a, b):
        if (
            not t[keys].equals(planned[keys])
            or not t[keys].equals(old[keys])
            or t[bi.BASE].isna().any().any()
        ):
            raise ValueError("Changed questions")
        same(t[bi.BASE[:2]], old[bi.BASE[:2]])
    same(a[bi.BASE], old[bi.BASE])
    for k in a:
        if k.startswith(bc.ORIGINAL + " "):
            ref = (
                k.replace(bc.ORIGINAL, "fitted", 1)
                if k != bl.name(bc.ORIGINAL, ms.DIRECT)
                else ms.DIRECT
            )
            same(a[k], old[ref])
    for j, subset in b.groupby("block"):
        if not subset.supported.eq(bl.ordered(d, str(j))).all():
            raise ValueError("Unsupported results")
    return a, b


def frozen(d):
    if lock(d) != json.loads((OUT / d / "lock.json").read_text()):
        raise ValueError("Batch inputs, model or forecasts changed")
    return verify(d, *[load(OUT / d / (s + ".csv.gz")) for s in VIEWS])


def run(d, cache, check):
    root = OUT / d
    blocks = []
    entries = []
    hashes = {}
    for group in bi.GROUPS:
        x, log, meta = predict(d, group, cache)
        blocks.append(x)
        entries.extend(log)
        hashes[group] = meta
    full = blocks[0]
    clean = pd.concat(blocks[1:], ignore_index=True).sort_values(
        "position", ignore_index=True
    )
    clean.block = clean.block.astype(int)
    verify(d, full, clean)
    publish(root / "completion.csv", pd.DataFrame(entries), check)
    publish(root / "inputs.json", hashes, check)
    for k, t in zip(VIEWS, [full, clean], strict=True):
        mi.compressed(root / (k + ".csv.gz"), t, check)
    publish(root / "lock.json", lock(d), check)
    frozen(d)
    print(
        d,
        len(entries),
        "fits",
        len(clean),
        "comparisons",
        clean.supported.sum(),
        "with all training stages",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.disease, a.cache, a.check)
