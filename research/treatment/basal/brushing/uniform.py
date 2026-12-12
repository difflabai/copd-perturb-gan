"""After the short comparison, separate the offset from the relative pattern."""

import argparse

import numpy as np
import pandas as pd

from transfer import HERE, REF, SCALES, Q, clinical, comparison, publish, ranks


def check(prefix):
    x = pd.read_csv(HERE / (prefix + "mean.csv"), index_col="gene")
    trial = clinical()
    rows = []
    for scope, t in [("all", trial), ("resolved", trial.loc[trial.separable])]:
        for s in SCALES:
            y = t[s].values
            z = y - y.mean()
            offset = comparison(np.ones_like(y), y)
            scores = []
            for name, col in x.items():
                u = col.loc[t.index].values
                own = u - col[REF]
                centered = u - u.mean()
                np.testing.assert_allclose(centered, own - own.mean(), atol=1e-10)
                scores.append(
                    {
                        "panel": scope,
                        "trial_scale": s,
                        "name": name,
                        "uniform_positive": offset["cosine"],
                        "uniform_same": offset["same_sign"],
                        "gapdh_only": comparison(np.full_like(y, -col[REF]), y)[
                            "cosine"
                        ],
                        "pattern": comparison(centered, z)["cosine"],
                        "corrected": comparison(own, y)["cosine"],
                    }
                )
            for d, (r, n) in zip(
                scores, ranks(np.array([k["pattern"] for k in scores])), strict=True
            ):
                rows.append({**d, "pattern_rank": r, "ties": n})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--long", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    prefix = "long_" if args.long else "short_"
    out = check(prefix)
    print(out.loc[out.name == Q].round(4).to_string(index=False))
    publish({prefix + "uniform": out}, args.write)
