"""Compare retained magnitudes, held expression error and transfer to independent people."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
C = "#AD4720"
S = "#176AA2"
D = "#00766B"
INK = "#132F38"
G = "#50676E"
PALE = "#DEE9E9"
METHODS = [
    ("pg3000", "One conditional model", C),
    ("separate3000", "Separate models", S),
    ("direct", "Mean paired change", D),
]


def draw():
    results = pd.concat(
        [pd.read_csv(HERE / "summary.csv"), pd.read_csv(HERE / "separate_metrics.csv")],
        ignore_index=True,
    )
    focus = results[(results.subset == "all") & (results["limit"] == 12)].set_index(
        ["study", "method"]
    )
    shifts = pd.read_csv(HERE / "seed_diagnostics.csv")
    shifts = shifts[(shifts.seed == "mean") & (shifts["limit"] == 12)]
    fig = plt.figure(figsize=(11.2, 7.05), dpi=165, facecolor="white")

    def label(x, y, s, sz, col=INK, bold=False, align="left"):
        fig.text(
            x,
            y,
            s,
            fontsize=sz,
            va="center",
            ha=align,
            color=col,
            fontweight="bold" if bold else "normal",
        )

    def line(y):
        fig.add_artist(
            Line2D(
                [0.045, 0.955], [y, y], lw=0.9, color=PALE, transform=fig.transFigure
            )
        )

    label(
        0.045,
        0.946,
        "AIRWAY DIFFERENTIATION     /     PARTICLEGAN 0.18.0     /     UNIFIED V17",
        9.8,
        D,
        True,
    )
    label(
        0.045, 0.876, "Separate fits recovered the change in cell state", 21, INK, True
    )
    label(
        0.045,
        0.813,
        "The average change in training donors predicted new samples just as well. Both beat a shared model.",
        12,
        G,
    )
    line(0.77)
    label(0.045, 0.728, "Training and held-out results", 13.5, INK, True)
    label(
        0.045,
        0.679,
        "Paired basal and differentiated cultures from six people with COPD and six controls",
        10,
        G,
    )
    label(0.405, 0.621, "Training gap recovered", 9.2, G, False, "center")
    label(
        0.755,
        0.621,
        "Prediction error on new donors  ·  Lower is better",
        9.2,
        G,
        False,
        "center",
    )
    zero = focus.loc[("differentiation", "zero"), "mse"]
    for i, (name, title, col) in enumerate(METHODS):
        y = 0.568 - 0.057 * i
        label(0.045, y, title, 10.9, col, True)
        if name == "direct":
            gap = "100% by definition"
        else:
            v = shifts.loc[
                shifts.model == ("conditional643000" if name == "pg3000" else name),
                "ratio",
            ]
            assert len(v) == 4
            gap = (
                f"{v.min() * 100:.4f}–{v.max() * 100:.4f}%"
                if name == "pg3000"
                else f"{v.min() * 100:.1f}–{v.max() * 100:.1f}%"
            )
        label(0.405, y, gap, 10.2, INK, False, "center")
        err = focus.loc[("differentiation", name), "mse"]
        baseline = 0.572
        width = 0.305
        fig.add_artist(
            Line2D(
                [baseline, baseline + width * zero],
                [y, y],
                lw=7,
                color=PALE,
                transform=fig.transFigure,
                solid_capstyle="butt",
            )
        )
        fig.add_artist(
            Line2D(
                [baseline, baseline + width * err],
                [y, y],
                lw=7,
                color=col,
                transform=fig.transFigure,
                solid_capstyle="butt",
            )
        )
        label(0.949, y, f"{err:.4f}", 10.4, INK, False, "right")
    label(
        0.572,
        0.407,
        f"Predicting zero change gives {zero:.4f} mean squared error.",
        9.1,
        G,
    )
    line(0.376)
    label(
        0.045,
        0.330,
        "How many people had the predicted direction of change?",
        13.5,
        INK,
        True,
    )
    groups = [
        ("differentiation", "Held cultures"),
        ("cilia_vs_Basal", "Adams lung"),
        ("distal_vs_Basal", "Rustam lung"),
        ("time", "Time course"),
    ]
    for i, (key, txt) in enumerate(groups):
        x = 0.390 + 0.163 * i
        label(x, 0.282, txt, 9.2, G, False, "center")
        for j, (name, title, col) in enumerate(METHODS):
            z = focus.loc[(key, name)]
            yy = 0.232 - 0.045 * j
            if i == 0:
                label(0.045, yy, title, 10.1, col, True)
            label(x, yy, f"{int(z.positive)} / {int(z.n)}", 10.6, col, True, "center")
    line(0.109)
    label(
        0.045,
        0.077,
        "Lung data compare ciliated with basal cells in the same person. The time course compares day 28 with day 0. Four folds, two seeds.",
        8.9,
        G,
    )
    label(
        0.045,
        0.035,
        "DiffLab   /   GEO GSE137557, GSE136831 and GSE5264   /   CELLxGENE, Rustam et al.   /   RNA differences only",
        8.7,
        G,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", metadata={"Software": "DiffLab"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    img = draw()
    dest = HERE / "transfer.png"
    if p.parse_args().write:
        dest.write_bytes(img)
    else:
        assert dest.read_bytes() == img
