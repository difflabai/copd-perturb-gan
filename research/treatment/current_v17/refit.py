"""Re-fit the historical lung comparator on ParticleGAN 0.18.0 without using its weights."""

import argparse
import hashlib
import io
import subprocess
from pathlib import Path

import numpy as np
import torch

from v17 import DIM, HERE, SEEDS, SPEC_HASH, STEPS, VERSION, Conditional, fit, paired

ORIGINAL = "895ff4ac83d053ccffdc77631636ea4b33a08daf"
PROJECT = HERE.parents[2]


def replay_control(state, seed, signature):
    """Ensure the comparison uses a freshly rebuilt unlabeled fit for the same fold."""
    for key, expected in (
        ("native", False),
        ("release", VERSION),
        ("seed", seed),
        ("space_sha256", signature),
        ("formulation_sha256", SPEC_HASH),
    ):
        if state[key].item() != expected:
            raise ValueError("Control metadata " + key)
    if tuple(state["steps"]) != STEPS:
        raise ValueError("Control steps")
    net = Conditional(16, DIM)
    net.net.load_state_dict(
        {k: torch.from_numpy(state["generator.net." + k]) for k in net.net.state_dict()}
    )
    z = torch.from_numpy(state["prior.base.z"])
    y = paired(net.eval(), z)
    np.testing.assert_allclose(y, state[f"support_{STEPS[-1]}"], rtol=1e-6, atol=1e-6)
    return net, z


def train(space, seed):
    # Deliberately reproduce the earlier missing-label control. The labeled model
    # remains in fit/ and is tested on the same donors and minibatches.
    result = fit(space, seed, native=False)
    assert not result["native"].item() and result["release"].item() == VERSION
    h = hashlib.sha256()
    idx = np.isin(space.donor, space.train)
    for arr in (space.coord[idx], space.labels[idx], space.donor[idx]):
        h.update(np.ascontiguousarray(arr).tobytes())
    data = {
        "native": result["native"],
        "release": result["release"],
        "seed": result["seed"],
        "steps": result["steps"],
        "training": space.train,
        "training_sha256": np.array(h.hexdigest()),
        "space_sha256": result["training_sha256"],
        "formulation_sha256": np.array(SPEC_HASH),
        "prior.base.z": result["centers"],
        **{"generator." + k: v for k, v in result.items() if k.startswith("net.")},
        **{f"support_{step}": result[f"support_{step}"] for step in STEPS},
    }
    return data


def compare(data, name):
    # Historical weights are loaded only after training and only for the comparison.
    ref = ORIGINAL + ":research/treatment/weights/" + name
    raw = subprocess.check_output(["git", "show", ref], cwd=PROJECT)
    with np.load(io.BytesIO(raw), allow_pickle=False) as old:
        keys = ["training", "training_sha256", "formulation_sha256", "prior.base.z"]
        keys.extend(k for k in data if k.startswith("generator.net."))
        if len(keys) != 10:
            raise ValueError("Missing historical tensors")
        for k in keys:
            np.testing.assert_array_equal(old[k], data[k], err_msg=name + " " + k)
    print(
        name,
        "training and all generator parameters and particles identical",
        flush=True,
    )


if __name__ == "__main__":
    from inputs import spaces

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--output", type=Path, help="Write fresh fits to a separate directory"
    )
    parser.add_argument(
        "--compare-original",
        action="store_true",
        help="Require the archived commit in local Git",
    )
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.output:
        if args.output.resolve() == (HERE.parent / "weights").resolve():
            parser.error("Use a separate output directory before replacing any fits")
        args.output.mkdir(parents=True, exist_ok=True)
    for part in spaces(args.folder, check_control=False):
        for seed in SEEDS:
            name = f"{part.name}-primary-{seed}.npz"
            path = (args.output or HERE.parent / "weights") / name
            if args.output and args.resume and path.exists():
                with np.load(path, allow_pickle=False) as saved:
                    data = dict(saved)
                assert data["space_sha256"].item() == part.signature()
                assert data["release"].item() == VERSION
            else:
                print("Training", VERSION, name, flush=True)
                data = train(part, seed)
                if args.output:
                    np.savez_compressed(path, **data)
                else:
                    with np.load(path, allow_pickle=False) as saved:
                        if set(saved.files) != set(data):
                            raise ValueError("Keys")
                        for key, v in data.items():
                            np.testing.assert_array_equal(saved[key], v)
            replay_control(data, seed, part.signature())
            if args.compare_original:
                compare(data, name)
            print("Verified", name, flush=True)
