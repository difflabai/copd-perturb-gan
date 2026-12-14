"""CellGemma E4B forward passes. Cache complete rows, then package raw bfloat16 bits."""

import argparse
import hashlib
import json
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModelForCausalLM

from study import REVISION, all_prompts, encoded, snapshot, treatments, write_or_check

WIDTH = 2560


def unpack(bits):
    assert bits.dtype == np.uint16
    return (bits.astype(np.uint32) << 16).view(np.float32)


def compare(a, b):
    x, y = a.astype(float), b.astype(float)
    return float((x @ y) / (np.linalg.norm(x) * np.linalg.norm(y)))


def inputs(d, root):
    t, prompts = all_prompts(d, root)
    tokens = encoded(prompts)
    cache = pd.read_csv(root / "tokenization.csv")
    assert len(tokens) == len(cache) == cache.prompt_hash.nunique()
    for rec in cache.itertuples():
        x, pos = tokens[rec.prompt_hash]
        assert len(x) == rec.tokens and pos == rec.pre_source_index
        assert hashlib.sha256(x.astype("<i8").tobytes()).hexdigest() == rec.token_sha
    return t, tokens


def audit(t, bits):
    assert bits.dtype == np.uint16 and bits.shape == (len(t), 2, WIDTH)
    z = unpack(bits)
    assert np.isfinite(z).all() and (np.linalg.norm(z, axis=2) > 0).all()
    checks = []
    for key, u in t.groupby("prefix_hash"):
        x = z[u.index, 0]
        assert len(x) == 4
        checks.append(
            {
                "prefix_hash": key,
                "exact": np.array_equal(x, np.broadcast_to(x[0], x.shape)),
                "minimum_cosine": min(compare(x[0], x[j]) for j in [1, 2, 3]),
            }
        )
    a = pd.DataFrame(checks)
    assert a.minimum_cosine.min() > 0.999
    print(
        "prefix check",
        len(a),
        "exact",
        a.exact.sum(),
        "minimum",
        a.minimum_cosine.min(),
        flush=True,
    )
    return a


def package(root, t, bits, manifest, write):
    path = root / "representations.npz"
    index = t.prompt_hash.to_numpy(dtype=str)
    if write:
        np.savez_compressed(path, index=index, states=bits)
    with np.load(path, allow_pickle=False) as snap:
        np.testing.assert_array_equal(snap["index"], index)
        np.testing.assert_array_equal(snap["states"], bits)
    meta = manifest | {
        "records": len(index),
        "prompts": hashlib.sha256("".join(index).encode()).hexdigest(),
        "bfloat16_sha256": hashlib.sha256(bits.astype("<u2").tobytes()).hexdigest(),
    }
    out = root / "run.json"
    if write:
        out.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    else:
        archived = json.loads(out.read_text())
        for k in ("revision", "records", "prompts", "bfloat16_sha256"):
            assert meta[k] == archived[k]
    write_or_check(root / "prefix.csv", audit(t, bits), write)


@torch.inference_mode()
def emit(core, device, record):
    x, i = record
    seq = torch.as_tensor(x[None, :], device=device)
    y = core(input_ids=seq, use_cache=False, return_dict=True).last_hidden_state
    assert y.dtype == torch.bfloat16 and y.shape == (1, len(x), WIDTH)
    return (
        y[0, [i, -1]]
        .contiguous()
        .view(torch.int16)
        .cpu()
        .numpy()
        .view(np.uint16)
        .copy()
    )


def save_row(cache, name, value):
    file = cache / (name + ".npy")
    tmp = file.with_suffix(".new")
    with tmp.open("wb") as h:
        np.save(h, value, allow_pickle=False)
    tmp.replace(file)


def run(args):
    torch.set_num_threads(1)
    if args.check:
        for d, r in treatments().items():
            if args.project and d != args.project:
                continue
            t, _ = all_prompts(d, r)
            with np.load(r / "representations.npz") as h:
                package(r, t, h["states"], {"revision": REVISION}, False)
        return
    if not args.smoke and args.cache is None:
        raise ValueError("Specify a local cache")
    assert torch.cuda.is_available() and args.device.startswith("cuda")
    device = args.device
    net = AutoModelForCausalLM.from_pretrained(
        snapshot(), device_map={"": device}, dtype=torch.bfloat16
    ).eval()
    assert net.config.hidden_size == WIDTH
    manifest = {
        "revision": REVISION,
        "transformers": version("transformers"),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "attention": net.config._attn_implementation,
        "precision": "bfloat16",
        "gpu": torch.cuda.get_device_name(device),
        "batch_size": 1,
        "positions": ["pre_source", "last"],
    }
    print(manifest, flush=True)
    for d, r in treatments().items():
        if args.project and args.project != d:
            continue
        table, tokens = inputs(d, r)
        t0 = time.monotonic()
        if args.smoke:
            # Cover the longest sequence, all states, the blank and a byte-exact replay.
            longest = max(tokens, key=lambda h: len(tokens[h][0]))
            prefix = table.loc[table.prompt_hash.eq(longest), "prefix_hash"].item()
            t = table[table.prefix_hash.eq(prefix) | table.key.eq("blank")].reset_index(
                drop=True
            )
            bits = np.stack([emit(net.model, device, tokens[k]) for k in t.prompt_hash])
            np.testing.assert_array_equal(
                bits[0], emit(net.model, device, tokens[t.prompt_hash[0]])
            )
            audit(t, bits)
            print(
                "smoke",
                d,
                len(t) + 1,
                round(time.monotonic() - t0, 2),
                "seconds, peak MiB",
                round(torch.cuda.max_memory_allocated(device) / 2**20),
                flush=True,
            )
            continue
        cache = args.cache / d
        cache.mkdir(parents=True, exist_ok=True)
        stamp = cache / "manifest.json"
        payload = json.dumps(manifest, sort_keys=True)
        if stamp.exists():
            if stamp.read_text() != payload:
                raise ValueError("Cache used with different environment")
        else:
            stamp.write_text(payload)
        values = []
        for n, k in enumerate(table.prompt_hash, 1):
            file = cache / (k + ".npy")
            if file.exists():
                bits = np.load(file, allow_pickle=False)
            else:
                bits = emit(net.model, device, tokens[k])
                save_row(cache, k, bits)
            assert bits.shape == (2, WIDTH) and np.isfinite(unpack(bits)).all()
            if n in (1, len(table)) or n % 100 == 0:
                np.testing.assert_array_equal(bits, emit(net.model, device, tokens[k]))
            values.append(bits)
            if n in (1, 5, 10, len(table)) or n % 50 == 0:
                print(
                    d,
                    n,
                    len(table),
                    round(time.monotonic() - t0, 1),
                    "s",
                    round(torch.cuda.max_memory_allocated(device) / 2**20),
                    "MiB",
                    flush=True,
                )
        package(r, table, np.stack(values), manifest, args.write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--project", choices=["osteo", "copd", "alz"])
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--smoke", action="store_true")
    run(p.parse_args())
