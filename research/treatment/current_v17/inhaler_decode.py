"""Archive new inhaler responses and measure how distinct the repeated drugs are."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import full_decode as dec
    import full_sensitivity as sens
    from full_decode import HERE, SEEDS, STATES, bf, publish, stamp
with local_imports():
    import inhaler_infer as s
    from inhaler_infer import P, f, old
require_local(f, s, dec, sens, old)
RECORD = P / "predictions.json"
FILES = [
    HERE / "inhaler_decode.py",
    HERE / "full_sensitivity.py",
    HERE / "full_decode.py",
    f.P / "decoded.json",
    P / "inference.json",
    P / "responses.csv",
    P / "repeats.csv",
    old.OUT / "panel.csv",
]
VIEWS = (*dec.VIEWS, "consistent")
ADD = (old.SAL, old.MAIN)
CENTERS = ["both", "blank1", "blank2", "no_blank"]


def contrast(v, kind="both", omit=None):
    z = np.asarray(v, dtype=float)
    if (
        z.ndim != 3
        or len(z) != len(SEEDS)
        or z.shape[1] <= 2
        or kind not in CENTERS
        or not np.isfinite(z).all()
    ):
        raise ValueError("Wrong prediction shape or blank")
    if omit is not None:
        z = np.delete(z, SEEDS.index(omit), axis=0)
    base = z[:, :2].mean(axis=1)
    if kind == "no_blank":
        base = np.zeros_like(base)
    if kind in ("blank1", "blank2"):
        base = z[:, int(kind[-1]) - 1]
    return (z[:, 2:] - base[:, None]).mean(axis=0)


def merged(keys, one, extra, two, order, swap=False):
    first = keys[2:]
    more = extra[2:]
    if (
        keys[:2] != ["blank1", "blank2"]
        or extra[:2] != keys[:2]
        or len(first) != len(set(first))
        or len(more) != len(set(more))
        or set(more) - set(first) != set(ADD)
        or len(first) != 27
        or len(more) != 9
        or set(first) | set(more) != set(order)
        or len(order) != 29
    ):
        raise ValueError("Different assembled panel")
    if (
        one.shape[0] != len(first)
        or two.shape[0] != len(more)
        or one.shape[1] != two.shape[1]
    ):
        raise ValueError("Unmatched input matrices")
    return np.stack(
        [
            two[more.index(k)]
            if k in ADD or swap and k in more
            else one[first.index(k)]
            for k in order
        ]
    )


def repeated(a, b, keys, state, rule, seed):
    def unit(v):
        n = np.linalg.norm(v, axis=1, keepdims=True)
        return np.divide(v, n, out=np.zeros_like(v), where=n > 0)

    if a.shape != b.shape or len(a) != len(keys) or len(set(keys)) != 7:
        raise ValueError("Unmatched repeats")
    raw = unit(a) @ unit(b).T
    centered = unit(a - a.mean(0)) @ unit(b - b.mean(0)).T
    out = []
    for i, key in enumerate(keys):
        nr = centered[i]
        other = np.delete(nr, i)
        out.append(
            {
                "state": state,
                "rule": rule,
                "draw": seed,
                "key": key,
                "raw": raw[i, i],
                "centered": nr[i],
                "nearest": keys[np.argmax(nr)],
                "unique_match": nr[i] > other.max(),
                "margin": nr[i] - other.max(),
                "empty": not np.any(a[i]) or not np.any(b[i]),
            }
        )
    return out


def comparisons(old_keys, old_data, keys, new_data):
    common = sorted(set(old_keys[2:]) & set(keys[2:]))
    rows = []
    for state in STATES:
        for rule in VIEWS:
            a, b = old_data[state][rule], new_data[state][rule]
            i1 = [old_keys.index(k) for k in common]
            i2 = [keys.index(k) for k in common]
            x = a[:, i1].astype(float) - a[:, :2].astype(float).mean(1, keepdims=True)
            y = b[:, i2].astype(float) - b[:, :2].astype(float).mean(1, keepdims=True)
            for i, seed in enumerate(SEEDS):
                rows.extend(repeated(x[i], y[i], common, state, rule, str(seed)))
            rows.extend(repeated(x.mean(0), y.mean(0), common, state, rule, "mean"))
    return pd.DataFrame(rows)


def metadata(keys, states):
    return {
        "keys": keys,
        "inputs": {str(k.relative_to(HERE)): stamp(k) for k in FILES},
        "plan": s.PLAN,
        "states": states,
    }


def frozen():
    keys = s.archived()
    initial, tissue, earlier = dec.frozen()
    states = json.loads(RECORD.read_text())
    v1 = {}
    v2 = {}
    hashes = {}
    for state in STATES:
        with np.load(P / (state + ".npz"), allow_pickle=False) as z:
            if set(z.files) != {*VIEWS, "earlier_consistent"}:
                raise ValueError("Mismatched views")
            a = {k: z[k] for k in z.files}
        for name, v in a.items():
            size = len(initial) if name == "earlier_consistent" else len(keys)
            dtype = np.int8 if name == "signs" else np.float32
            if (
                v.shape != (len(SEEDS), size, len(tissue))
                or v.dtype != dtype
                or not np.isfinite(v).all()
            ):
                raise ValueError("Prediction type")
        hashes[state] = {k: bf.data_hash(v) for k, v in a.items()}
        v1[state] = {**earlier[state], "consistent": a.pop("earlier_consistent")}
        v2[state] = a
    if metadata(keys, hashes) != states:
        raise ValueError("Responses changed")
    return initial, v1, keys, v2, tissue


def filtered(model, keys, values):
    # Reapply the original duplicate control to the same 27 drugs.
    sens.reduce_all(model, keys, values)
    for state in STATES:
        values[state]["consistent"] = values[state]["decoded_consistent"]


def run(model, check):
    torch.set_num_threads(1)
    initial, tissue, earlier = dec.frozen()
    filtered(model, initial, earlier)
    panel, conf, hashes, stops = s.frozen(model)
    tok, net, profiles, genes = dec.engine(model, stops)
    pd.testing.assert_frame_equal(tissue, genes)
    keys = s.archived()
    if keys != ["blank1", "blank2", *panel.key]:
        raise ValueError("Different inputs")
    states = {}
    tables = []
    later = {}
    for state in STATES:
        base, ix = profiles[state]
        values = {}
        for seed in SEEDS:
            for path, meta in s.per_seed(
                state, seed, list(panel.key), conf, hashes, stops
            ):
                ids = f.load_batch(path, meta)
                for j, (x, k) in enumerate(zip(ids, meta["rows"], strict=True)):
                    if (seed, k) in values:
                        raise ValueError("Repeated molecule")
                    vec, info = dec.compare(x, stops, tok, base, net, ix)
                    clean = sens.remove_repeats(
                        dec.view(x, stops, tok, f.MAX), base, net, ix
                    )[1]
                    values[seed, k] = (*vec, clean)
                    tables.append(
                        dict(
                            state=state,
                            seed=seed,
                            key=k,
                            batch=path.name,
                            position=j,
                            **info,
                        )
                    )
        a = {
            name: np.stack(
                [values[seed, k][j] for seed in SEEDS for k in keys]
            ).reshape(len(SEEDS), len(keys), len(tissue))
            for j, name in enumerate(VIEWS)
        }
        later[state] = a
        data = {**a, "earlier_consistent": earlier[state]["consistent"]}
        dest = P / (state + ".npz")
        if check:
            with np.load(dest, allow_pickle=False) as saved:
                for name, x in data.items():
                    np.testing.assert_array_equal(saved[name], x)
        else:
            np.savez_compressed(dest, **data)
        states[state] = {k: bf.data_hash(v) for k, v in data.items()}
    matches = comparisons(initial, earlier, keys, later)
    publish(P / "responses.csv", pd.DataFrame(tables), check)
    publish(P / "repeats.csv", matches, check)
    publish(RECORD, metadata(keys, states), check)
    frozen()
    print(len(tables), "draws", len(matches), "repeat checks")
    print(
        matches[matches.draw.eq("mean")]
        .groupby(["state", "rule"])
        .agg(matches=("unique_match", "sum"), average=("centered", "mean"))
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if args.model:
        run(**vars(args))
    elif args.check:
        frozen()
    else:
        p.error("Provide the model directory or --check")
