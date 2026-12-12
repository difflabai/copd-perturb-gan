"""Project locked basal forecasts and paired changes onto held-participant prognostic fits."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from nested import PENALTIES, PRIMARY, REPEATS, SEED, splitgrid
from participants import HERE, load, publish

BASAL = HERE.parent / "basal"
NAMES = [d["name"] for d in json.loads((BASAL / "panel.json").read_text())]


def weights(folder):
    x, c, y, _, t = load(folder)
    publish(t, False)
    choices = (
        pd.read_csv(HERE / "choices.csv")
        .query("panel=='transcriptome'")
        .set_index(["repeat", "fold"])
    )
    assert choices.index.is_unique and len(choices) == 5 * REPEATS
    values = {"tuned": {}, "fixed": {}}
    strata = (c.copd * 2 + c.current).to_numpy(dtype=int)
    for rep in range(REPEATS):
        cv = StratifiedKFold(5, shuffle=True, random_state=SEED + rep)
        for fold, (tr, te) in enumerate(cv.split(c, strata)):
            _, coefs, _ = splitgrid(
                {PRIMARY: x.to_numpy()},
                c.to_numpy(),
                y[:, None],
                tr,
                te,
                outer=True,
                main_only=True,
            )
            for tag, d in values.items():
                penalty = 1.0 if tag == "fixed" else choices.loc[(rep, fold), "penalty"]
                j = int(np.flatnonzero(PENALTIES == penalty)[0])
                d[(rep, fold)] = coefs[:, j]
    out = {k: pd.DataFrame(v, index=x.columns) for k, v in values.items()}
    publish(
        {
            "mean_weights": pd.DataFrame({k: v.mean(axis=1) for k, v in out.items()})
            .rename_axis("gene")
            .reset_index()
        },
        False,
    )
    return out


def cosine(a, b):
    """Columns of a and b are the signals and coefficient vectors on the common panel."""
    assert a.index.is_unique and b.index.is_unique
    shared = b.index.intersection(a.index)
    assert len(shared) > 0
    x = a.loc[shared].to_numpy(dtype=float)
    y = b.loc[shared].to_numpy(dtype=float)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    d = np.outer(np.linalg.norm(y, axis=0), np.linalg.norm(x, axis=0))
    out = np.divide(y.T @ x, d, where=d > 0, out=np.full(d.shape, np.nan))
    return pd.DataFrame(out, index=b.columns, columns=a.columns), len(shared)


def summarize(vectors, models):
    rows = []
    details = []
    for sources, expr in vectors.items():
        for name, w in models.items():
            scores, n = cosine(expr, w)
            ranks = scores.rank(ascending=False, axis=1)
            for key in scores.columns:
                v = scores[key]
                r = ranks[key]
                rows.append(
                    {
                        "source": sources,
                        "rule": name,
                        "comparison": key,
                        "genes": n,
                        "possible": len(v),
                        "defined": v.count(),
                        "positive": (v > 0).sum(),
                        "mean_cosine": v.mean(),
                        "lowest": v.min(),
                        "highest": v.max(),
                        "mean_rank": r.mean() if len(scores.columns) > 1 else np.nan,
                        "first": int((r == 1).sum())
                        if len(scores.columns) > 1
                        else np.nan,
                    }
                )
                for (repeat, fold), value in v.items():
                    details.append(
                        {
                            "source": sources,
                            "rule": name,
                            "comparison": key,
                            "repeat": repeat,
                            "fold": fold,
                            "cosine": value,
                            "rank": r.loc[(repeat, fold)]
                            if len(scores.columns) > 1
                            else np.nan,
                        }
                    )
    return pd.DataFrame(rows), pd.DataFrame(details)


def forecasts(root):
    result = {}
    x = pd.read_csv(root / "predicted.csv.gz", index_col="gene") / np.log(2.0)
    assert (
        len(x.columns) == 32 and x.index.is_unique and np.isfinite(x.to_numpy()).all()
    )
    for i in range(4):
        result[f"pair{i}"] = x[[f"pair{i}_{k}" for k in NAMES]].set_axis(NAMES, axis=1)
    return {"mean": sum(result.values()) / 4, **result}


def measured(folder):
    sys.path.insert(0, str(BASAL))
    from evaluate import experiment, versions

    versions()
    _, _, v, q, _, _ = experiment(folder)
    d = q - v
    assert len(d.columns) == 8 and np.isfinite(d.to_numpy()).all()
    return {
        "mean": d.mean(axis=1).to_frame("quercetin"),
        **{
            f"omit_{i}": d.drop(columns=[c]).mean(axis=1).to_frame("quercetin")
            for i, c in enumerate(d.columns, 1)
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument(
        "--full",
        action="store_true",
        help="After locking every ranking, include extended data and treated cultures.",
    )
    args = p.parse_args()
    models = weights(args.folder)
    cases = {"short": forecasts(BASAL)}
    if args.full:
        cases.update(
            {"long": forecasts(BASAL / "extended"), "culture": measured(args.folder)}
        )
    for source, panels in cases.items():
        s, d = summarize(panels, models)
        print(source, s.loc[s.source == "mean"].round(5).to_string(index=False))
        publish(
            {source + "_summary": s, source + "_folds": d},
            args.write and (not args.full or source != "short"),
        )
