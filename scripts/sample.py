"""Sample standardized cell-expression PC coordinates from a retained AT2 network."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from train import ARMS, SEEDS, create, run_folder, set_condition, unpack_checkpoint


def sample(path, seed, count, draw_seed, group):
    arm, state = unpack_checkpoint(
        torch.load(path, map_location="cpu", weights_only=True)
    )
    trainer, nets = create(
        int(seed),
        total_steps=state["recipe"]["total_steps"],
        max_steps=state.get("max_steps"),
        native_condition=arm != "legacy",
    )
    trainer.load_state_dict(state)
    set_condition(nets, group)
    with torch.inference_mode():
        return trainer.sample(
            count,
            generator=torch.Generator().manual_seed(int(draw_seed)),
            output_noise=False,
        ).numpy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, default=0, choices=(0, 1, 2))
    parser.add_argument("--seed", type=int, choices=(*SEEDS, 22, 251))
    parser.add_argument("--condition", choices=("copd", "control"), required=True)
    parser.add_argument("--count", type=int, default=32)
    parser.add_argument("--draw-seed", type=int, default=2026)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--pilot", action="store_true", help="Use the original 300-update checkpoint"
    )
    group.add_argument("--arm", choices=("unified_v17", *ARMS))
    parser.add_argument("--variant", choices=("primary", "challenger"))
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    use_legacy = (
        args.pilot or args.arm in ARMS or (args.arm is None and args.seed in SEEDS)
    )
    if use_legacy:
        seed = args.seed if args.seed is not None else SEEDS[0]
        if seed not in SEEDS or args.variant:
            parser.error(
                "Historical checkpoints use seeds 11, 23 or 37 and have no v17 variant"
            )
        if args.pilot:
            path = Path(f"models/at2/fold{args.fold}-seed{seed}.pt")
        else:
            folder = run_folder(args.arm or "native_all")
            selected = json.loads(
                (Path("results") / folder / "selection.json").read_text()
            )["selected"][str(args.fold)]
            path = (
                Path("models")
                / folder
                / f"outer{args.fold}-seed{seed}-step{selected}.pt"
            )
        output = sample(
            path, seed, args.count, args.draw_seed, int(args.condition == "copd")
        )
    else:
        from at2_v17 import draws, restore, specification

        spec = specification()
        seed = args.seed if args.seed is not None else spec["seeds"][0]
        if seed not in spec["seeds"]:
            parser.error("Unified v17 checkpoints use seeds 22 or 251")
        torch.set_num_threads(1)
        model = restore(args.fold, args.variant or "primary", seed)
        output = draws(
            model, spec, int(args.condition == "copd"), args.count, args.draw_seed
        )
    np.savetxt(
        sys.stdout,
        output,
        delimiter=",",
        fmt="%.8g",
        comments="",
        header=",".join(f"PC{i + 1}" for i in range(8)),
    )


if __name__ == "__main__":
    main()
