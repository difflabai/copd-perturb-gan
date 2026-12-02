"""Choose ParticleGAN training duration inside each outer training fold."""

import argparse
import json
import os
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

PERMITTED_CPUS = os.sched_getaffinity(0) if hasattr(os, "sched_getaffinity") else None

import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED
from scipy import sparse
from scipy.spatial.distance import cdist, pdist
from train import SEEDS, create, energy, project, set_condition

ART = Path("models/duration")
METRICS = Path("results/duration")
CACHE = PROCESSED / "duration"
INITIAL = (100, 300, 1000, 2000, 4000, 8000, 12000, 16000, 20000)


def fold_data(fold, stage):
    meta = (
        pd.read_csv("results/cohort.csv")
        .query("included")
        .set_index("donor")
        .sort_index()
    )
    split = pd.read_csv("results/generator_splits.csv").query("fold == @fold")
    training = np.sort(split.loc[split.role == "train", "donor"].to_numpy())
    test = np.sort(split.loc[split.role == "test", "donor"].to_numpy())
    if stage == "inner":
        rng = np.random.default_rng(7100 + fold)
        by_group = meta.loc[training].group
        test = np.concatenate(
            [
                rng.choice(by_group.index[by_group == "COPD"], 2, replace=False),
                rng.choice(
                    by_group.index[by_group == "smoking control"], 1, replace=False
                ),
            ]
        )
        training = np.setdiff1d(training, test)
    assert set(test).isdisjoint(training)
    donor = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy()
    cells = sparse.load_npz(PROCESSED / "cells.npz")
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    rng = np.random.default_rng(500 + fold)
    balanced = []
    for d in training:
        rows = np.flatnonzero(donor == d)
        balanced.append(rng.choice(rows, 64, replace=len(rows) < 64))
    selected = np.concatenate(balanced)
    pc, panel, pca, sd = project(cells, selected)
    y = meta.group.eq("COPD").astype(int).loc[donor].to_numpy()
    pool = [pc[selected[y[selected] == k]] for k in (0, 1)]
    return {
        "train": training,
        "test": test,
        "pc": pc,
        "pool": pool,
        "donor": donor,
        "y": y,
        "panel": panel,
        "pca": pca,
        "sd": sd,
    }


def eval_samples(networks, trainer, seed):
    generated = []
    with torch.inference_mode():
        for k in (0, 1):
            set_condition(networks, k)
            generated.append(
                trainer.sample(
                    256,
                    generator=torch.Generator().manual_seed(1200 + seed),
                    output_noise=False,
                ).numpy()
            )
    return generated


def checkpoint_path(stage, fold, seed, steps):
    return CACHE / f"{stage}{fold}-seed{seed}-step{steps}.pt"


def fit(args):
    stage, fold, seed, checkpoints = args
    torch.set_num_threads(1)
    data = fold_data(fold, stage)
    trainer, networks = create(seed, total_steps=20000)
    # Some OpenMP builds pin every forked single-threaded worker to the same core.
    if PERMITTED_CPUS:
        os.sched_setaffinity(0, PERMITTED_CPUS)
    receipt = METRICS / f"{stage}{fold}-seed{seed}.csv"
    history = (
        pd.read_csv(receipt).to_dict("records")
        if receipt.exists() and stage == "inner"
        else []
    )
    # Only resume from a complete, scored inner checkpoint or an existing outer checkpoint.
    starts = [
        s
        for s in checkpoints
        if checkpoint_path(stage, fold, seed, s).exists()
        and (stage == "outer" or any(r["steps"] == s for r in history))
    ]
    start = max(starts, default=0)
    history = [r for r in history if r["steps"] in checkpoints and r["steps"] <= start]
    if start:
        state = torch.load(checkpoint_path(stage, fold, seed, start), weights_only=True)
        if state.get("max_steps", 20000) > 20000:
            trainer.extend_execution(state["max_steps"])
        trainer.load_state_dict(state)
    if max(checkpoints) > trainer.max_steps:
        trainer.extend_execution(max(checkpoints))
    rng = np.random.default_rng(seed)
    labels = [0, 1]
    stop = max(checkpoints)
    for step in range(1, stop + 1):
        if (step - 1) % 2 == 0:
            rng.shuffle(labels)
        k = labels[(step - 1) % 2]
        index = rng.choice(len(data["pool"][k]), 64, replace=False)
        if step <= start:
            continue
        set_condition(networks, k)
        trainer.step(torch.from_numpy(data["pool"][k][index]))
        if step not in checkpoints:
            continue
        assert trainer.completed_steps == step
        path = checkpoint_path(stage, fold, seed, step)
        temp = path.with_suffix(".part")
        torch.save(trainer.state_dict(), temp)
        temp.replace(path)
        if stage == "inner":
            gen = eval_samples(networks, trainer, seed)
            for d in data["test"]:
                mask = data["donor"] == d
                (status,) = np.unique(data["y"][mask])
                history.append(
                    {
                        "fold": fold,
                        "seed": seed,
                        "steps": step,
                        "donor": d,
                        "group": status,
                        "energy": energy(gen[status], data["pc"][mask]),
                        "training": " ".join(data["train"]),
                    }
                )
            pd.DataFrame(history).to_csv(receipt.with_suffix(".part"), index=False)
            receipt.with_suffix(".part").replace(receipt)
        if step in (1000, 8000, 20000, stop):
            print(stage, fold, seed, step, flush=True)


def selection(fold, checkpoints):
    scores = pd.concat(
        [pd.read_csv(METRICS / f"inner{fold}-seed{s}.csv") for s in SEEDS]
    )
    scores = scores[scores.steps.isin(checkpoints)]
    counts = scores.groupby(["steps", "seed"]).size()
    if len(counts) != len(checkpoints) * len(SEEDS) or not counts.eq(3).all():
        raise ValueError("Incomplete inner validation curve")
    avg = (
        scores.groupby(["steps", "group", "seed"])
        .energy.mean()
        .groupby("steps")
        .mean()
        .sort_index()
    )
    best = avg.idxmin()
    extend = best in avg.index[-2:] and avg.min() < 0.99 * avg.iloc[:-2].min()
    chosen = int(avg.index[avg <= avg.min() * 1.01].min())
    return chosen, bool(extend), avg


def evaluate(fold, seed, checkpoints, chosen):
    torch.set_num_threads(1)
    data = fold_data(fold, "outer")
    rows = []
    last = max(checkpoints)
    for step in sorted({300, chosen, last}):
        src = checkpoint_path("outer", fold, seed, step)
        state = torch.load(src, weights_only=True)
        trainer, nets = create(
            seed, total_steps=20000, max_steps=state.get("max_steps")
        )
        trainer.load_state_dict(state)
        gen = eval_samples(nets, trainer, seed)
        for d in data["test"]:
            mask = data["donor"] == d
            (status,) = np.unique(data["y"][mask])
            for mode, k in [("matched", status), ("swapped", 1 - status)]:
                rows.append(
                    {
                        "fold": fold,
                        "seed": seed,
                        "donor": d,
                        "group": status,
                        "steps": step,
                        "condition": mode,
                        "selected": step == chosen,
                        "terminal": step == last,
                        "energy": energy(gen[k], data["pc"][mask]),
                    }
                )
        if step in {chosen, last}:
            shutil.copy2(src, ART / src.name)
    exact = []
    for d in data["test"]:
        mask = data["donor"] == d
        (status,) = np.unique(data["y"][mask])
        fit_mask = np.isin(data["donor"], data["train"]) & (data["y"] == status)
        x = data["pc"][fit_mask]
        ids = data["donor"][fit_mask]
        weights = np.array([1 / np.sum(ids == i) for i in ids])
        weights /= weights.sum()
        y = data["pc"][mask]
        value = (
            2 * weights @ cdist(x, y).mean(axis=1)
            - weights @ cdist(x, x) @ weights
            - pdist(y).mean()
        )
        exact.append({"fold": fold, "donor": d, "group": status, "energy": value})
    return rows, exact


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    for path in (ART, METRICS, CACHE):
        path.mkdir(parents=True, exist_ok=True)
    horizons = {f: list(INITIAL) for f in range(3)}
    active = list(horizons)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        while active:
            jobs = [
                (stage, f, s, horizons[f])
                for s in SEEDS
                for f in active
                for stage in ("inner", "outer")
            ]
            list(pool.map(fit, jobs))
            active = [f for f in active if selection(f, horizons[f])[1]]
            for f in active:
                end = horizons[f][-1]
                horizons[f].extend([int(end * k) for k in (1.25, 1.5, 1.75, 2)])
    # No outer energy was calculated by this script before selection.
    picks = {f: selection(f, horizons[f])[0] for f in horizons}
    record = {"selected": picks, "horizons": {f: max(s) for f, s in horizons.items()}}
    (METRICS / "selection.json").write_text(json.dumps(record, indent=2) + "\n")
    rows, exact = [], []
    for f, steps in horizons.items():
        for s in SEEDS:
            scores, baseline = evaluate(f, s, steps, picks[f])
            rows.extend(scores)
            if s == SEEDS[0]:
                exact.extend(baseline)
    pd.DataFrame(rows).to_csv(METRICS / "outer_scores.csv", index=False)
    pd.DataFrame(exact).to_csv(METRICS / "all_cells_baseline.csv", index=False)
    print(record)


if __name__ == "__main__":
    main()
