"""Replay the existing disjoint initiation models and verify their inputs."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "patient_outcomes"
sys.path.insert(0, str(PARENT))
from fit import FORMULATION, run
from forecast import main as combine

if __name__ == "__main__":
    design = json.loads((HERE / "design.json").read_text())
    for name, key in [
        ("development.csv", "development_sha256"),
        ("formulation.json", "formulation_sha256"),
    ]:
        if hashlib.sha256((PARENT / name).read_bytes()).hexdigest() != design[key]:
            raise ValueError(f"parent input changed: {name}")
    for variant in FORMULATION["variants"]:
        for seed in FORMULATION["seeds"]:
            run(variant, seed, replay=True)
    combine()
