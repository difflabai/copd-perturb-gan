"""Compare the frozen ParticleGAN corrections with the exact empirical distribution."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from train import ARMS, SEEDS, run_folder, unpack_checkpoint

OUT = Path("results/conditional")


def summarize():
    scores, donors, audits, draw_scores = [], [], [], []
    for arm in ARMS:
        folder = run_folder(arm)
        run = Path("results") / folder
        cfg = json.loads((run / "selection.json").read_text())
        outer = pd.read_csv(run / "outer_scores.csv")
        emp = pd.read_csv(run / "all_cells_baseline.csv").rename(
            columns={"energy": "empirical"}
        )
        primary = outer.merge(
            emp, on=["fold", "donor", "group"], validate="many_to_one"
        ).rename(columns={"energy": "particle_gan"})
        fresh = pd.read_csv(OUT / f"GSE171541_{arm}_scores.csv")
        draws = pd.read_csv(OUT / f"GSE171541_{arm}_scores_draws.csv")
        assert set(draws.draw_repeat) == set(range(8))
        initial = (
            draws[draws.draw_repeat == 0]
            .drop(columns="draw_repeat")
            .reset_index(drop=True)
        )
        pd.testing.assert_frame_equal(initial, fresh)
        means = (
            draws.groupby(["draw_repeat", "fold", "seed", "group"])[
                ["particle_gan", "empirical"]
            ]
            .mean()
            .groupby("draw_repeat")
            .mean()
        )
        draw_scores.extend(
            means.assign(arm=arm, difference=means.particle_gan - means.empirical)
            .reset_index()
            .to_dict("records")
        )
        atlas = pd.read_csv(run / "external_at2_scores.csv")
        for cohort, stage, block in [
            (
                "Primary",
                "selected",
                primary[primary.selected & primary.condition.eq("matched")],
            ),
            (
                "Primary",
                "swapped",
                primary[primary.selected & primary.condition.eq("swapped")],
            ),
            (
                "Primary",
                "300 updates",
                primary[primary.steps.eq(300) & primary.condition.eq("matched")],
            ),
            (
                "Primary",
                "terminal",
                primary[primary.terminal & primary.condition.eq("matched")],
            ),
            ("Emphysema Cell Atlas", "selected", atlas),
            ("GSE171541", "selected", fresh),
        ]:
            block = block.assign(difference=block.particle_gan - block.empirical)
            values = ["particle_gan", "empirical", "difference"]
            donor_scores = (
                block.groupby(["group", "donor"])[values].mean().reset_index()
            )
            donors.extend(
                donor_scores.assign(arm=arm, cohort=cohort, checkpoint=stage).to_dict(
                    "records"
                )
            )
            # Match the pilot protocol's weighting across outer folds, groups, and seeds.
            means = (
                block.groupby(["fold", "group", "seed"])[values]
                .mean()
                .groupby("group")
                .mean()
            )
            means.loc["all"] = means.mean()
            scores.extend(
                means.rename_axis("group")
                .reset_index()
                .assign(arm=arm, cohort=cohort, checkpoint=stage)
                .to_dict("records")
            )
        for fold in range(3):
            with np.load(f"models/at2/fold{fold}-projection.npz") as p:
                fixed_count = len(np.unique(p["selected_rows"]))
                source = pd.read_csv("data/processed/cell_donors.csv").donor_id
                available = source.isin(p["training"]).sum()
            for seed in SEEDS:
                horizon = cfg["horizons"][str(fold)]
                src = (
                    Path("models") / folder / f"outer{fold}-seed{seed}-step{horizon}.pt"
                )
                saved_arm, state = unpack_checkpoint(torch.load(src, weights_only=True))
                assert saved_arm == arm
                record = state["optimizers"][1]["regularizer"]["record"]
                obs = record["empf"]
                assert (
                    state["completed_steps"]
                    == horizon
                    == record["observed_steps"]
                    == record["calls"]
                )
                assert obs["proto_initialized"] == (arm == "legacy")
                assert (obs["ema_cond_energy"] == 0.5) == (arm == "legacy")
                audits.append(
                    {
                        "arm": arm,
                        "fold": fold,
                        "seed": seed,
                        "selected_updates": cfg["selected"][str(fold)],
                        "terminal_updates": horizon,
                        "critic_observed_steps": record["observed_steps"],
                        "penalty_calls": record["calls"],
                        "conditional_energy_ema": obs["ema_cond_energy"],
                        "prototype_rows": 0
                        if obs["proto_count"] is None
                        else len(obs["proto_count"]),
                        "available_cells": available,
                        "eligible_training_cells": available
                        if arm == "native_all"
                        else fixed_count,
                    }
                )
    pd.DataFrame(draw_scores).to_csv(OUT / "draw_sensitivity.csv", index=False)
    pd.DataFrame(donors).to_csv(OUT / "donor_comparisons.csv", index=False)
    pd.DataFrame(audits).to_csv(OUT / "checkpoint_audit.csv", index=False)
    scores = pd.DataFrame(scores)
    scores.to_csv(OUT / "comparison.csv", index=False)
    return scores


def plot(scores):
    chosen = scores[scores.checkpoint.eq("selected") & scores.group.isin([0, 1])]
    fig, axes = plt.subplots(
        1, 3, sharey=True, figsize=(10.6, 3.6), layout="constrained"
    )
    names = ["Original", "Explicit diagnosis", "Explicit diagnosis, all training cells"]
    colors = ["#69747a", "#b15e31", "#006487"]
    for ax, cohort in zip(
        axes, ["Primary", "Emphysema Cell Atlas", "GSE171541"], strict=True
    ):
        data = chosen[chosen.cohort == cohort]
        for index, (arm, name, color) in enumerate(
            zip(ARMS, names, colors, strict=True)
        ):
            q = data[data.arm == arm].set_index("group").loc[[0, 1]]
            ax.scatter(
                q.difference,
                np.array([1, 0]) + (index - 1) * 0.14,
                label=name,
                color=color,
                zorder=3,
                s=42,
                marker=["o", "s", "D"][index],
            )
        ax.axvline(0, color="#333", lw=1)
        ax.set_title(cohort, fontsize=11, weight="bold")
        ax.grid(axis="x", color="#d9dfe3", lw=0.6)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_yticks([0, 1], ["COPD", "Control"])
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(-0.43, 1.43)
    cap = chosen.difference.abs().max() * 1.18
    for ax in axes:
        ax.set_xlim(-cap, cap)
    fig.supxlabel(
        "Energy distance relative to donor-balanced resampling (lower is better)",
        fontsize=10,
    )
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="outside upper center",
        ncols=3,
        frameon=False,
        fontsize=9,
    )
    fig.savefig(OUT / "generalization.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    table = summarize()
    plot(table)
    print(
        table[table.checkpoint.eq("selected") & table.group.eq("all")].to_string(
            index=False
        )
    )
