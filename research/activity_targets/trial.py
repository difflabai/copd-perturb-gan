"""Verify reported trial anchors and bound the joint patient outcome across missing records."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests
from source import HERE, design, save
from statsmodels.stats.proportion import confint_proportions_2indep

ARTICLE = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/PMC12746748/unicode"
HASH = "a77b3563bab81eb9da6e2a1cb4b448e9237b6622728afe8f9e2b646230daa529"


def tables(cache):
    path = cache / "article.json"
    cache.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        r = requests.get(ARTICLE, timeout=30)
        r.raise_for_status()
        path.write_bytes(r.content)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASH
    content = json.loads(path.read_bytes())[0]["documents"][0]["passages"]
    return [p["text"] for p in content if p["infons"].get("type") == "table"]


def compare(cache, write):
    tb = tables(cache)
    assert "Intervention\t20\t18\t38" in tb[1] and "Control\t12\t23\t35" in tb[1]
    assert "350.3\t−405.4, 801.9" in tb[2] and "−402.1\t−1063.0, 943.2" in tb[2]
    assert "639.7\t21.1, 1060" in tb[2] and "0\t−3.0, 1.0" in tb[3]
    d = design()
    bounds = pd.read_csv(HERE / "plot_bounds.csv")
    results = []
    for margin, group in bounds.groupby("margin_steps"):
        for row in group.itertuples():
            n = row.with_outcome
            intervention = row.arm == "Interv"
            randomized = 41 if intervention else 39
            # Both medians are below 600 and both upper quartiles exceed 600.
            low = max(row.lower_gain_count, n // 4)
            high = min(row.upper_gain_count, n // 2)
            results.append(
                {
                    "margin_steps": margin,
                    "arm": row.arm,
                    "measured": n,
                    "randomized": randomized,
                    "gain_lower": low,
                    "gain_upper": high,
                    "including_missing_lower": low,
                    "including_missing_upper": high + randomized - n,
                }
            )
    save(pd.DataFrame(results), "trial_gain_bounds.csv", write)
    event = d.gain >= 600
    cat = d.cat_post <= d.cat_pre - 2
    joint = (event & cat).sum()
    # The reported treated-arm median limits how many others can have a 600-step gain.
    max_gain = 38 // 2
    max_joint = joint + min(38 - len(d), max_gain - event.sum())
    lo, hi = confint_proportions_2indep(20, 38, 12, 35, method="newcomb")
    save(
        pd.DataFrame(
            [
                {
                    "measured_treated": 38,
                    "exact_pairs": len(d),
                    "known_joint": joint,
                    "max_joint_measured": max_joint,
                    "max_joint_randomized": max_joint + 3,
                    "achieved_difference": 20 / 38 - 12 / 35,
                    "difference_low": lo,
                    "difference_high": hi,
                    "achieved_difference_worst_missing": 20 / 41 - 16 / 39,
                    "achieved_difference_best_missing": 23 / 41 - 12 / 39,
                }
            ]
        ),
        "trial_review.csv",
        write,
    )


def plot(write):
    d = design()
    x = d.gain
    y = d.cat_post - d.cat_pre
    reached = d.steps_post >= d.target
    fig, ax = plt.subplots(figsize=(8.4, 4.6), layout="constrained")
    for m, label, color, marker in [
        (reached, "Met assigned target", "#177b71", "o"),
        (~reached, "Missed assigned target", "#705185", "s"),
    ]:
        ax.scatter(
            x[m],
            y[m],
            s=53,
            marker=marker,
            color=color,
            edgecolor="white",
            lw=0.65,
            label=label,
            zorder=3,
        )
    ax.axvline(600, color="#59636a", ls="--", lw=1)
    ax.axhline(-2, color="#59636a", ls="--", lw=1)
    ax.set(
        title="Six-month walking and health-status changes",
        xlabel="Change in measured daily steps (more is better)",
        ylabel="Change in COPD Assessment Test (lower is better)",
    )
    ax.legend(frameon=False, loc="upper left")
    ax.text(
        0.99,
        0.04,
        "Gained ≥600 steps and improved CAT ≥2 points: 0 of 24",
        transform=ax.transAxes,
        ha="right",
        fontsize=9,
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(y=0.2)
    b = BytesIO()
    fig.savefig(b, format="png", dpi=145, metadata={"Software": "Matplotlib"})
    plt.close(fig)
    path = HERE / "walking_and_symptoms.png"
    if write:
        path.write_bytes(b.getvalue())
    elif path.read_bytes() != b.getvalue():
        raise AssertionError("Chart changed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    compare(a.cache, a.write)
    plot(a.write)
