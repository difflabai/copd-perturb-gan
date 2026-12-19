"""Donor-held-out conditional ParticleGAN benchmark in training-defined AT2 PC space.

By default refit the current study with both diagnoses in each update.
The explicit --pilot and --arm options retain the EMPF reproduction paths.
Historical conditional networks follow Differential AI Lab's ALZ paper_watch/alztest/harness.py
(03897c5, MIT license in ALZ-LICENSE). These fits start with new weights.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED
from particlegan import GANTrainer, get_recipe
from particlegan.empf import EMPFCriticPenalty
from particlegan.init import deterministic_orthogonal_
from scipy import sparse
from scipy.spatial.distance import cdist, pdist
from sklearn.decomposition import PCA
from sklearn.model_selection import StratifiedKFold
from torch import nn

SEEDS = (11, 23, 37)
STEPS = 300
ARMS = ("legacy", "native_fixed", "native_all")


def run_folder(arm):
    if arm not in ARMS:
        raise ValueError(f"Unknown training arm {arm}")
    return Path("duration") if arm == "legacy" else Path("conditional") / arm


class Conditioned(nn.Module):
    def __init__(self, inputs, outputs):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(inputs + 2, 96),
            nn.Tanh(),
            nn.Linear(96, 96),
            nn.Tanh(),
            nn.Linear(96, outputs),
        )
        self.register_buffer("condition", torch.zeros(2))

    def labels_for(self, x):
        return self.condition.argmax().expand(len(x))

    def forward(self, x, labels=None):
        context = (
            self.condition.expand(len(x), -1)
            if labels is None
            else nn.functional.one_hot(labels, num_classes=2).to(x)
        )
        return self.net(torch.cat([x, context], dim=1))


def add_diagnosis(critic, args):
    # The scalar trainer calls D(x). The released EMPF hook inspects D's actual
    # arguments to distinguish per-row diagnosis labels from continuous pairs.
    if len(args) == 1:
        return args[0], critic.labels_for(args[0])


class DiagnosisPenalty(EMPFCriticPenalty):
    def __call__(self, critic, real, fake):
        return super().__call__(critic, real, fake, self.critic.labels_for(real))


def set_condition(networks, label):
    for net in networks:
        net.condition.zero_()
        net.condition[label] = 1.0


def create(seed, total_steps=None, max_steps=None, *, native_condition=True):
    torch.manual_seed(seed)
    schedule = {} if total_steps is None else {"total_steps": total_steps}
    recipe = get_recipe(
        "empf", lr=0.005, z_dim=16, num_particles=64, batch_size=64, **schedule
    )
    generator = Conditioned(16, 8)
    critic = Conditioned(8, 1)
    if native_condition:
        critic.register_forward_pre_hook(add_diagnosis)
    deterministic_orthogonal_(generator, seed=seed)
    deterministic_orthogonal_(critic, seed=seed + 1)
    prior = recipe.make_prior(sigma=0.025)
    trainer = GANTrainer(
        recipe,
        generator,
        critic,
        prior=prior,
        seed=seed,
        serial_backward=True,
        max_steps=max_steps,
        penalty_options={"input_domain": "continuous"} if native_condition else None,
    )
    if native_condition:
        trainer.penalty = DiagnosisPenalty(
            recipe, trainer.opt_d, **trainer.penalty_options
        )
    return trainer, (generator, critic)


def unpack_checkpoint(saved):
    if "trainer" not in saved:
        return "legacy", saved
    arm = saved["copd_arm"]
    if arm not in ("native_fixed", "native_all"):
        raise ValueError(f"Unsupported conditional checkpoint {arm}")
    return arm, saved["trainer"]


def energy(x, y):
    return float(2 * cdist(x, y).mean() - pdist(x).mean() - pdist(y).mean())


def project(cells, selections):
    base = cells[selections]
    mean = np.asarray(base.mean(axis=0)).ravel()
    variance = np.asarray(base.power(2).mean(axis=0)).ravel() - mean**2
    panel = np.argsort(-variance, kind="stable")[:256]
    frame = cells[:, panel].toarray()
    pca = PCA(n_components=8, svd_solver="full").fit(frame[selections])
    coord = pca.transform(frame)
    sd = coord[selections].std(axis=0).clip(1e-6)
    return (coord / sd).astype(np.float32), panel, pca, sd


def prepare_folds(*, run_pilot):
    torch.set_num_threads(1)
    cells = sparse.load_npz(PROCESSED / "cells.npz")
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    cell_donor = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy()
    gene = pd.read_csv(PROCESSED / "genes.csv").gene.to_numpy(dtype=str)
    meta = (
        pd.read_csv("results/cohort.csv")
        .query("included")
        .set_index("donor")
        .sort_index()
    )
    assert set(cell_donor) == set(meta.index)
    label = meta.group.eq("COPD").astype(int)
    splitter = StratifiedKFold(3, shuffle=True, random_state=2026)
    root = Path("models/at2")
    root.mkdir(parents=True, exist_ok=True)
    results = []
    splits = []
    for fold, (fit, test) in enumerate(splitter.split(meta.index, label)):
        training = meta.index[fit]
        validation = meta.index[test]
        assert set(training).isdisjoint(validation)
        splits.extend(
            (fold, d, "test" if d in validation else "train") for d in meta.index
        )
        rng = np.random.default_rng(500 + fold)
        subsets = []
        for d in training:
            indices = np.flatnonzero(cell_donor == d)
            subsets.append(rng.choice(indices, 64, replace=len(indices) < 64))
        chosen = np.concatenate(subsets)
        pc, panel, pca, sd = project(cells, chosen)
        np.savez(
            root / f"fold{fold}-projection.npz",
            genes=gene[panel],
            center=pca.mean_,
            axes=pca.components_,
            sd=sd,
            training=training.to_numpy(dtype=str),
            selected_rows=chosen,
        )
        if not run_pilot:
            continue
        fit_labels = label.loc[cell_donor[chosen]].to_numpy()
        pool = [pc[chosen[fit_labels == k]] for k in (0, 1)]
        for seed in SEEDS:
            trainer, networks = create(seed, native_condition=False)
            fit_rng = np.random.default_rng(seed)
            labels = [0, 1]
            for step in range(STEPS):
                if step % 2 == 0:
                    fit_rng.shuffle(labels)
                k = labels[step % 2]
                set_condition(networks, k)
                batch = fit_rng.choice(len(pool[k]), 64, replace=False)
                trainer.step(torch.from_numpy(pool[k][batch]))
            assert trainer.completed_steps == STEPS
            path = root / f"fold{fold}-seed{seed}.pt"
            temp = path.with_suffix(".part")
            torch.save(trainer.state_dict(), temp)
            temp.replace(path)
            for k in (0, 1):
                set_condition(networks, k)
                with torch.inference_mode():
                    sample = trainer.sample(
                        256,
                        generator=torch.Generator().manual_seed(1200 + seed),
                        output_noise=False,
                    ).numpy()
                draw = np.random.default_rng(1200 + seed)
                emp = pool[k][draw.choice(len(pool[k]), 256)]
                control = pool[0][draw.choice(len(pool[0]), 256)]
                both = np.concatenate(pool)
                pooled = both[draw.choice(len(both), 256)]
                shift = control + (pool[k].mean(axis=0) - pool[0].mean(axis=0))
                arms = {
                    "particle_gan": sample,
                    "same_group": emp,
                    "pooled": pooled,
                    "mean_shift": shift,
                }
                for d in validation[label.loc[validation].to_numpy() == k]:
                    observed = pc[cell_donor == d]
                    for name, generated in arms.items():
                        results.append(
                            {
                                "fold": fold,
                                "seed": seed,
                                "donor": d,
                                "group": k,
                                "arm": name,
                                "cells": len(observed),
                                "energy": energy(generated, observed),
                            }
                        )
            print(path, flush=True)
    pd.DataFrame(splits, columns=["fold", "donor", "role"]).to_csv(
        "results/generator_splits.csv", index=False
    )
    if not run_pilot:
        return
    scores = pd.DataFrame(results)
    assert np.isfinite(scores.energy).all()
    scores.to_csv("results/generator_scores.csv", index=False)
    summary = (
        scores.groupby(["arm", "fold", "seed", "group"])
        .energy.mean()
        .groupby("arm")
        .mean()
    )
    summary.sort_values().to_csv("results/generator_summary.csv")
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    import train_particlegan

    train_particlegan.add_options(parser)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--pilot",
        action="store_true",
        help="Reproduce the historical 300-update comparison",
    )
    group.add_argument(
        "--arm",
        choices=ARMS,
        help="Reproduce a historical EMPF duration experiment",
    )
    args = parser.parse_args()
    if not args.pilot and args.arm is None:
        train_particlegan.run(args)
        return
    if args.verify_only or args.source is not None or args.recipe is not None:
        parser.error(
            "Use --recipe, --source and --verify-only with current training only"
        )
    prepare_folds(run_pilot=args.pilot)
    if not args.pilot:
        from duration import run

        run(args.arm, 6 if args.workers is None else args.workers)


if __name__ == "__main__":
    main()
