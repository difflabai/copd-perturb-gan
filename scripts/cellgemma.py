"""Generate fixed-length residual gene prefixes using Google's drug-perturbation prompt."""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd
import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

MODEL = "google/cellgemma-e4b"
REV = "6212145e0131d3744171739ea5232afc6aaa7c76"
PREAMBLE = (
    "Examine how the single-cell sample, captured in 'Source:', responds "
    "transcriptionally to the perturbation under the stated experimental "
    "conditions. You are given the dataset-wide average prediction in 'Mean "
    "Global prediction:' and you need to predict the residual from that mean "
    "to the true final expression."
)
MAX_TOKENS = 192


def ranked(series):
    return " ".join(
        series[series > 0].sort_values(ascending=False, kind="stable").index[:1000]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument(
        "--nf4", action="store_true", help="Quantize linear layers for a smaller GPU"
    )
    parser.add_argument("--batch-size", default=4, type=int)
    parser.add_argument("--out", type=Path, default=Path("results/cellgemma"))
    parser.add_argument("--panel", type=Path, default=Path("data/compounds.csv"))
    parser.add_argument(
        "--rotate-positions",
        action="store_true",
        help="Cycle compounds through the sampling slots across donors and seeds",
    )
    args = parser.parse_args()
    snapshot = snapshot_download(
        MODEL,
        revision=REV,
        allow_patterns=[
            "config.json",
            "tokenizer.json",
            "tokenizer_config.json",
            "generation_config.json",
            "model.safetensors.index.json",
            "model-*.safetensors",
            "decoders/tahoe/mean_delta_global.json",
        ],
    )
    mean_path = Path(snapshot) / "decoders/tahoe/mean_delta_global.json"
    with mean_path.open() as f:
        mean_shift = pd.Series(json.load(f), dtype=float)
    atlas = pd.read_csv(
        "data/processed/atlas_logcp10k.tsv.gz", sep="\t", index_col="gene"
    )
    atlas = atlas.loc[atlas.index.intersection(mean_shift.index)]
    panel = pd.read_csv(args.panel)
    if panel.empty or not panel.drug.is_unique or panel.smiles.isna().any():
        raise ValueError(
            "Expected a nonempty panel with unique drugs and complete structures"
        )
    donors = (
        pd.read_csv("results/atlas_donors.csv")
        .query('disease == "pulmonary emphysema"')
        .donor
    )
    tok = AutoTokenizer.from_pretrained(snapshot, padding_side="left")
    kw = {}
    if args.nf4:
        kw["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
    model = AutoModelForCausalLM.from_pretrained(
        snapshot, device_map={"": args.device}, dtype=torch.bfloat16, **kw
    ).eval()
    args.out.mkdir(parents=True, exist_ok=True)
    eot = tok.convert_tokens_to_ids("<turn|>")
    for donor_idx, donor in enumerate(donors):
        source = ranked(atlas[donor])
        mean = ranked((atlas[donor] + mean_shift.loc[atlas.index]).clip(lower=0))
        for seed_idx, seed in enumerate((17, 43)):
            offset = (
                (donor_idx * 2 + seed_idx) % len(panel) if args.rotate_positions else 0
            )
            drugs = pd.concat([panel.iloc[offset:], panel.iloc[:offset]])
            for start in range(0, len(drugs), args.batch_size):
                batch = drugs.iloc[start : start + args.batch_size]
                prompts = [
                    f"<bos><|turn>user\n{PREAMBLE}\n\nDrug name: {row.drug.title()}\nDrug SMILES: {row.smiles}\nConcentration: 1 uM\n\n"
                    f"Source: {source}\n\nMean Global prediction: {mean}\nTarget: <turn|>\n<|turn>model\n"
                    for row in batch.itertuples()
                ]
                config = {
                    "model": MODEL,
                    "revision": REV,
                    "donor": donor,
                    "seed": seed,
                    "precision": "nf4" if args.nf4 else "bf16",
                    "max_tokens": MAX_TOKENS,
                    "temperature": 0.7,
                    "names": batch.drug.tolist(),
                    "prompts_sha256": hashlib.sha256(
                        json.dumps(prompts).encode()
                    ).hexdigest(),
                }
                path = args.out / f"{donor}-{seed}-{start}.json"
                if path.exists():
                    if json.loads(path.read_text())["config"] != config:
                        raise ValueError(
                            f"Incompatible existing prediction batch {path}"
                        )
                    continue
                inputs = tok(
                    prompts, return_tensors="pt", padding=True, add_special_tokens=False
                ).to(args.device)
                # Identical seed per matched batch; donor- and seed-level repeats are reported separately.
                torch.manual_seed(seed)
                with torch.inference_mode():
                    generated = model.generate(
                        **inputs,
                        do_sample=True,
                        temperature=0.7,
                        max_new_tokens=MAX_TOKENS,
                        eos_token_id=[tok.eos_token_id, eot],
                        pad_token_id=tok.pad_token_id,
                    )
                records = []
                for drug, sequence in zip(
                    batch.drug, generated[:, inputs.input_ids.shape[1] :], strict=True
                ):
                    ids = sequence.cpu().tolist()
                    ended = any(t in (tok.eos_token_id, eot) for t in ids)
                    records.append(
                        {
                            "drug": drug,
                            "text": tok.decode(ids, skip_special_tokens=True),
                            "ended": ended,
                        }
                    )
                path.with_suffix(".part").write_text(
                    json.dumps({"config": config, "predictions": records}, indent=2)
                    + "\n"
                )
                path.with_suffix(".part").replace(path)
                print(path, flush=True)


if __name__ == "__main__":
    main()
