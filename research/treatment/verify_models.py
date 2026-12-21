"""Audit versions and replay saved supports without using donor-level data."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "current_v17"))
from active_release import RELEASE, TRAINED, configuration
from independent import replay as replay_separate
from refit import replay_control
from v17 import SEEDS, SPEC_HASH, VERSION, replay

COUNTS = {
    "lung": {"current_v17": 3, "basal": 4, "cilia": 10},
    "bone": {"current_v17": 3},
    "brain": {"current_v17": 3, "human_targets/cells": 6, "vascular": 3},
}


class ArchivedSplit:
    """Check against the other fit. Source verification needs the donor replay."""

    def __init__(self, signature):
        self.value = signature

    def signature(self):
        return self.value


def audit(folder, cohort, count):
    files = sorted((folder / "fit").glob("*.npz"))
    other = sorted((folder / "independent").glob("*.npz"))
    if len(files) != count * len(SEEDS) or [p.name for p in files] != [
        p.name for p in other
    ]:
        raise ValueError(f"Unmatched fits in {folder}")
    seen = {}
    for path, sep in zip(files, other, strict=True):
        with (
            np.load(path, allow_pickle=False) as state,
            np.load(sep, allow_pickle=False) as pair,
        ):
            seed = state["seed"].item()
            fold, suffix = path.stem.rsplit("-", 1)
            assert int(suffix) == seed and seed in SEEDS
            sig = state["training_sha256"].item()
            assert sig == seen.setdefault(fold, sig)
            assert len(sig) == 64 and int(sig, 16) > 0
            joint = replay(state)
            two = replay_separate(pair, ArchivedSplit(sig), seed)
            assert np.isfinite(joint).all() and joint.shape == two[3000].shape
    assert len(seen) == count and len(set(seen.values())) == count
    print(
        cohort,
        len(seen),
        "splits,",
        len(files),
        "joint and",
        len(other),
        "pairs of separate fits",
    )


def verify(root, project):
    configuration(root)
    torch.set_num_threads(1)
    assert VERSION == TRAINED
    recipe = (root / "formulation.json").read_bytes()
    assert (HERE / "formulation.json").read_bytes() == recipe
    assert json.loads(recipe)["recipe"] == "unified_v17"
    assert json.loads(recipe)["release"] == TRAINED
    assert ("particlegan==" + RELEASE) in (
        root / "requirements.txt"
    ).read_text().splitlines()
    for name in ("v17.py", "independent.py"):
        assert (HERE / "current_v17" / name).read_bytes() == (
            root / "current_v17" / name
        ).read_bytes()
    print(
        project,
        "trained",
        VERSION,
        "running",
        RELEASE,
        "unified_v17",
        hashlib.sha256(recipe).hexdigest(),
        "source",
        SPEC_HASH,
    )
    for cohort, count in COUNTS[project].items():
        audit(root / cohort, cohort, count)
    legacy = sorted((root / "weights").glob("*.npz"))
    assert len(legacy) == (6 if project == "lung" else 0)
    for path in legacy:
        fold, seed = path.stem.split("-primary-")
        with (
            np.load(
                root / "current_v17" / "fit" / f"{fold}-{seed}.npz", allow_pickle=False
            ) as native,
            np.load(path, allow_pickle=False) as f,
        ):
            replay_control(f, int(seed), native["training_sha256"].item())
    if legacy:
        print(len(legacy), "no-label comparators trained on", VERSION)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for project in COUNTS:
        p.add_argument(project, type=Path)
    a = p.parse_args()
    for project in COUNTS:
        verify(getattr(a, project).resolve() / "research/treatment", project)
