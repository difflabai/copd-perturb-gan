"""Run the frozen CellGemma perturbation prompt for every structure and all three donors."""

import argparse
import gc
import hashlib
import json
from pathlib import Path

import pandas as pd
import torch
from cellgemma import MODEL, PREAMBLE, REV, ranked
from cellgemma_memory import load_model
from huggingface_hub import snapshot_download
from score import signed_prefix
from transformers import AutoTokenizer

ROOT = Path("results/expanded")
DONORS = ("Emp1", "Emp2", "Emp3")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def batches(panel, donor, stage):
    # Similar SMILES lengths limit padding, with a reproducible shuffle per donor within groups.
    groups = (
        [panel] if stage != "screen" else [g for _, g in panel.groupby("catalog_batch")]
    )
    idx = 0
    for group in groups:
        ordered = sorted(
            group.itertuples(),
            key=lambda r: (len(r.smiles) // 200, digest(f"{stage}/{donor}/{r.drug}")),
        )
        for start in range(0, len(ordered), 6):
            yield idx, ordered[start : start + 6]
            idx += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument(
        "--stage", choices=["screen", "repeat", "gate_repeat"], default="screen"
    )
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--batch-limit", type=int, default=6)
    parser.add_argument("--only-additions", action="store_true")
    args = parser.parse_args()
    assert 0 <= args.shard < args.shards and args.batch_limit > 0
    panel = pd.read_csv("data/expanded_compounds.csv")
    if args.stage != "screen":
        names = pd.read_csv(ROOT / f"{args.stage}_panel.csv").drug
        assert set(names).issubset(panel.drug)
        panel = panel[panel.drug.isin(names)]
    snapshot = snapshot_download(
        MODEL,
        revision=REV,
        allow_patterns=[
            "config.json",
            "tokenizer*.json",
            "generation_config.json",
            "model*.safetensors*",
            "decoders/tahoe/mean_delta_global.json",
        ],
    )
    with (Path(snapshot) / "decoders/tahoe/mean_delta_global.json").open() as f:
        mean_shift = pd.Series(json.load(f), dtype=float)
    atlas = pd.read_csv(
        "data/processed/atlas_logcp10k.tsv.gz", sep="\t", index_col="gene"
    )
    atlas = atlas.loc[atlas.index.intersection(mean_shift.index)]
    tok = AutoTokenizer.from_pretrained(snapshot, padding_side="left")
    stop_ids = [tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>")]
    folder = ROOT / args.stage
    folder.mkdir(parents=True, exist_ok=True)
    model = None

    def generate(rows, prompts, seed, cap=80):
        nonlocal model
        if model is None:
            model = load_model(snapshot, args.device)
        inp = tok(
            prompts, return_tensors="pt", padding=True, add_special_tokens=False
        ).to(args.device)
        torch.manual_seed(seed)
        with torch.inference_mode():
            gen = model.generate(
                **inp,
                do_sample=True,
                temperature=0.7,
                max_new_tokens=cap,
                eos_token_id=stop_ids,
                pad_token_id=tok.pad_token_id,
            )
        records = []
        for row, seq, prompt in zip(
            rows, gen[:, inp.input_ids.shape[1] :], prompts, strict=True
        ):
            ids = seq.tolist()
            string = tok.decode(ids, skip_special_tokens=True)
            ended = any(i in stop_ids for i in ids)
            if len(signed_prefix(string, ended)) < 32:
                if cap < 256:
                    return generate(rows, prompts, seed, cap * 2)
                raise ValueError("Insufficient response for " + row.drug)
            records.append(
                {
                    "drug": row.drug,
                    "text": string,
                    "ended": ended,
                    "seed": seed,
                    "prompt_sha256": digest(prompt),
                    "batch_drugs": [r.drug for r in rows],
                    "max_tokens": cap,
                }
            )
        return records

    def fit_batch(rows, prompts, seed):
        if len(rows) <= args.batch_limit:
            try:
                return generate(rows, prompts, seed)
            except torch.OutOfMemoryError:
                if len(rows) == 1:
                    raise
            gc.collect()
            torch.cuda.empty_cache()
        mid = len(rows) // 2
        return fit_batch(rows[:mid], prompts[:mid], seed) + fit_batch(
            rows[mid:], prompts[mid:], seed + 100000
        )

    for di, donor in enumerate(DONORS):
        source = ranked(atlas[donor])
        mean = ranked((atlas[donor] + mean_shift.loc[atlas.index]).clip(lower=0))
        for idx, rows in batches(panel, donor, args.stage):
            if args.only_additions and rows[0].catalog_batch == 0:
                continue
            if idx % args.shards != args.shard:
                continue
            path = folder / f"{donor}-{idx:04d}.json"
            prompts = [
                f"<bos><|turn>user\n{PREAMBLE}\n\nDrug name: {r.drug.title()}\nDrug SMILES: {r.smiles}\nConcentration: 1 uM\n\nSource: {source}\n\nMean Global prediction: {mean}\nTarget: <turn|>\n<|turn>model\n"
                for r in rows
            ]
            cfg = {
                "model": MODEL,
                "revision": REV,
                "precision": "nf4",
                "temperature": 0.7,
                "donor": donor,
                "stage": args.stage,
                "batch": idx,
                "prompts_sha256": digest(json.dumps(prompts)),
            }
            if path.exists():
                if json.loads(path.read_text())["config"] != cfg:
                    raise ValueError(f"Changed input for {path}")
                continue
            seed = (
                {"screen": 170000, "repeat": 430000, "gate_repeat": 570000}[args.stage]
                + di * 1000
                + idx
            )
            records = fit_batch(rows, prompts, seed)
            temp = path.with_suffix(".part")
            temp.write_text(
                json.dumps({"config": cfg, "predictions": records}, indent=2) + "\n"
            )
            temp.replace(path)
            print(path, flush=True)


if __name__ == "__main__":
    main()
