"""How measured growth and donor variation change interpretation of RNA hits."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
PRISM = "PRISM secondary"
DARK = "#132f45"
GREY = "#446278"
LAB = {
    "linsitinib": "Linsitinib",
    "luminespib": "Luminespib",
    "biib021": "BIIB021",
    "chembl217354": "TW-37",
    "dactolisib": "Dactolisib",
    "midostaurin": "Midostaurin",
    "azd-8055": "AZD8055",
    "vistusertib": "Vistusertib",
}
ORDER = list(LAB)


def chart():
    t = (
        pd.read_csv(HERE / "dose/decision.csv")
        .set_index("name", verify_integrity=True)
        .loc[ORDER]
    )
    r = pd.read_csv(HERE / "dose/two_doses.csv")
    f = pd.read_csv(HERE.parent / "cessation/clinical.csv")
    df = f[(f.group == "COPD") & f.adjusted & f.featured].set_index(
        ["name", "level"], verify_integrity=True
    )
    if not (t.decision == "drop").all() or len(df) != 14:
        raise ValueError("Recheck chart labels")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "text.color": DARK,
            "axes.unicode_minus": True,
        }
    )
    fig = plt.figure(figsize=(12.4, 7.15), dpi=150)
    fig.text(
        0.04,
        0.932,
        "What survived a second look at eight RNA hits?",
        fontsize=20,
        fontweight="bold",
    )
    fig.text(
        0.04,
        0.887,
        "Each drug cleared the RNA threshold at two concentrations. All eight raised at least one growth concern in follow-up.",
        fontsize=11,
        color=GREY,
    )
    fig.text(
        0.04,
        0.813,
        "Relative growth signal (% of control)",
        fontsize=12,
        fontweight="bold",
    )
    fig.text(
        0.555,
        0.813,
        "Later lung function in 49 people with COPD",
        fontsize=12,
        fontweight="bold",
    )
    fig.text(
        0.04, 0.78, "A549, except the last row which uses a panel median.", color=GREY
    )
    fig.text(
        0.555,
        0.78,
        "FEV₁ slope per SD of similarity to the drug response (mL/year)",
        color=GREY,
    )
    ax = fig.add_axes([0.04, 0.233, 0.474, 0.47], xlim=(-2.35, 5), ylim=(7.6, -0.6))
    ax.axis("off")
    columns = [
        ("CTRP", 1.0, "CTRP"),
        (PRISM, 0.15625, "PRISM"),
        (PRISM, 0.625, "PRISM"),
        (PRISM, 2.5, "PRISM"),
        (PRISM, 10.0, "PRISM"),
    ]
    for i, (study, level, screen) in enumerate(columns):
        ax.text(
            i + 0.5,
            -0.84,
            screen,
            ha="center",
            fontweight="bold",
            color=GREY,
            fontsize=8.4,
        )
        ax.text(
            i + 0.5, -0.53, f"{level:.3g} µM", ha="center", color=GREY, fontsize=8.4
        )
    for j, (name, entry) in enumerate(t.iterrows()):
        ax.text(-2.34, j + 0.17, LAB[name], fontsize=10, fontweight="bold", va="center")
        for i, (study, level, _) in enumerate(columns):
            cur = r[(r.key == entry.key) & (r.screen == study) & (r.anchor == level)]
            val = (
                cur["A549" if j < 7 else "panel"].iloc[0]
                if len(cur) == 1 and cur.identity.iloc[0] == "full"
                else np.nan
            )
            color = (
                "#edf2f5"
                if np.isnan(val)
                else "#993e22"
                if val <= 0.5
                else "#f3c49f"
                if val <= 0.8
                else "#d3eae4"
            )
            ax.add_patch(
                Rectangle((i + 0.02, j - 0.259), 0.96, 0.865, color=color, lw=0)
            )
            ax.text(
                i + 0.5,
                j + 0.16,
                "—" if np.isnan(val) else f"{val * 100:.1f}",
                color="white" if val <= 0.5 else DARK,
                fontweight="bold",
                va="center",
                ha="center",
                fontsize=9.2,
            )
    center = 7.6
    b = fig.add_axes([0.555, 0.233, 0.4, 0.47], xlim=(-40, 40), ylim=(center, -0.6))
    for spine in b.spines.values():
        spine.set_visible(False)
    b.set_yticks([])
    b.set_xticks([-40, -30, -20, -10, 0, 10, 20, 30, 40])
    b.tick_params(axis="x", color="white", labelcolor=GREY, labelsize=9)
    b.grid(axis="x", color="#e2eaed", lw=0.8)
    b.axvline(0, lw=1.4, c="#6b8394")
    for j, name in enumerate(ORDER[:-1]):
        b.axhline(j + 0.67, color="#e2eaed", lw=0.7)
        for k, y, col, marker in [
            ("target", j + 0.03, "#215787", "o"),
            ("lower", j + 0.33, "#873b8b", "D"),
        ]:
            a = df.loc[(name, k)]
            b.plot([a.lo, a.hi], [y, y], lw=1.55, color=col)
            b.plot([a.ml_year], [y], marker=marker, color=col, ms=4.3)
    b.plot([], [], marker="o", color="#215787", label="10 µM RNA")
    b.plot([], [], marker="D", color="#873b8b", label="1–1.2 µM RNA")
    b.legend(
        frameon=False,
        loc="upper left",
        bbox_to_anchor=(-0.02, 1.135),
        ncol=2,
        fontsize=9,
    )
    b.text(
        0,
        7.18,
        "THP1 bone proxy only",
        va="center",
        ha="center",
        color=GREY,
        bbox={"fc": "white", "ec": "none", "pad": 1.7},
    )
    for pos, col, txt in [
        (0.04, "#993e22", "≤50%"),
        (0.122, "#f3c49f", "50–80%"),
        (0.226, "#d3eae4", ">80%"),
        (0.308, "#edf2f5", "Missing or uncertain identity"),
    ]:
        fig.patches.append(
            Rectangle(
                (pos, 0.163), 0.013, 0.022, color=col, lw=0, transform=fig.transFigure
            )
        )
        fig.text(pos + 0.019, 0.166, txt, fontsize=8.4, color=GREY)
    fig.text(0.555, 0.145, "More loss", color=GREY, fontsize=9)
    fig.text(0.955, 0.145, "Less loss", ha="right", color=GREY, fontsize=9)
    fig.text(
        0.04,
        0.084,
        "Growth screens use cancer cell lines. Differences can reflect slower division, altered metabolism or cell loss. The two screens use different assays.",
        color=GREY,
        fontsize=9.3,
    )
    fig.text(
        0.04,
        0.048,
        "The lung study measured baseline RNA and later FEV₁. Nobody was assigned the drugs. All adjusted 95% intervals in the COPD subgroup cross zero.",
        color=GREY,
        fontsize=9.3,
    )
    buf = BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    d = HERE / "dose" / "growth.png"
    x = chart()
    if p.parse_args().write:
        d.write_bytes(x)
    if d.read_bytes() != x:
        raise ValueError("Chart mismatch")
