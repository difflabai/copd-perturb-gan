"""Check five-slot yields against the stored forecasts and display rank-specific hits."""

import argparse
import io
import os
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOTS = {"copd": "LUNG", "osteo": "BONE", "alz": "NEURON"}
PRIMARY = "chem_separate"
CHECKS = [
    "structure3",
    "structure",
    "chem_text",
    "chem_prefix",
    "chem_reference",
    "chem_observed",
]
RNA = [
    "rna3",
    "rna",
    "mix",
    "plus_empirical",
    "plus_v17",
    "plus_separate",
    "simulated",
    "chem_simulated",
    "both",
]
ROWS = [
    ("chem_separate", "Structure + separate fits"),
    ("chem_conditional", "Structure + joint fit"),
    ("chem_observed", "Structure + measured change"),
    ("chem_prefix", "Structure + drug prompt alone"),
    ("separate", "Separate fits alone"),
    ("observed", "Measured change alone"),
    ("structure", "Structure alone"),
    ("structure3", "Three nearest structures"),
]
PANELS = {"copd": "Airway growth", "osteo": "Low bone ALP", "alz": "Neurons and glia"}
COLORS = {"copd": "#08796A", "osteo": "#A5510B", "alz": "#3357A5"}


def validate(t, performance):
    by_rule = performance.loc[performance.variant == "main"].set_index(
        "rule", verify_integrity=True
    )
    if set(t.rule) != set(by_rule.index) or not set(CHECKS + [PRIMARY]) <= set(t.rule):
        raise ValueError("Comparison set")
    ranked = {}
    for key, g in t.groupby("rule"):
        row = by_rule.loc[key]
        g = g.sort_values("rank")
        slots = g.slot.to_numpy()
        if (
            not g.key.is_unique
            or not g.selected.all()
            or not np.array_equal(g["rank"], np.arange(1, 6))
            or not g.slot.dropna().isin([0, 1]).all()
            or np.isnan(slots).sum() != row.unknown
            or np.nansum(slots) != row.hits
            or g.loc[g.slot.eq(1), "family"].nunique() != row.hit_families
        ):
            raise ValueError("Slot or family mismatch")
        ranked[key] = slots
    return ranked, by_rule


def checks(d, base):
    ranked, perf = validate(
        pd.read_csv(base / "slots.csv"), pd.read_csv(base / "performance.csv")
    )
    primary = perf.loc[PRIMARY]
    ci = pd.read_csv(base / "intervals.csv").set_index("rule", verify_integrity=True)
    if not ci.reference.eq(PRIMARY).all() or set(ci.index) != set(perf.index):
        raise ValueError("Paired comparisons")
    overlap = pd.read_csv(base / "matched.csv")
    ref = overlap[overlap.panel.eq("lincs") & overlap.rule.isin(RNA)]
    cand = overlap[overlap.panel.eq("state") & overlap.rule.eq(PRIMARY)]
    if ref.empty or set(ref.pool) != {cand.pool.item()}:
        raise ValueError("Matched coverage")
    gates = {
        "more_hits": (primary.hits > perf.loc[CHECKS, "hits"]).all(),
        "positive_bounds": (ci.loc[CHECKS, "lower"] > 0).all(),
        "two_families": primary.hit_families >= 2,
        "match_rna": cand.hits.item() >= ref.hits.max(),
    }
    if d == "copd":
        gates["no_growth_suppression"] = primary.suppressed == 0
    if d == "osteo":
        gates.update(
            enough_measured=primary.readable >= 20,
            enough_warnings=primary.positives >= 5,
            less_error=primary.mae_score
            < perf.loc[["structure3", "structure"], "mae_score"].min(),
        )
    if d == "alz":
        gates["beat_observed"] = (
            primary.hits
            > perf.loc[["observed_rescue", "observed_minimum"], "hits"].max()
        )
    frame = pd.DataFrame(
        [{"test": name, "met": value} for name, value in gates.items()]
        + [{"test": "eligible", "met": all(gates.values())}]
    )
    return frame, ranked, primary


def draw(results):
    ink = "#172D44"
    muted = "#4D6476"
    fig = plt.figure(figsize=(12, 7.1), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 12), ylim=(0, 7.1))
    ax.set_axis_off()

    def label(x, y, msg, size=11, weight="normal", c=ink, ha="left"):
        ax.text(
            x, y, msg, color=c, va="center", ha=ha, fontsize=size, fontweight=weight
        )

    label(
        0.33, 6.76, "The primary model missed all five picks in each screen", 19, "bold"
    )
    label(
        0.34,
        6.31,
        "Each dot is one compound, in rank order. Solid dots met the assay threshold. Each column tests a different outcome.",
        11,
        c=muted,
    )
    label(0.34, 5.64, "Inputs to the ranking", 12, "bold")
    label(0.34, 5.32, "CellGemma with ParticleGAN 0.18.0 or controls", 9, c=muted)
    ax.add_patch(Rectangle((0.2, 4.52), 11.6, 0.54, color="#E9F1F9", lw=0))
    for i, (method, caption) in enumerate(ROWS):
        y = 4.79 - i * 0.465
        label(0.34, y, caption, 11.5, "bold" if not i else "normal")
        if i in [3, 5]:
            ax.plot([0.3, 11.7], [y - 0.23] * 2, lw=0.75, c="#DCE3EB", zorder=0)
    for j, (d, title) in enumerate(PANELS.items()):
        _, ranked, p = results[d]
        x = 5.48 + j * 2.55
        color = COLORS[d]
        label(x, 5.64, title, 12, "bold", color, "center")
        label(
            x,
            5.32,
            f"{int(p.positives)} of {int(p.readable)} "
            + {
                "copd": "at either dose",
                "osteo": "readable assays",
                "alz": "confirmed",
            }[d],
            10,
            "normal",
            muted,
            "center",
        )
        for i, (method, _) in enumerate(ROWS):
            slots = ranked[method]
            y = 4.79 - i * 0.465
            if np.isnan(slots).any():
                raise ValueError("Unexpected unresolved slot on display")
            for r, v in enumerate(slots):
                ax.scatter(
                    x + (r - 2) * 0.307 - 0.24,
                    y,
                    s=132,
                    facecolors=color if v else "white",
                    edgecolors=color if v else "#9AAFBE",
                    linewidths=1.25,
                    zorder=3,
                )
            label(
                x + 0.74,
                y,
                str(int(slots.sum())) + "/5",
                10.5,
                "bold" if slots.sum() else "normal",
                color if slots.sum() else muted,
                "center",
            )
    ax.plot([0.3, 11.7], [1.17] * 2, color="#A9BCCA", lw=0.8)
    label(
        0.34,
        0.86,
        "Airway growth counted only at the chosen concentration. Low ALP is a warning about a bone formation marker.",
        10.5,
    )
    label(
        0.34,
        0.56,
        "The rat culture test required six thresholds in two later runs. The profile came from human neurons.",
        10.5,
    )
    label(
        0.34,
        0.22,
        "Retrospective comparisons  ·  Whole chemical families held out  ·  No patient outcomes  ·  12 Dec 2026",
        9,
        c=muted,
    )
    f = io.BytesIO()
    fig.savefig(f, dpi=170, format="png")
    plt.close(fig)
    return f.getvalue()


def zero_hits(chance, k=5):
    """Exact chance of zero for uniform distinct parents, with a fair dose choice."""
    q = np.asarray(chance, float)
    if not 1 <= k <= len(q) or np.any(~np.isfinite(q) | (q < 0) | (q > 1)):
        raise ValueError("Invalid hit probability")
    # z[j] is the probability after uniformly selecting j of the first n.
    z = np.zeros(k + 1)
    z[0] = 1.0
    for n, p in enumerate(q, 1):
        for j in range(min(k, n), 0, -1):
            z[j] = (1 - j / n) * z[j] + j / n * (1 - p) * z[j - 1]
    return z[k]


def chance(d, data):
    """Descriptive check after the primary comparison. Never changes any choice."""
    if not data.key.is_unique:
        raise ValueError("Repeated parent")
    x = data.label
    if d == "copd":
        x = data[["seen_z05", "seen_z5"]]
        if x.isna().any().any():
            raise ValueError("Missing exposure")
        x = x.gt(1.96).mean(axis=1)
    if d == "osteo":
        x = pd.Series(
            np.where(
                data.alp_high <= 0.70, 1.0, np.where(data.alp_low > 0.70, 0.0, np.nan)
            )
        )
    if d == "alz":
        x = data.label.mask((data.n_pass < 2) & (data.n_pass + 3 - data.available >= 2))
    rows = []
    for fill in (0, 1):
        q = x.fillna(fill)
        rows.append(
            {
                "pool": len(x),
                "unresolved": x.isna().sum(),
                "assume_hit": fill,
                "expected_in_five": 5 * q.mean(),
                "p_zero": zero_hits(q),
            }
        )
    return pd.DataFrame(rows)


def run(write):
    frames = {}
    for d, env in ROOTS.items():
        folder = Path(os.environ[env]) / "research/treatment/cell_state"
        frames[d] = checks(d, folder)
        tab = frames[d][0]
        print(d, tab.set_index("test").met.to_dict())
        baseline = chance(d, pd.read_csv(folder / "observed.csv"))
        for name, table in [("decision", tab), ("chance", baseline)]:
            blob = table.to_csv(
                index=False, lineterminator="\n", float_format="%.12g"
            ).encode()
            out = folder / (name + ".csv")
            if write:
                out.write_bytes(blob)
            elif out.read_bytes() != blob:
                raise ValueError("Decision changed")
    image = draw(frames)
    path = HERE / "choices.png"
    if write:
        path.write_bytes(image)
    elif image != path.read_bytes():
        raise ValueError("Rendering changed. Check Matplotlib and fonts.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
