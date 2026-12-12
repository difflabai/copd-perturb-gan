"""Test transfer of basal responses to trial brushings, without matching individuals."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from brush import publish

HERE = Path(__file__).resolve().parent
BASAL = HERE.parent
NAMES = [z["name"] for z in json.loads((BASAL / "panel.json").read_text())]
Q = "quercetin"
REF = "GAPDH"
TOL = 1e-12
SCALES = ("log_ratio", "scaled_change")


def clinical():
    x = pd.read_csv(HERE / "changes.csv", index_col="gene")
    assert len(x) == 13 and x.index.is_unique
    x = x.drop(index=["TGFB", "CXCL8"])
    assert set(x.loc[~x.separable].index) == {"ELF5", "VGLL1"}
    return x


def comparison(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    assert a.shape == b.shape and a.ndim == 1 and np.all(np.isfinite([a, b]))
    available = (abs(a) > TOL) & (abs(b) > TOL)
    same = int(np.sum(available & (np.sign(a) == np.sign(b))))
    usable = int(available.sum())
    scale = np.linalg.norm(a) * np.linalg.norm(b)
    return {
        "cosine": np.dot(a, b) / scale if scale > TOL else np.nan,
        "genes": len(a),
        "nonzero": usable,
        "same_sign": same,
        "opposite": usable - same,
        "missing_sign": len(a) - usable,
    }


def ranks(x):
    xf = x[np.isfinite(x)]
    out = []
    for v in x:
        if not np.isfinite(v):
            out.append((np.nan, 0))
        else:
            tied = int(np.sum(np.abs(xf - v) <= TOL))
            rank = np.sum(xf > v + TOL) + (1 + tied) / 2
            out.append((rank, tied))
    return np.array(out)


def test_panel(trial, effects, omit="none"):
    assert effects.index.is_unique and set(trial.index) <= set(effects.index)
    rows = []
    for sample, y in [("all", trial), ("resolved", trial.loc[trial.separable])]:
        for removed in ["none", *y.index]:
            ref = y if removed == "none" else y.drop(removed)
            x = effects.loc[ref.index]
            for use in (True, False):
                z = x.sub(effects.loc[REF], axis=1) if use else x
                for metric in SCALES:
                    rows.extend(
                        {
                            "panel": sample,
                            "omitted_gene": removed,
                            "omitted_person": omit,
                            "gapdh": use,
                            "trial_scale": metric,
                            "compound": name,
                            **comparison(v, ref[metric]),
                        }
                        for name, v in z.items()
                    )
    scores = pd.DataFrame(rows)
    if len(effects.columns) > 1:
        parts = []
        for _, sub in scores.groupby(
            ["panel", "omitted_gene", "gapdh", "trial_scale"], sort=False
        ):
            a, t = ranks(sub.cosine.values).T
            parts.append(
                sub.assign(rank=a, tie_size=t, ranked=sub.cosine.notna().sum())
            )
        scores = pd.concat(parts, ignore_index=True)
    return scores


def model(trial, root):
    data = pd.read_csv(root / "predicted.csv.gz", index_col="gene")
    assert data.index.is_unique and "CXCL8" not in data.index
    all_cols = [f"pair{i}_{n}" for i in range(4) for n in NAMES]
    assert list(data.columns) == all_cols and len(NAMES) == 8
    x = data.loc[[*trial.index, REF]] / np.log(2)
    assert np.isfinite(x.values).all()
    y = pd.DataFrame(
        {n: x[[f"pair{i}_{n}" for i in range(4)]].mean(axis=1) for n in NAMES}
    )
    scores = test_panel(trial, y)
    full = scores.loc[scores.omitted_gene.eq("none")].copy()
    by = ["panel", "gapdh", "trial_scale", "compound"]
    drops = (
        scores.loc[scores.omitted_gene.ne("none")]
        .groupby(by)["rank"]
        .agg(["min", "max", "count"])
    )
    full = full.join(drops, on=by)
    raw = x.copy()
    raw.index.name = "gene"
    return {
        "profiles": raw.reset_index(),
        "mean": y.rename_axis("gene").reset_index(),
        "sensitivity": scores,
        "ranks": full,
    }


def measured(trial, folder):
    # Reuse the outcome guard and paired probe/vehicle checks for the complete study.
    sys.path.insert(0, str(BASAL))
    from evaluate import experiment, versions

    versions()
    _, _, v, q, _, _ = experiment(folder)
    assert v.columns.equals(q.columns) and len(v.columns) == 8
    assert set(trial.index) | {REF} <= set(v.index)
    change = (q - v).loc[[*trial.index, REF]]
    assert np.isfinite(change.values).all()
    output = []
    means = []
    for i in range(9):
        x = change if i == 0 else change.drop(columns=[change.columns[i - 1]])
        label = "none" if i == 0 else f"omit_{i}"
        value = x.mean(axis=1).to_frame(Q)
        means.append(
            value.rename_axis("gene").reset_index().assign(omitted_person=label)
        )
        output.append(test_panel(trial, value, label))
    return {
        "culture": pd.concat(output, ignore_index=True),
        "culture_mean": pd.concat(means, ignore_index=True),
    }


def main(folder, long, write):
    trial = clinical()
    if folder is not None:
        if long:
            raise ValueError("The paired measurements are shared across lengths")
        tables = measured(trial, folder)
        s = tables["culture"]
        print(
            s.loc[(s.omitted_gene == "none") & (s.omitted_person == "none")]
            .round(3)
            .to_string(index=False)
        )
    else:
        tables = model(trial, BASAL / "extended" if long else BASAL)
        s = tables["ranks"]
        print(
            s.loc[
                (s.compound == Q) | (s["rank"] == 1),
                [
                    "panel",
                    "gapdh",
                    "trial_scale",
                    "compound",
                    "cosine",
                    "nonzero",
                    "same_sign",
                    "rank",
                    "tie_size",
                    "ranked",
                    "min",
                    "max",
                ],
            ]
            .round(3)
            .to_string(index=False)
        )
    prefix = "long_" if long else "short_" if folder is None else ""
    publish({prefix + k: v for k, v in tables.items()}, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--long", action="store_true")
    p.add_argument("--arrays", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.arrays, args.long, args.write)
