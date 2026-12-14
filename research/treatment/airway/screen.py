"""Generate the masked ENZO panel without access to any growth scores."""

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import generate

BLOCKS = 15
DOSES = ("0.5", "5")


def registry():
    rows = pd.read_csv(HERE / "registry.csv")
    active = rows.loc[rows.status.eq("eligible")].copy()
    assert len(rows) == 159 and len(active) == 115
    assert active.inchikey.str[:14].is_unique and active.name.is_unique
    return active


def batches(folder, model_dir):
    panel = [
        {"name": drug.name, "smiles": drug.smiles, "um": dose}
        for drug in registry().itertuples()
        for dose in DOSES
    ]
    for rep, seed in enumerate(generate.SEEDS):
        # Vary batch membership across repeats. Use a distinct random stream per block.
        def order(row, seed=seed):
            return hashlib.sha256(f"{seed}/{row['name']}/{row['um']}".encode()).digest()

        ordered = sorted(panel, key=order)
        for block in range(BLOCKS):
            sub = ordered[block::BLOCKS]
            assert 15 <= len(sub) <= 16
            streams = (1000 * (block + 1) + seed,)
            for filename, cfg, prompts, baseline in generate.batches(
                folder, model_dir, sub, streams
            ):
                cfg.update(block=block, repeat=rep)
                yield filename, cfg, prompts, baseline


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    args = parser.parse_args()
    assert 0 <= args.shard < args.shards

    def selected(folder, model_dir):
        for i, b in enumerate(batches(folder, model_dir)):
            if i % args.shards == args.shard:
                yield b

    generate.run([HERE], args.device, selected)
