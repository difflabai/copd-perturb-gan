"""Freeze shared-dose response vectors before joining any quercetin treatment data."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from rdkit import Chem

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate import batches, run, snapshot
from score import decode, decoder, identify

PANEL = json.loads((HERE / "panel.json").read_text())
NAMES = [row["name"] for row in PANEL]
assert len(NAMES) == len(set(NAMES)) == 8 and all(row["um"] == "1" for row in PANEL)


def extended(folder, sd):
    assert folder == HERE / "extended"
    yield from batches(HERE, sd, cap=8192)


@torch.inference_mode()
def predict(large):
    torch.set_num_threads(1)
    for row in PANEL:
        assert Chem.MolToInchiKey(Chem.MolFromSmiles(row["smiles"])) == row["inchikey"]
    folder = HERE / "extended" if large else HERE
    cap = 8192 if large else 320
    sd = snapshot()
    net = decoder(sd)
    paths = set()
    vectors = {}
    info = []
    genes = None
    for file, cfg, _, baseline in batches(HERE, sd, cap=cap):
        if genes is None:
            genes = baseline.index
        assert genes.equals(baseline.index)
        path = folder / "draws" / file
        paths.add(path)
        draw = json.loads(path.read_text())
        assert draw["config"] == cfg
        original = json.loads((HERE / "draws" / file).read_text())
        assert original["config"] == {**cfg, "cap": 320}
        profile, seed = cfg["profile"], cfg["seed"]
        raw = {}
        for key, row, start in zip(
            cfg["keys"], draw["rows"], original["rows"], strict=True
        ):
            assert row["truncated"] == (row["tokens"] == cap)
            raw[key], n, k = decode(row, baseline, net)
            tokens = row["text"].split()
            if row["truncated"] and tokens and not row["text"][-1].isspace():
                tokens.pop()
            plus = sum(w.startswith("+") and w[1:].upper() in genes for w in tokens)
            info.append(
                {
                    "profile": profile,
                    "seed": seed,
                    "exposure": key,
                    "tokens": row["tokens"],
                    "capped": row["truncated"],
                    "same_prefix": row["text"].startswith(start["text"].rstrip("�")),
                    "recognized": n,
                    "up": plus,
                    "down": n - plus,
                    "distinct": k,
                }
            )
        offset = (raw.pop("blank1") + raw.pop("blank2")) / 2
        assert len(raw) == 8 and seed not in vectors.setdefault(profile, {})
        vectors[profile][seed] = {k: v - offset for k, v in raw.items()}
    assert len(paths) == 12 and paths == set((folder / "draws").glob("*.json"))
    assert len(info) == 120 and len(vectors) == 4
    avg = {}
    for profile, by_seed in vectors.items():
        for name in NAMES:
            avg[profile + "_" + name] = np.mean(
                [d[name + "@1"] for d in by_seed.values()], axis=0
            )
    frame = pd.DataFrame(avg, index=genes).rename_axis("gene").reset_index()
    assert frame.gene.is_unique and frame.shape[1] == 33
    return {
        "predicted": frame,
        "coverage": pd.DataFrame(info),
        "retrieval": identify(vectors),
    }


def save(outputs, write, large=False):
    folder = HERE / "extended" if large else HERE
    for name, df in outputs.items():
        path = folder / (name + (".csv.gz" if name == "predicted" else ".csv"))
        if write:
            options = {"method": "gzip", "mtime": 0} if path.suffix == ".gz" else None
            df.to_csv(path, index=False, float_format="%.12g", compression=options)
        else:
            pd.testing.assert_frame_equal(
                df, pd.read_csv(path), rtol=1e-7, atol=1e-9, check_dtype=False
            )
        print(name, len(df))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--long", action="store_true")
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if args.generate:
        if args.long:
            (HERE / "extended").mkdir(exist_ok=True)
            run([HERE / "extended"], args.device, extended)
        else:
            run([HERE], args.device)
    save(predict(args.long), args.write, args.long)
