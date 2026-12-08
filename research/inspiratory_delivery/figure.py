"""Show which arm caused the transfer error and the time course of the trial contrast."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from source import HERE


def figure(write):
    trial = pd.read_csv(HERE / "replication.csv").set_index("endpoint")
    frozen = pd.read_csv(HERE / "forecasts.csv")
    row = frozen[
        (frozen.method == "primary_3000")
        & (frozen.metric == "mean_ml")
        & (frozen.last_bin_fraction == 0.75)
    ].iloc[0]
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
        }
    )
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10.5, 4.7), gridspec_kw={"width_ratios": [1, 1.32]}
    )
    x = np.arange(2)
    for dx, source, lab, color in [
        (-0.18, row, "Frozen forecast", "#447994"),
        (0.18, trial.loc["day85"], "Measured day 85", "#b9572b"),
    ]:
        v = source[["tiotropium", "revefenacin"]].to_numpy(float)
        bars = a.bar(x + dx, v, 0.33, label=lab, color=color)
        a.bar_label(bars, labels=[f"{i:.0f}" for i in v], padding=3)
    a.set_xticks(x, ["Tiotropium\ndry powder", "Revefenacin\nnebulized"])
    a.set_ylim(0, 135)
    a.set_ylabel("Mean change in trough FEV₁ (mL)")
    a.set_title("Airflow change by treatment", loc="left", fontweight="bold")
    a.legend(frameon=False, loc="upper left", fontsize=9)
    a.grid(axis="y", alpha=0.17)
    points = [
        ("Earlier subgroup · day 29", 49.1, 6.3, 91.9),
        ("ParticleGAN forecast", row.difference, None, None),
    ]
    for day in [30, 60, 85]:
        t = trial.loc[f"day{day}"]
        points.append((f"Replication · day {day}", t.estimate, t.ci_low, t.ci_high))
    for i, (name, value, low, high) in enumerate(points):
        color = "#447994" if i < 2 else "#b9572b"
        if low is not None:
            b.errorbar(
                value,
                i,
                xerr=[[value - low], [high - value]],
                fmt="o",
                color=color,
                capsize=4,
            )
        else:
            b.plot(value, i, marker="D", color=color)
    b.axvline(0, color="#555", lw=1, ls="--")
    b.set_yticks(range(len(points)), [s[0] for s in points])
    b.set_ylim(4.65, -0.7)
    b.set_xlim(-70, 103)
    b.set_title("Nebulizer minus dry powder", loc="left", fontweight="bold")
    b.set_xlabel("Difference in mean change (mL)")
    b.grid(axis="x", alpha=0.17)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.17, top=0.89, wspace=0.64)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=145, facecolor="white")
    plt.close(fig)
    path = HERE / "airflow_transfer.png"
    if write:
        path.write_bytes(buf.getvalue())
    elif path.read_bytes() != buf.getvalue():
        raise ValueError("Figure differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    figure(p.parse_args().write)
