"""Isolate import order in a fresh process. Use this before importing the assay modules."""

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(first, probe, write):
    if (
        "numpy" in sys.modules
        or "torch" in sys.modules
        or os.getenv("MKL_CBWR") != "COMPATIBLE"
    ):
        raise ValueError("Use a fresh Python process with MKL_CBWR=COMPATIBLE")
    if first == "torch":
        import torch
    from importlib.metadata import version

    import numpy as np
    import torch

    from standalone import fingerprint, independent

    if version("particlegan") != "0.18.1":
        raise ValueError("Check the release")
    examples = json.loads((HERE / "examples.json").read_text())
    torch.set_num_threads(1)
    runs = []
    if probe == "controller":
        z = independent(examples["22"])
        runs.append(
            {
                "population": 22,
                "examples": fingerprint(examples["22"]),
                "output": fingerprint(z),
            }
        )
    else:
        sys.path.insert(0, str(HERE.parent / "mechanisms"))
        from propose import propose

        from reproduce import inspect_failure

        for source, x in examples.items():
            seed = int(source)
            info = {"population": seed, "examples": fingerprint(x)}
            try:
                x = propose(np.array(x), seed, (1200,))[1200]
                info.update(output=fingerprint(x), complete=True)
            except torch.linalg.LinAlgError as error:
                info.update(failure=inspect_failure(error), complete=False)
            print(seed, info["complete"], flush=True)
            runs.append(info)
    about = [
        s
        for s in torch.__config__.parallel_info().splitlines()
        if "Kernel Library Version" in s
    ]
    doc = {
        "first": first,
        "probe": probe,
        "torch": torch.__version__,
        "numpy": np.__version__,
        "particlegan": version("particlegan"),
        "threads": torch.get_num_threads(),
        "mkl": about,
        "runs": runs,
    }
    path = HERE / f"math/{probe}-{first}.json"
    raw = json.dumps(doc, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(raw)
    if path.read_text() != raw:
        raise ValueError("Arithmetic or results changed")
    print(probe, first, about)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("first", choices=["torch", "numpy"])
    p.add_argument("probe", choices=["controller", "primary"])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.first, a.probe, a.write)
