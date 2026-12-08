"""Freeze rankings and five-slot choices using only the development donor's scores."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from chemistry import features, split, structure_predictions
from fit_growth import SPEC_FILE
from library import HERE, matches, paired, source, write_table

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate
from redraw import draws

PRETRAINED = ["primary", "challenger", "empirical", "worst_human", "a549"]


def conditional(samples, a, targets):
    standard = (targets - a["mean"][:-1]) / a["sd"][:-1]
    response = samples[:, -1].astype(float) * a["sd"][-1] + a["mean"][-1]
    coords = samples[:, :-1].astype(float)
    return np.array(
        [
            np.average(
                response, weights=allocate(-((coords - x) ** 2).sum(axis=1), 128)
            )
            for x in standard
        ]
    )


def scaffold_models(d, bits, replay):
    spec = json.loads(SPEC_FILE.read_bytes())
    blocks = []
    for fold in range(5):
        held = d.fold.eq(fold)
        raw, digest, x = split(d, bits, fold)
        predictions = {} if replay else structure_predictions(d, bits, fold)
        for variant in spec["variants"]:
            bystep = {}
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                ) as a:
                    assert str(a["input_sha256"]) == digest
                    np.testing.assert_array_equal(a["mean"], raw.mean(axis=0))
                    if replay:
                        old, new = draws(a, spec, variant, seed)
                        samples = {"3000": old, "fresh": new}
                    else:
                        samples = {str(k): a[f"draws_{k}"] for k in (750, 1500, 3000)}
                    for step, pts in samples.items():
                        bystep.setdefault(step, []).append(conditional(pts, a, x))
            predictions.update(
                {f"growth_{variant}_{k}": np.mean(v, axis=0) for k, v in bystep.items()}
            )
        blocks.append(pd.DataFrame(predictions, index=d.index[held]))
    return pd.concat(blocks).sort_index()


def panels(cache, df):
    m = matches(cache)
    exact = m[m.match.eq("exact")]
    exact_panel = df.loc[sorted(exact.drug.unique())].copy()
    exact_panel["donor1"] = paired(cache, "1", exact)
    full = source(cache, "1").set_index("entry").z.to_frame("donor1")
    return {
        "matched": df,
        "with_a549": df[df.a549.notna()],
        "exact": exact_panel,
        "library": full,
    }


def shortlist(panels):
    rows = []
    for name, frame in panels.items():
        for method in frame.columns.difference(["fold", "scaffold"]):
            if frame[method].isna().any():
                continue
            # Stable name ordering breaks equal-score ties in these sorted frames.
            ordered = frame.sort_index()[method].sort_values(
                ascending=False, kind="stable"
            )
            for place, (drug, score) in enumerate(ordered.iloc[:5].items(), 1):
                rows.append((name, method, place, drug, score))
    return pd.DataFrame(
        rows, columns=["panel", "method", "place", "name", "prediction"]
    )


def predict(cache, replay, write):
    torch.set_num_threads(1)
    d, bits = features(cache)
    models = scaffold_models(d, bits, replay)
    if replay:
        original = pd.read_csv(HERE / "forecasts.csv").set_index("drug").sort_index()
        for name in models.filter(regex="3000$"):
            np.testing.assert_allclose(
                models[name], original[name], rtol=1e-10, atol=1e-10
            )
        write_table("fresh.csv", models.filter(regex="fresh$").reset_index(), write)
        return
    df = d.join(models)
    write_table("forecasts.csv", df.reset_index(), write)
    p = panels(cache, df)
    write_table(
        "library_development.csv", p["library"].sort_index().reset_index(), write
    )
    write_table("choices.csv", shortlist(p), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--replay", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.replay, a.write)
