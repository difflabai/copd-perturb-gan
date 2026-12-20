"""Run CellGemma with one fixed source per cell type and contrast. No treated counts."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

# Load the installed kernels package before legacy chemistry paths are added.
from transformers.integrations import hub_kernels as _hf_kernels  # noqa: F401

import control_inputs as c
from control_inputs import HERE, P, mf, save, stamp


def inputs():
    return {
        "lock": stamp(P / "lock.json"),
        "amendment": stamp(HERE / "CONTROL_NUMERICS.md"),
        "code": stamp(HERE / "control_forward.py"),
    }


def archive(t, g, idx, stats, v, env, check):
    if (
        v.shape != (len(idx), 2, len(g))
        or len(idx) != len(stats)
        or not np.isfinite(v).all()
    ):
        raise ValueError("Lost scores")
    pd.testing.assert_frame_equal(idx, stats[idx.columns], check_exact=True)
    if [mf.raw_array(k) for k in v] != stats.vector.tolist() or not stats.groupby(
        "prompt_hash"
    ).vector.nunique().eq(1).all():
        raise ValueError("Different predictions")
    lengths = np.linalg.norm(v.astype(float), axis=2)
    dot = np.einsum("ij,ij->i", v[:, 0].astype(float), v[:, 1].astype(float))
    if (
        not (lengths > 0).all()
        or not np.isfinite(stats[["covered", "stop", "cached_mass", "cosine"]])
        .all()
        .all()
    ):
        raise ValueError("Invalid probabilities")
    np.testing.assert_allclose(
        dot / np.prod(lengths, axis=1), stats.cosine, atol=1e-8, rtol=0
    )
    np.testing.assert_array_equal(
        (stats.cosine < 0.97) | ((stats.covered - stats.cached_mass).abs() > 0.01),
        stats.mismatch,
    )
    path = P / "values.npz"
    save("calls.csv", stats, check)
    if not check:
        np.savez_compressed(
            path,
            values=v,
            genes=g.gene.to_numpy().astype(str),
            hashes=idx.prompt_hash.to_numpy().astype(str),
        )
    meta = {
        "inputs": inputs(),
        "environment": env,
        "stats": stamp(P / "calls.csv"),
        "signs": mf.raw_array(v),
        "archive": stamp(path),
    }
    save("predictions.json", meta, check)


def predictions():
    t, g, idx, _ = c.locked()
    meta = json.loads((P / "predictions.json").read_text())
    if meta["inputs"] != inputs():
        raise ValueError("Stale response lock")
    stats = pd.read_csv(
        P / "calls.csv", float_precision="round_trip", keep_default_na=True
    )
    with np.load(P / "values.npz", allow_pickle=False) as f:
        np.testing.assert_array_equal(g.gene, f["genes"])
        np.testing.assert_array_equal(idx.prompt_hash, f["hashes"])
        v = f["values"]
    archive(t, g, idx, stats, v, meta["environment"], True)
    return t, g, idx, v.astype(float)


def both(net, tok, s, vocab, device):
    tokens = tok(s, add_special_tokens=False, return_tensors="pt").to(device)
    out = net(**tokens, use_cache=True, logits_to_keep=1)
    initial = out.logits[0, -1]
    signs = torch.tensor(vocab[1], device=device)[:, None]
    past = out.cache
    past.batch_repeat_interleave(len(signs))
    quick = net(input_ids=signs, cache=past, use_cache=True, logits_to_keep=1).logits[
        :, -1
    ]
    cached, q = mf.paths(initial, quick, *vocab)
    del past, out, quick
    sequence = torch.cat([tokens.input_ids.expand(len(signs), -1), signs], dim=1)
    raw = net(input_ids=sequence, use_cache=False, logits_to_keep=1).logits[:, -1]
    v, info = mf.paths(initial, raw, *vocab)
    a, b = v.astype(float), cached.astype(float)
    cos = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
    info.update(
        tokens=tokens.input_ids.shape[1],
        cached_mass=q["covered"],
        cosine=cos,
        mismatch=bool(cos < 0.97 or abs(q["covered"] - info["covered"]) > 0.01),
    )
    return np.stack([v, cached]), info


@torch.inference_mode()
def run(model, cache, device, check):
    t, g, idx, s = c.locked()
    if model.name != mf.g.SNAPSHOT:
        raise ValueError("Model changed")
    if cache is None:
        if not check:
            raise ValueError("Supply a new external cache")
        predictions()
        print(len(idx), "registered scores")
        return
    tok, net, env = mf.load(model, device)
    vocab = mf.sign_vocab(tok, g.gene, s[0])
    np.testing.assert_array_equal(vocab[0], g.token.to_numpy())
    mf.initialize(cache, {"environment": env, "inputs": inputs()})
    stats = []
    values = []
    for i, r in idx.iterrows():
        path = cache / (r.prompt_hash + ".npz")
        if not path.exists():
            x, info = both(net, tok, s[i], vocab, device)
            tmp = path.with_suffix(".partial")
            with tmp.open("wb") as h:
                np.savez(h, x=x, info=json.dumps(info), digest=r.prompt_hash)
            tmp.replace(path)
        with np.load(path, allow_pickle=False) as f:
            x = f["x"]
            info = json.loads(str(f["info"]))
            if str(f["digest"]) != r.prompt_hash or "cached_mass" not in info:
                raise ValueError("Bad cache")
        stats.append({**r.to_dict(), **info, "vector": mf.raw_array(x)})
        values.append(x)
        if (i + 1) % 32 == 0:
            print(i + 1, len(s), flush=True)
    archive(t, g, idx, pd.DataFrame(stats), np.stack(values), env, check)
    predictions()
    print(len(s), len(g), len(set(idx.prompt_hash)), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
