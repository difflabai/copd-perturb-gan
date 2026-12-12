"""Read the shared ALZ Unified v17 conditional generators on their learned particles."""

import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from particlegan import get_recipe
from torch import nn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


@torch.no_grad()
def generator_direction():
    assert version("particlegan") == "0.18.0"
    raw = (HERE / "formulation.json").read_bytes()
    spec = json.loads(raw)
    assert spec["recipe"] == "unified_v17"
    params = spec["variants"]["primary"]
    recipe = get_recipe(spec["recipe"], lr=params["lr"], **spec["settings"])
    prior = recipe.make_prior(sigma=params["prior_sigma"])
    net = nn.Sequential(
        nn.Linear(18, 96), nn.Tanh(), nn.Linear(96, 96), nn.Tanh(), nn.Linear(96, 8)
    ).eval()
    directions = {}
    for fold in range(3):
        with np.load(ROOT / f"models/at2/fold{fold}-projection.npz") as p:
            for seed in spec["seeds"]:
                key = f"fold{fold}-primary-{seed}"
                with np.load(HERE / "weights" / f"{key}.npz") as saved:
                    assert (
                        saved["formulation_sha256"].item()
                        == hashlib.sha256(raw).hexdigest()
                    )
                    if (
                        saved["release"].item() != version("particlegan")
                        or saved["native"].item()
                        or saved["seed"].item() != seed
                        or saved["steps"][-1] != spec["updates"]
                    ):
                        raise ValueError("Wrong ParticleGAN control or step")
                    np.testing.assert_array_equal(saved["training"], p["training"])
                    prior.base.load_state_dict(
                        {"z": torch.from_numpy(saved["prior.base.z"])}
                    )
                    net.load_state_dict(
                        {
                            k: torch.from_numpy(saved["generator.net." + k])
                            for k in net.state_dict()
                        }
                    )
                    # Integrate over all 64 learned centers, using the same z for both groups.
                    z = prior.base.z
                    support = [
                        net(torch.cat([z, c.expand(len(z), -1)], dim=1))
                        for c in torch.eye(2)
                    ]
                    np.testing.assert_allclose(
                        torch.stack(support).numpy(),
                        saved["support_3000"],
                        rtol=1e-6,
                        atol=1e-6,
                    )
                    control, case = [y.mean(0) for y in support]
                    # Dual of the training transform, for scoring an RNA change.
                    weights = p["axes"].T @ ((case - control).numpy() / p["sd"])
                    directions[key] = pd.Series(
                        weights / np.linalg.norm(weights), index=p["genes"]
                    )
    return pd.DataFrame(directions).fillna(0).sort_index()


def references():
    measured = pd.read_csv(ROOT / "results/disease_signatures.csv.gz", index_col="gene")
    weights = generator_direction()
    return {
        "primary": measured.primary,
        "adams": measured.adams,
        "v17": weights.mean(axis=1),
    }, {"directions.csv": weights}
