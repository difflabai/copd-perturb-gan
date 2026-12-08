"""Plot the two measured changes in the same people."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from cohort import HERE


def render(write):
    d = pd.read_csv(HERE / "paired.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.5), layout="constrained")
    ax.axvline(30, color="#4f6372", linestyle="--", linewidth=1.2)
    ax.axhline(5, color="#4f6372", linestyle="--", linewidth=1.2)
    ax.axhline(0, color="#a8b1b6", linewidth=0.8)
    for rose, color, shape, label in [
        (False, "#14688a", "o", "CO₂ rise <5 mmHg or a fall"),
        (True, "#ad4b21", "^", "CO₂ rise ≥5 mmHg"),
    ]:
        sub = d[d.co2_rise_mmhg.ge(5).eq(rose)]
        ax.scatter(
            sub.walk_gain_m,
            sub.co2_rise_mmhg,
            color=color,
            marker=shape,
            label=label,
            s=55,
            zorder=3,
            edgecolor="white",
            linewidth=0.6,
        )
    ax.set_title(
        "Walking and morning capillary CO₂ after a ventilation mode switch",
        loc="left",
        fontsize=13,
        pad=12,
    )
    ax.set_xlabel("Change in six-minute walk distance (m)")
    ax.set_ylabel("Change in morning capillary CO₂ (mmHg)")
    ax.spines[["right", "top"]].set_visible(False)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.17),
        ncol=2,
        frameon=False,
        fontsize=9,
    )
    out = BytesIO()
    fig.savefig(out, format="png", dpi=145)
    plt.close(fig)
    path = HERE / "walking_and_co2.png"
    if write:
        path.write_bytes(out.getvalue())
    elif path.read_bytes() != out.getvalue():
        raise AssertionError(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    render(parser.parse_args().write)
