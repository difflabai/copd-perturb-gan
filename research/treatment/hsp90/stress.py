"""Pinpoint the contribution of heat-shock genes without reassigning donor pairs."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from curve_input import panel, raw_curve
from evaluate import d, observed, locked
from airway_input import matrix, arm, HERE, save
from paired_stats import unit
from tissue import SAMPLES, ACTIVE
# isort: on


def masks(genes):
    pair = genes.isin(["HSPA1A", "DNAJB1"])
    test = genes.str.startswith(("HSP", "DNAJ"))
    if pair.sum() != 2 or test.sum() != 10:
        raise ValueError("Unexpected stress symbols")
    return {
        "all": np.ones(len(genes), dtype=bool),
        "drop two": ~pair,
        "drop ten": ~test,
    }


def cultures(data, cols):
    x = np.log2(1 + matrix(data / "hsp90", True))
    genes = cols.intersection(x.columns)
    if len(genes) != 971:
        raise ValueError("Landmarks")
    z = x[genes]
    shifts = {
        k: (arm(z, b, h) - arm(z, b, l)).values for k, (b, h, l) in SAMPLES.items()
    }
    return shifts, genes


def leave_one(a, b):
    """Each coordinate removed in turn. Recenter and renormalize from sufficient statistics."""
    z = unit(a)
    y = unit(b)
    factor = len(z) / (len(z) - 1)
    cross = (y @ z)[:, None] - factor * y * z
    base = np.sqrt((1 - factor * z**2) * (1 - factor * y**2))
    return cross / base


def diagnostic(a, b, genes):
    keep = masks(genes)
    prod = unit(a) * unit(b)
    leave = leave_one(a, b)
    raw = prod.sum(1)
    mu = raw.mean()
    means = leave.mean(0)
    influence = prod.mean(0)
    strongest = int(np.argmax(np.abs(influence)))
    biggest = int(np.argmax(np.abs(means - mu)))
    rows = []
    for subset, ix in keep.items():
        s = unit(b[:, ix]) @ unit(a[ix])
        rows.append(
            dict(
                features=subset,
                n=int(ix.sum()),
                mean=s.mean(),
                positive=int((s > 0).sum()),
                omit_low=((s.sum() - s) / 7).min(),
                omit_high=((s.sum() - s) / 7).max(),
                omit_fifth=np.delete(s, 4).mean(),
                dropped_contribution=influence[~ix].sum(),
                **{f"pair_{i + 1}": value for i, value in enumerate(s)},
            )
        )
    return rows, {
        "highest": genes[strongest],
        "product": influence[strongest],
        "largest_change": genes[biggest],
        "after_drop": means[biggest],
        "min_single": means.min(),
        "max_single": means.max(),
        "min_positive": int((leave > 0).sum(0).min()),
    }


def main(data, write):
    _, labels, _, _ = locked()
    high = observed(labels, False, False)["target"]
    info, x = raw_curve(panel(), False, False)
    human, genes = cultures(data, x.columns)
    low = info[info.key.isin(d.PAIR)].copy()
    curves = low[["key", "name", "pert_dose", "sig_id"]].sort_values(
        ["key", "pert_dose", "sig_id"]
    )
    cases = []
    for r in curves.itertuples():
        cases.append((r.name, r.pert_dose, r.sig_id, x.loc[r.sig_id, genes].values))
    for k in d.PAIR:
        cases.append((labels.at[k, "name"], 10, "pooled", high.loc[k, genes].values))
    scores = []
    influence = []
    for name, level, sig, profile in cases:
        for state, v in human.items():
            ref = {"name": name, "dose": level, "run": sig, "state": state}
            rows, point = diagnostic(profile, v, genes)
            scores.extend(ref | item for item in rows)
            influence.append(ref | point)
    z = pd.DataFrame(scores)
    u = pd.DataFrame(influence)
    print(
        z[(z.name == "biib021") & (z.state == ACTIVE)][
            [
                "dose",
                "features",
                "positive",
                "mean",
                "omit_low",
                "omit_high",
                "dropped_contribution",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print(
        u[(u.name == "biib021") & (u.state == ACTIVE)].round(4).to_string(index=False)
    )
    save(HERE / "stress.csv", z, write)
    save(HERE / "influence.csv", u, write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    main(args.data, args.write)
