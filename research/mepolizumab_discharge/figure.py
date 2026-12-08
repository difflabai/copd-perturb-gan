"""Plot observed maintenance benefits and time before readmission or death at discharge."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from source import ROOT, read


def figure():
    maintenance = read("evaluation.csv")
    weeks = sorted({int(r["week"]) for r in maintenance})
    rows = [r for r in maintenance if r["method"] == "constant_hazard"]
    observed = [(float(r["placebo"]) - float(r["active"])) * 100 for r in rows]
    fig, (first, second) = plt.subplots(1, 2, figsize=(11.2, 4.8), layout="constrained")
    first.plot(weeks, observed, "o-", color="#193c66", label="MATINEE observed")
    for name, label, color in (
        ("constant_hazard", "Constant hazard", "#177a65"),
        ("primary", "ParticleGAN", "#ae591f"),
    ):
        rows = [
            r
            for r in maintenance
            if r["method"] == name
            and r["repeat"] == "0"
            and r["seed"] in ("mean", "na")
            and r["updates"] in ("0", "3000")
        ]
        first.plot(
            weeks,
            [
                (float(r["forecast_placebo"]) - float(r["forecast_active"])) * 100
                for r in rows
            ],
            "o--",
            label=label,
            color=color,
        )
    first.set(
        xlabel="Weeks of maintenance treatment",
        ylabel="First exacerbations avoided per 100 patients",
        title="Stable COPD · first moderate or severe flare-up",
    )
    first.legend(frameon=False, loc="upper left")
    discharge = read("discharge_survival.csv")
    t = [int(r["week"]) for r in discharge]
    for key, label, color in (
        ("placebo", "Placebo", "#193c66"),
        ("mepolizumab", "Mepolizumab", "#ae591f"),
    ):
        second.plot(
            t,
            [float(r[key + "_event_free"]) * 100 for r in discharge],
            "o-",
            label=label,
            color=color,
        )
    second.set(
        xlabel="Weeks since discharge",
        ylabel="Alive without a first readmission (%)",
        ylim=(0, 104),
        title="After discharge · any readmission or death",
    )
    second.legend(frameon=False)
    for ax in (first, second):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.19)
        ax.set_axisbelow(True)
    out = BytesIO()
    fig.savefig(out, format="png", dpi=150)
    plt.close(fig)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "trial_outcomes.png"
    rendered = figure()
    if parser.parse_args().write:
        path.write_bytes(rendered)
    else:
        assert path.read_bytes() == rendered, path
