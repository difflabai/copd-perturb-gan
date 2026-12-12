"""Precompute or exactly verify two CellGemma states and two chemical encoders."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd

from enrol import CACHE, PROJECTS, loaded, place

# isort: off
from chemical import features
from forward import environment, inputs, load_model, snapshot, unpack, vectors
from resources import save
# isort: on

STATES = ("separate", "direct")


def raw(d, panel):
    """Ordering here follows inputs, which emits in source-table order."""
    return inputs(d, snapshot(), panel, STATES)


def entries(d, panel):
    # Re-read small chunks of unpadded prompts. Repeated blanks must match.
    blank = {}
    for i in range(0, len(panel), 96):
        for record, pair in raw(d, panel.iloc[i : i + 96]):
            state = record["state"]
            if record["key"] == "blank":
                if state in blank:
                    if record != blank[state]:
                        raise ValueError("Blank drift")
                    continue
                blank[state] = record
            yield record, pair


def tensor_digest(t):
    y = np.ascontiguousarray(t)
    return hashlib.sha256(y.tobytes()).hexdigest()


def pack(path, arrays, write):
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        np.savez_compressed(path, **arrays)
    with np.load(path, allow_pickle=False) as saved:
        if set(saved.files) != set(arrays):
            raise ValueError("Unexpected artifact")
        for k, v in arrays.items():
            np.testing.assert_array_equal(v, saved[k])


def tokenize_panel(d, panel, write):
    rows = []
    for rec, pair in entries(d, panel):
        rows.append(rec)
        if len(rows) % 500 == 0:
            print(d, "prompts", len(rows))
    t = pd.DataFrame(rows)
    if len(t) != 2 * (len(panel) + 1) or not t["hash"].is_unique:
        raise ValueError("Duplicate or incomplete context")
    save(place(d) / "prompts.csv", t, write)
    return t


def ordered(t, panel, s):
    f = t[t.state == s]
    if f.key.tolist() != ["blank", *panel.key]:
        raise ValueError("Drug order")
    return f.index.to_numpy()


def forward(d, panel, t, net, device, write):
    path = CACHE / (d + "-forward.npz")
    order = {s: ordered(t, panel, s) for s in STATES}
    if net is not None:
        data = []
        for i, (rec, vec) in enumerate(vectors(entries(d, panel), net, device, d)):
            if rec != t.iloc[i].to_dict():
                raise ValueError("Prompt changed")
            data.append(vec)
        bits = np.stack(data)
        pack(path, {"bits": bits, "hashes": t["hash"].to_numpy(dtype=str)}, write)
    with np.load(path, allow_pickle=False) as ar:
        np.testing.assert_array_equal(t["hash"].to_numpy(), ar["hashes"])
        bits = ar["bits"]
    if bits.shape != (len(t), 2, 2560) or not np.isfinite(unpack(bits)).all():
        raise ValueError("Invalid vector collection")
    a, b = [unpack(bits[i, 0]).astype(float) for i in order.values()]
    prefix_cos = np.sum(a * b, axis=1) / (
        np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    )
    if prefix_cos.min() < 0.999:
        raise ValueError("Prefix depends on the cell prompt")
    # Store the bfloat16 representations without precision loss.
    pack(
        place(d) / "states.npz",
        {
            "prefix": bits[order["separate"], 0],
            **{s: bits[i, 1] for s, i in order.items()},
            "keys": np.array(["blank", *panel.key]),
        },
        write,
    )
    conf = place(d) / "inference.json"
    env = (
        environment(net, device)
        if net is not None
        else json.loads(conf.read_text())["model"]
    )
    save(
        conf,
        {
            "model": env,
            "rows": len(bits),
            "bits_sha256": tensor_digest(bits),
            "prefix_min_cosine": float(prefix_cos.min()),
            "prefix_exact": int((a == b).all(axis=1).sum()),
        },
        write,
    )


def derive(d, panel, write):
    x, checks = features(panel)
    if checks.unknown.sum() > 0 or not checks.tau_train.equals(panel.prior_tau):
        raise ValueError("Token or overlap mismatch")
    if not checks.tau_parent.equals(panel.parent):
        raise ValueError("Organic parent mismatch")
    save(place(d) / "chemical.csv", checks, write)
    save(
        place(d) / "arrays.json",
        {k: {"sha256": tensor_digest(v), "shape": list(v.shape)} for k, v in x.items()},
        write,
    )
    pack(
        CACHE / (d + "-chemical.npz"),
        {"keys": panel.key.to_numpy(dtype=str), **x},
        write,
    )


def run(args):
    net = load_model(args.device) if args.forward else None
    for d in args.project or PROJECTS:
        panel = loaded(d)
        print(d, "panel", len(panel), flush=True)
        if args.prepare or not args.forward:
            derive(d, panel, args.write)
            t = tokenize_panel(d, panel, args.write)
        else:
            t = pd.read_csv(place(d) / "prompts.csv", keep_default_na=False)
        if not args.prepare or args.forward:
            forward(d, panel, t, net, args.device, args.write)
        print(d, "ready", len(t), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prepare", action="store_true")
    cli.add_argument("--forward", action="store_true")
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--project", nargs="+", choices=PROJECTS)
    cli.add_argument("--write", action="store_true")
    run(cli.parse_args())
