"""Generate and archive signed CellGemma residuals from donor capillary pseudobulks."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from cellgemma import MODEL, PREAMBLE, REV, ranked
from cellgemma_memory import load_model
from score import signed_prefix


def run(snapshot, device, folder, selected=None):
    if Path(snapshot).name != REV:
        raise ValueError(f"Expected model snapshot {REV}")
    shift = pd.Series(
        json.loads(
            (Path(snapshot) / "decoders/tahoe/mean_delta_global.json").read_text()
        )
    )
    atlas = pd.read_csv(
        HERE / "capillary.csv.gz", index_col="gene", float_precision="round_trip"
    )
    atlas = atlas.loc[atlas.index.intersection(shift.index)]
    donors = pd.read_csv(HERE / "donors.csv").query("role == 'prompt'").donor
    drugs = json.loads((HERE / "panel.json").read_text())
    if selected and selected not in set(donors):
        raise ValueError(f"Unknown prompt donor {selected}")
    folder.mkdir(parents=True, exist_ok=True)
    model = None
    tok = AutoTokenizer.from_pretrained(snapshot, padding_side="left")
    stops = [tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>")]
    for di, donor in enumerate(donors):
        if selected and selected != donor:
            continue
        source = ranked(atlas[donor])
        mean = ranked((atlas[donor] + shift.loc[atlas.index]).clip(lower=0))
        for si, seed in enumerate((17, 43)):
            offset = (di * 2 + si) % len(drugs)
            rotated = drugs[offset:] + drugs[:offset]
            for idx in range(0, len(rotated), 4):
                batch = rotated[idx : idx + 4]
                names = [row["drug"] for row in batch]
                prompts = [
                    f"<bos><|turn>user\n{PREAMBLE}\n\nDrug name: {row['drug'].title()}\nDrug SMILES: {row['smiles']}\nConcentration: 1 uM\n\nSource: {source}\n\nMean Global prediction: {mean}\nTarget: <turn|>\n<|turn>model\n"
                    for row in batch
                ]
                config = {
                    "model": MODEL,
                    "revision": REV,
                    "precision": "nf4",
                    "donor": donor,
                    "seed": seed,
                    "drugs": names,
                    "temperature": 0.7,
                    "prompts_sha256": hashlib.sha256(
                        json.dumps(prompts).encode()
                    ).hexdigest(),
                }
                path = folder / f"{donor}-{seed}-{idx}.json"
                if path.exists():
                    assert json.loads(path.read_text())["config"] == config
                    continue
                if model is None:
                    model = load_model(str(snapshot), device)
                inputs = tok(
                    prompts, return_tensors="pt", padding=True, add_special_tokens=False
                ).to(device)
                for cap in (128, 256, 512):
                    torch.manual_seed(seed)
                    with torch.inference_mode():
                        generated = model.generate(
                            **inputs,
                            do_sample=True,
                            temperature=0.7,
                            max_new_tokens=cap,
                            eos_token_id=stops,
                            pad_token_id=tok.pad_token_id,
                        )
                    records = []
                    for name, sequence in zip(
                        names, generated[:, inputs.input_ids.shape[1] :], strict=True
                    ):
                        ids = sequence.tolist()
                        ended = any(i in stops for i in ids)
                        string = tok.decode(ids, skip_special_tokens=True)
                        records.append({"drug": name, "text": string, "ended": ended})
                    # Extending an explicitly ended sequence adds no new signed genes.
                    if all(
                        len(signed_prefix(r["text"], r["ended"])) == 32 or r["ended"]
                        for r in records
                    ):
                        break
                temp = path.with_suffix(".part")
                temp.write_text(
                    json.dumps(
                        {
                            "config": config,
                            "max_new_tokens": cap,
                            "predictions": records,
                        },
                        indent=2,
                    )
                    + "\n"
                )
                temp.replace(path)
                print(path.name, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--out", type=Path, default=HERE / "predictions")
    p.add_argument(
        "--donor",
        help="Generate one selected donor, preserving its original sampling slots",
    )
    args = p.parse_args()
    run(
        args.snapshot or snapshot_download(MODEL, revision=REV),
        args.device,
        args.out,
        args.donor,
    )
