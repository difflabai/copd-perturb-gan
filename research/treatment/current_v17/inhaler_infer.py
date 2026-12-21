"""Complete the 29-drug coverage and sample an independent batch for seven drugs."""

import argparse
import hashlib
import json
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import full_infer as f
    from full_infer import HERE, SEEDS, STATES, read, stamp
with local_imports():
    import inhaler_robustness as old
require_local(f, old)
PLAN = "488b6b615ea2d7207b6ab83b56ad581a0324eca6"
P = HERE / "inhaler_decoder"
INDEX = 3
BATCH = 11
PANEL = HERE / "comparators/panel.csv"
ORIGINAL = f.inputs
FILES = [
    *f.FILES,
    "INHALER_DECODER_PLAN.md",
    "inhaler_infer.py",
    "inhaler/robustness/panel.csv",
    "comparators/panel.csv",
    "comparators/diagnostics.csv",
    "comparators/predictions.json",
]


def roster():
    panel = read(PANEL)
    old.p.cr.inf.frozen()
    earlier = read(old.OUT / "panel.csv")
    pd.testing.assert_frame_equal(earlier.iloc[:9], panel[earlier.columns])
    if (
        len(panel) != 9
        or not panel.um.eq(1.0).all()
        or not panel.key.is_unique
        or not panel.inchikey.is_unique
    ):
        raise ValueError("Nine drugs required")
    return panel


def records():
    diag = read(HERE / "comparators/diagnostics.csv")
    return (
        diag[diag.state.isin(STATES)]
        .set_index(["state", "key"], verify_integrity=True)
        .prompt_hash.to_dict()
    )


def inputs(model):
    previous, texts, _ = ORIGINAL(model)
    panel = roster()
    expected = records()
    overlap = set(previous.key) & set(panel.key)
    if (
        len(overlap) != 7
        or set(panel.key) - overlap != {old.SAL, old.MAIN}
        or len(expected) != 30
    ):
        raise ValueError("Wrong additional and repeat drugs")
    previous = previous.astype({"um": float})
    panel = panel.astype({"um": float})
    pd.testing.assert_frame_equal(
        previous.set_index("key").loc[sorted(overlap)],
        panel[list(previous)].set_index("key").loc[sorted(overlap)],
    )
    prompts = {}
    for state, key, digest, text in f.cf.prompts(panel, f.cd.OUT, model):
        if state not in STATES:
            continue
        if (
            expected[state, key] != digest
            or hashlib.sha256(text.encode()).hexdigest() != digest
        ):
            raise ValueError("Modified prompt")
        if (key in overlap or key == "blank") and texts[state, key] != text:
            raise ValueError("Repeat does not match")
        prompts[state, key] = text
    if set(prompts) != set(expected):
        raise ValueError("Missing repeat drug or blank")
    return panel, prompts, expected


def per_seed(state, seed, keys, conf, hashes, stops):
    if len(keys) != 9 or conf["size"] != BATCH:
        raise ValueError("Batch changed")
    (rows,) = f.schedule(keys, state, seed, BATCH)
    meta = f.receipt(conf, state, seed, INDEX, rows, hashes, stops)
    yield P / "draws" / f"{state}-{seed}-{INDEX:02d}.npz", meta


@contextmanager
def study():
    with ExitStack() as stack:
        for k, v in {
            "P": P,
            "inputs": inputs,
            "per_seed": per_seed,
            "FILES": FILES,
        }.items():
            stack.enter_context(patch.object(f, k, v))
        yield


def frozen(model):
    with study():
        return f.frozen(model)


def archived():
    panel = roster()
    metadata = json.loads((P / "inference.json").read_bytes())
    conf = metadata["settings"]
    original = json.loads((f.P / "inference.json").read_bytes())
    original_settings = original["settings"]
    if (
        conf["source"]["files"] != {k: stamp(HERE / k) for k in FILES}
        or any(
            conf[k] != original_settings[k]
            for k in ("environment", "temperature", "limit")
        )
        or any(
            conf["source"][k] != original_settings["source"][k]
            for k in ("model", "weights")
        )
        or conf["size"] != BATCH
        or metadata["stops"] != original["stops"]
    ):
        raise ValueError("Different model, receipt or request")
    fingerprints = records()
    seen = {}
    for state in STATES:
        for seed in SEEDS:
            for path, meta in per_seed(
                state, seed, list(panel.key), conf, fingerprints, metadata["stops"]
            ):
                f.load_batch(path, meta)
                seen[path.name] = stamp(path)
    if seen != metadata["files"] or set(seen) != {
        p.name for p in (P / "draws").glob("*.npz")
    }:
        raise ValueError("Changed token stream")
    return ["blank1", "blank2", *panel.key]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path)
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--inspect", action="store_true")
    cli.add_argument("--check", action="store_true")
    with study():
        f.run(batch=BATCH, **vars(cli.parse_args()))
