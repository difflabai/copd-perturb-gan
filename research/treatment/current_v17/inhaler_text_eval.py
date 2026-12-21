"""Count every order among equivalent SMILES, keeping each chemical input fixed."""

import argparse
import itertools

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_text_infer as x
    from inhaler_text_infer import HERE, P, panel, publish, rank, stamp
require_local(x, rank, panel)
BD, FF, FP = panel.BD, panel.FF, panel.FP
SCENARIOS = {
    "main": ("main",),
    "22R": ("22R",),
    "22S": ("22S",),
    "equal": ("22R", "22S"),
}
FILES = ("values", "ranges", "frequency", "changing_one")
SUMMARY = P / "result.json"


def choose(a):
    if a.ndim != 2 or a.shape[1] != 3 or not np.isfinite(a).all():
        raise ValueError("Expected three scores")
    ordered = a if rank.ASCENDING else -a
    # Alphabetical columns resolve any equal values. Retain the number of ties separately.
    v = np.sort(ordered, axis=1)
    return np.argmin(ordered, axis=1), v[:, 1] - v[:, 0]


def analyse(t):
    keys = [BD, FF, FP]
    if (
        not t.smiles.is_unique
        or not t.key.is_unique
        or len(t) != 35
        or t.inchikey.nunique() != 5
        or sorted(keys, key=panel.IDS.get) != keys
    ):
        raise ValueError("Review panel")
    ranges = []
    freq = []
    moves = []
    fields = [*x.TYPES, "score"] if x.BONE else ["score"]
    for field in fields:
        scores = {}
        for (k, form), g in t.groupby(["molecule", "form"], sort=True):
            g = g.sort_values("version")
            if (
                list(g.version) != list(range(7))
                or g.inchikey.nunique() != 1
                or g.tokens.nunique() != 1
            ):
                raise ValueError("Unexpected spelling or length")
            s = g[field].to_numpy(float)
            scores[k, form] = s
            ranges.append(
                {
                    "field": field,
                    "id": k,
                    "drug": panel.IDS[k],
                    "form": form,
                    "strings": len(s),
                    "tokens": g.tokens.iloc[0],
                    "original": s[0],
                    "mean": s.mean(),
                    "minimum": s.min(),
                    "maximum": s.max(),
                    "span": s.max() - s.min(),
                }
            )
        for name, forms in SCENARIOS.items():
            parts = [(BD, k) for k in forms] + [(FF, "main"), (FP, "main")]
            versions = np.array(list(itertools.product(range(7), repeat=len(parts))))
            vals = np.column_stack(
                [scores[k][versions[:, j]] for j, k in enumerate(parts)]
            )
            matrix = np.column_stack([vals[:, : len(forms)].mean(axis=1), vals[:, -2:]])
            best, gap = choose(matrix)
            mean, gap_mean = choose(matrix.mean(axis=0, keepdims=True))
            if np.any(versions[0]) or len(best) != 7 ** len(parts):
                raise ValueError("Incomplete combinations")
            for j, k in enumerate(keys):
                freq.append(
                    {
                        "field": field,
                        "form": name,
                        "id": k,
                        "drug": panel.IDS[k],
                        "canonical": j == best[0],
                        "canonical_margin": gap[0],
                        "mean_pick": j == mean[0],
                        "mean_score": matrix[:, j].mean(),
                        "mean_margin": gap_mean[0],
                        "wins": sum(best == j),
                        "orders": len(best),
                        "ties": sum(gap == 0),
                        "changes": sum(best != best[0]),
                    }
                )
            for i, (k, form) in enumerate(parts):
                ix = np.flatnonzero(
                    (versions[:, i] > 0) & (np.count_nonzero(versions, axis=1) == 1)
                )
                if len(ix) != 6:
                    raise ValueError("Expected six substitutions")
                for j in ix:
                    moves.append(
                        {
                            "field": field,
                            "form": name,
                            "changed": k,
                            "component": form,
                            "version": versions[j, i],
                            "original": keys[best[0]],
                            "new": keys[best[j]],
                            "margin": gap[j],
                            "flipped": best[0] != best[j],
                        }
                    )
    return pd.DataFrame(ranges), pd.DataFrame(freq), pd.DataFrame(moves)


def receipt():
    paths = [
        x.RECEIPT,
        x.PREP,
        rank.LOCK,
        HERE / "inhaler_text_eval.py",
        *[P / (k + ".csv") for k in FILES],
    ]
    return {str(p.relative_to(HERE)): stamp(p) for p in paths}


def run(check):
    _, _, picks = rank.frozen()
    v = x.checked()
    r, f, m = analyse(v)
    for form in ["main", "22R", "22S"]:
        saved = picks[
            (picks.nm == 1000)
            & (picks.label == "named")
            & (picks.form == form)
            & (picks.method == rank.MAIN)
        ]
        if (
            f.query("field=='score' and form==@form and canonical").id.item()
            != saved.molecule.item()
        ):
            raise ValueError("Different original choice")
    for k, g in zip(FILES, [v.drop(columns=["smiles"]), r, f, m], strict=True):
        publish(P / (k + ".csv"), g, check)
    publish(SUMMARY, receipt(), check)
    print(
        f.query("field=='score'")
        .pivot(index="form", columns="id", values="wins")
        .to_string()
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
