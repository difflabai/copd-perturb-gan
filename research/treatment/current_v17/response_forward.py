"""CellGemma drug and tissue vectors for the bronchial response prediction."""

import argparse
import hashlib
import json
import time
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

# Import Transformers before legacy image modules add a different kernels.py.
from transformers.integrations import hub_kernels as _hf_kernels  # noqa: F401

import response_inputs as data
from response_inputs import ROOT, cr, s

cf = cr.cf
SECTIONS = cr.cd.CONTEXTS
WIDTH = cf.WIDTH
INDEX = ROOT / "prompts.csv.gz"
MODEL = ROOT / "inference.json"


def inputs(snapshot, check):
    v = data.frozen()
    cf.cd.frozen()
    rows = []
    original = s.table(cr.cd.OUT / "prompts.csv.gz")
    for label, k, h, txt in cf.prompts(v, cr.cd.OUT, snapshot):
        if (
            k == "blank"
            and h
            != original[
                (original.state == label) & (original.key == "blank")
            ].prompt_hash.item()
        ):
            raise ValueError("Archived blank")
        rows.append({"state": label, "key": k, "prompt_hash": h})
    t = pd.DataFrame(rows)
    if (
        t.duplicated(["key", "state"]).any()
        or len(t) != 4 * (1 + len(v))
        or list(t.state.unique()) != list(SECTIONS)
    ):
        raise ValueError("Incomplete profiles")
    s.save(INDEX, t, check)
    return v, t


def implementation():
    return {
        k.name: s.stamp(k)
        for k in [
            s.HERE / "response_forward.py",
            s.HERE / "context_forward.py",
            ROOT / "inputs.json",
            INDEX,
            cr.cd.OUT / "inference.json",
            s.LUNG / "cell_state/encode.py",
            s.LUNG / "cell_state/study.py",
            s.LUNG / "generate.py",
        ]
    }


def audit(v, t, bits):
    if (
        bits.dtype != np.uint16
        or bits.shape != (len(t), 2, WIDTH)
        or len(t) != 4 * (1 + len(v))
    ):
        raise ValueError("Inference shape")
    archive = s.table(cr.cd.OUT / "prompts.csv.gz")
    with np.load(cr.cd.OUT / "embeddings.npz", allow_pickle=False) as cache:
        for name in SECTIONS:
            ix = t[t.state.eq(name)]
            if ix.key.tolist() != ["blank", *v.key]:
                raise ValueError("Changed key order")
            expected = archive[archive.state.eq(name) & archive.key.eq("blank")]
            if ix.prompt_hash.iloc[0] != expected.prompt_hash.item():
                raise ValueError("Unexpected blank")
            np.testing.assert_array_equal(
                bits[ix.index[0]], cache["states"][expected.index[0]]
            )
    h = t.prompt_hash.to_numpy(str)
    _, first, idx = np.unique(h, return_index=True, return_inverse=True)
    np.testing.assert_array_equal(bits[first[idx]], bits)
    raw = cf.unpack(bits)
    if not np.isfinite(raw).all() or (np.linalg.norm(raw, axis=-1) <= 0).any():
        raise ValueError("Invalid CellGemma response")
    prefix = raw[:, 0].reshape(4, -1, WIDTH).astype(float)
    prefix /= np.linalg.norm(prefix, axis=-1, keepdims=True)
    similarity = (prefix[:1] * prefix).sum(-1)
    if similarity.min() < 0.999:
        raise ValueError("Drug descriptor changed with cell profile")
    return {
        "bits": hashlib.sha256(bits.astype("<u2").tobytes()).hexdigest(),
        "profiles": len(SECTIONS),
        "rows": len(t),
        "unique": len(first),
        "prefix_min": float(similarity.min()),
        "prefix_exact": int(np.all(prefix[:1] == prefix, axis=(0, 2)).sum()),
    }


def stored():
    v = data.frozen()
    t = s.table(INDEX)
    rec = json.loads(MODEL.read_text())
    if rec["inputs"] != implementation() or rec["model"] != cf.expected():
        raise ValueError("Changed model")
    chunks = []
    for name in SECTIONS:
        with np.load(ROOT / (name + ".npz"), allow_pickle=False) as f:
            np.testing.assert_array_equal(
                f["index"], t[t.state.eq(name)].prompt_hash.to_numpy(str)
            )
            chunks.append(f["states"])
    bits = np.concatenate(chunks)
    if rec["checks"] != audit(v, t, bits):
        raise ValueError("Changed outputs")
    return v, t, bits


def cache_rows(model, folder, device, check):
    import study
    import torch
    from encode import emit, save_row
    from transformers import AutoModelForCausalLM

    v, t = inputs(model, True)
    if folder.resolve().is_relative_to(s.HERE.parents[2]):
        raise ValueError("Cache outside project required")
    folder.mkdir(exist_ok=True, parents=True)
    net = AutoModelForCausalLM.from_pretrained(
        model, device_map={"": device}, dtype=torch.bfloat16
    ).eval()
    env = {
        "revision": model.name,
        "torch": str(torch.__version__),
        "transformers": version("transformers"),
        "precision": "bfloat16",
        "attention": net.config._attn_implementation,
        "hardware": torch.cuda.get_device_name(device),
        "positions": ["pre_source", "last"],
        "batch": 1,
    }
    if env != cf.expected() or net.config.hidden_size != WIDTH:
        raise ValueError("Changed inference setup")
    file = folder / "inputs.json"
    req = {"model": env, "inputs": implementation()}
    if file.exists() and json.loads(file.read_text()) != req:
        raise ValueError("Changed request")
    file.write_text(json.dumps(req, sort_keys=True))
    previous, old = cf.frozen()
    start = time.monotonic()
    rows = []
    with torch.inference_mode(), patch.object(study, "snapshot", return_value=model):
        for i, (request, entry) in enumerate(
            zip(cf.prompts(v, cr.cd.OUT, model), t.itertuples(), strict=True)
        ):
            label, k, h, txt = request
            if (label, k, h) != (entry.state, entry.key, entry.prompt_hash):
                raise ValueError("Changed sequence")
            path = folder / (h + ".npy")
            if k == "blank" or not path.exists():
                val = emit(net.model, device, study.encoded({h: txt})[h])
                if (
                    val.shape != (2, WIDTH)
                    or val.dtype != np.uint16
                    or not np.isfinite(cf.unpack(val)).all()
                ):
                    raise ValueError("Malformed representation")
                if k == "blank":
                    b = previous[
                        previous.state.eq(label) & previous.key.eq("blank")
                    ].index[0]
                    np.testing.assert_array_equal(old[b], val)
                save_row(folder, h, val)
            rows.append(np.load(path, allow_pickle=False))
            if i % 100 == 0 or k == "blank":
                print(
                    i + 1, len(t), label, round(time.monotonic() - start, 1), flush=True
                )
    bits = np.stack(rows)
    rec = dict(**req, checks=audit(v, t, bits))
    if not check:
        for name in SECTIONS:
            a = t[t.state.eq(name)]
            with (ROOT / (name + ".npz")).open("wb") as f:
                np.savez_compressed(
                    f, index=a.prompt_hash.to_numpy(str), states=bits[a.index]
                )
    s.save(MODEL, rec, check)
    _, _, source = stored()
    np.testing.assert_array_equal(source, bits)
    print(rec["checks"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.prepare:
        print(len(inputs(a.snapshot, a.check)[1]), "inputs")
    elif a.cache:
        cache_rows(a.snapshot, a.cache, a.device, a.check)
    elif a.check:
        inputs(a.snapshot, True)
        print(stored()[2].shape)
    else:
        p.error("Specify --prepare, --cache or --check")
