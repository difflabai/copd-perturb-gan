"""Run the three frozen ParticleGAN and measured states through CellGemma E4B."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from registry import PROJECTS, save, therapy
from trial_rank import SLOTS, SMALL, STATES, freeze, model_tables, order

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate import REVISION, SEEDS, batches, run
from score import decode, decoder

CAP = 1024


def grid(folder, model):
    yield from batches(folder, model, cap=CAP)


def cosine(v, w):
    if not np.isfinite(v).all() or not np.isfinite(w).all():
        raise ValueError("Non-finite vector")
    scale = np.linalg.norm(v) * np.linalg.norm(w)
    if np.linalg.norm(w) == 0:
        raise ValueError("Missing target")
    return 0.0 if scale == 0 else float(v @ w / scale)


def panels(s, model, write=False):
    if model.name != REVISION:
        raise ValueError("Wrong Google model")
    base = therapy(s)
    meta = []
    rows = list(grid(base, model))
    panel = json.loads((base / "panel.json").read_text())
    keys = {r["name"] + "@" + r["um"]: r["key"] for r in panel}
    for file, cfg, prompts, _ in rows:
        if (
            set(cfg["keys"]) != set(keys) | {"blank1", "blank2"}
            or len(prompts) != 2 + SMALL[s]
            or cfg["cap"] != CAP
        ):
            raise ValueError("Prompt set")
        meta.append(
            {
                "file": file,
                "profile": cfg["profile"],
                "seed": cfg["seed"],
                "rows": len(prompts),
                "sha256": cfg["prompt_sha256"],
            }
        )
    if {(r["profile"], r["seed"]) for r in meta} != {
        (k, n) for k in STATES for n in SEEDS
    } or len(meta) != 9:
        raise ValueError("Factorial")
    save(base / "batches.csv", pd.DataFrame(meta), write)
    print(s, "batches", len(rows), "decodes", sum(x["rows"] for x in meta))
    return rows, keys


@torch.inference_mode()
def assess(s, model, net, write=False):
    base = therapy(s)
    output = base / "draws"
    axes, _ = model_tables(s)
    t = pd.read_csv(
        base / "targets.csv", float_precision="round_trip", keep_default_na=False
    )
    freeze(s, t, 0, False)
    groups, keys = panels(s, model)
    if {x[0] for x in groups} != {p.name for p in output.glob("*.json")}:
        raise ValueError("Missing or extra draws")
    checks = []
    for file, cfg, _, baseline in groups:
        j = json.loads((output / file).read_text())
        if cfg != j["config"]:
            raise ValueError("Batch mismatch")
        k = cfg["profile"]
        w = -axes[k].reindex(baseline.index).fillna(0).to_numpy()
        decoded = {}
        for key, row in zip(cfg["keys"], j["rows"], strict=True):
            v, num, n = decode(row, baseline, net)
            if (
                not n
                or not 0 < row["tokens"] <= CAP
                or row["truncated"] != (row["tokens"] == CAP)
            ):
                raise ValueError("Invalid decode")
            decoded[key] = v, num, n, row
        blank = (decoded["blank1"][0] + decoded["blank2"][0]) / 2
        for key, (v, num, n, row) in decoded.items():
            checks.append(
                {
                    "state": k,
                    "seed": cfg["seed"],
                    "parent": keys.get(key, key),
                    "mentions": num,
                    "unique": n,
                    "tokens": row["tokens"],
                    "capped": row["truncated"],
                    "residual_norm": np.linalg.norm(v - blank),
                    "cosine": cosine(v - blank, w),
                }
            )
    check = pd.DataFrame(checks)
    save(base / "rna.csv", check, write)
    u = check[check.parent.isin(t.parent)].copy()
    if len(u) != 9 * SMALL[s] or u.duplicated(["parent", "state", "seed"]).any():
        raise ValueError("Wrong coverage")
    scores = u.groupby(["parent", "state"]).cosine.mean().unstack().add_prefix("cell_")
    d = t.merge(
        scores, left_on="parent", right_index=True, how="inner", validate="one_to_one"
    )
    if len(d) != SMALL[s]:
        raise ValueError("Drugs lost")
    freeze(s, d, 1, write)
    print(
        s,
        "capped",
        check.capped.sum(),
        "/",
        len(check),
        "primary",
        d.set_index("parent").loc[order(d, "cell_separate", SLOTS[s])].name.to_list(),
    )
    print(
        "Blank disagreement",
        check.loc[check.parent.eq("blank1"), "residual_norm"].median(),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--device", default="cuda:1")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    model = Path(os.environ["GEMMA"])
    torch.set_num_threads(1)
    for s in PROJECTS:
        panels(s, model, write=a.write and a.plan)
    if not a.plan:
        if a.generate:
            if not a.write:
                ap.error("Need --write to save inference")
            run([therapy(s) for s in PROJECTS], a.device, generate_batches=grid)
        net = decoder(model)
        for s in PROJECTS:
            assess(s, model, net, a.write)
