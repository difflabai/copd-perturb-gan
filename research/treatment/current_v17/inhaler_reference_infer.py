"""Evaluate the spelling test on the three controls, preserving each prior prompt."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_text_infer as text
    from inhaler_text_infer import HERE, bf, f, inf, panel, publish, rank, read, stamp
require_local(text, panel, rank, inf, f, bf)
P = HERE / "inhaler_reference"
PLAN = HERE / "INHALER_REFERENCE_PLAN.md"
STATES = ("reference", "direct", "projected")
FILES = [
    HERE / "inhaler_reference_infer.py",
    PLAN,
    text.PREP,
    text.RECEIPT,
    rank.LOCK,
    HERE / "inhaler_identity" / "receipt.json",
]
PREP = P / "inputs.json"


def inputs():
    return {str(k.relative_to(HERE)): stamp(k) for k in FILES}


def bases():
    x = read(text.DATA)
    text.verify_panel(x, panel.frozen())
    keys, t, raw = inf.frozen()
    check = ["blank", *x.parent.unique()]
    original = {s: {k: v[keys.index(k)] for k in check} for s, v in raw.items()}
    env = json.loads(text.RECEIPT.read_bytes())["env"]
    return x, t, original, env


def prompts(model, x):
    source = list(f.f.cf.prompts(x, panel.cd.OUT, model))
    old = (
        read(panel.P / "diagnostics.csv")
        .set_index(["state", "key"], verify_integrity=True)
        .prompt_hash.to_dict()
    )
    check = (
        read(text.P / "diagnostics.csv")
        .set_index("key", verify_integrity=True)
        .prompt_hash.to_dict()
    )
    if [(s, k) for s, k, h, a in source] != [
        (s, k) for s in [*STATES, "generated"] for k in ["blank", *x.key]
    ] or len({z[2] for z in source}) != 144:
        raise ValueError("Changed inputs")
    by_state = {}
    for s, k, h, a in source:
        if old.get((s, k), h) != h or (s == "generated" and check[k] != h):
            raise ValueError("Different prompt")
        by_state.setdefault(s, []).append((k, h, a))
    return by_state


def validate(a, stats, s, x, t, original):
    f.verify(a, stats, ["blank", *x.key], t)
    if (
        len(stats) != 36
        or not stats.confirmed.all()
        or stats.prompt_hash.nunique() != 36
        or len(original[s]) != 6
    ):
        raise ValueError("Missing controls")
    for i, k in enumerate(stats.key):
        if k in original[s]:
            np.testing.assert_array_equal(a[i], original[s][k])
    return bf.data_hash(a)


def load_state(s, x, t, original, env):
    with np.load(P / (s + ".npz"), allow_pickle=False) as z:
        a = z["vectors"]
    info = json.loads((P / (s + ".json")).read_bytes())
    stats = read(P / (s + ".csv"))
    digest = validate(a, stats, s, x, t, original)
    if info != {
        "sources": inputs(),
        "environment": env,
        "digest": digest,
        "stats": stamp(P / (s + ".csv")),
    }:
        raise ValueError("Changed files")
    return a


def checked(states):
    x, t, original, env = bases()
    publish(PREP, inputs(), True)
    return x, t, {s: load_state(s, x, t, original, env) for s in states}


@torch.inference_mode()
def run(model, wheel, states, device, check, prepare):
    if len(set(states)) != len(states):
        raise ValueError("Repeated state")
    if not model:
        if not check or prepare or wheel:
            raise ValueError("Expected a snapshot")
        checked(states)
        return
    panel.active.audit(wheel)
    inf.active_receipts.run(True, None)
    x, t, original, env = bases()
    if prepare:
        publish(PREP, inputs(), check)
    publish(PREP, inputs(), True)
    all_prompts = prompts(model, x)
    print("Matched", sum(map(len, all_prompts.values())), "prompts", flush=True)
    if prepare:
        return
    tok, net, actual = bf.load(model, device)
    if env != actual:
        raise ValueError("Different model")
    for s in states:
        batch = all_prompts[s]
        vocab = bf.sign_vocab(tok, t.gene.tolist(), batch[0][2])
        vectors = []
        rows = []
        for i, (k, h, content) in enumerate(batch):
            a, info = f.infer(net, tok, content, vocab, device)
            b, more = f.infer(net, tok, content, vocab, device)
            np.testing.assert_array_equal(a, b)
            if info != more:
                raise ValueError("Different repeats")
            if k in original[s]:
                np.testing.assert_array_equal(a, original[s][k])
            vectors.append(a)
            rows.append(dict(key=k, prompt_hash=h, confirmed=True, **info))
            if i % 3 == 0:
                print(s, i, k, flush=True)
        a = np.stack(vectors)
        table = pd.DataFrame(rows)
        digest = validate(a, table, s, x, t, original)
        path = P / (s + ".npz")
        if check:
            with np.load(path, allow_pickle=False) as z:
                np.testing.assert_array_equal(a, z["vectors"])
        else:
            np.savez_compressed(path, vectors=a)
        publish(P / (s + ".csv"), table, check)
        publish(
            P / (s + ".json"),
            {
                "sources": inputs(),
                "environment": env,
                "digest": digest,
                "stats": stamp(P / (s + ".csv")),
            },
            check,
        )
        np.testing.assert_array_equal(a, load_state(s, x, t, original, env))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path, nargs="?")
    cli.add_argument("--wheel", type=Path)
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--states", choices=STATES, nargs="+", default=STATES)
    cli.add_argument("--prepare", action="store_true")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
