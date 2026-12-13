"""Trace input dependence of the fixed rankings. No learning or reselection."""

import argparse
from dataclasses import replace

import numpy as np
import pandas as pd

# isort: off
from within_data import TASKS, TEST, batch, folder, read, save
from within_choose import GAME, PRIMARY, RIDGE, W
from within_results import locked
from forecast import ASSAY, BASE, CHEM, MAIN, NOPRO, OBS, PREFIX, STATE
from fitness import BASIC

# Remove all mixed scores containing each input as well as its direct score.
CELL = (PREFIX, NOPRO, STATE, OBS, MAIN)
ENCODERS = (CHEM, ASSAY, BASE, NOPRO, OBS, MAIN)
MASKS = {
    "full": (),
    "no_state": (STATE, MAIN),
    "no_cellgemma": CELL,
    "no_assay_networks": (ASSAY, BASE, NOPRO, OBS, MAIN),
    "no_chemberta": (CHEM, BASE, NOPRO, OBS, MAIN),
    "no_neural_forecasts": tuple(dict.fromkeys(CELL + ENCODERS)),
    "no_early": (),
    "no_similarity_to_picks": (),
}


def restrict(p, w, key):
    if p.y is not None:
        raise ValueError("Outcomes must not enter the input check")
    x = p.x.copy()
    v = w.copy()
    dropped = [BASIC.index(feature) for feature in MASKS[key]]
    if dropped:
        x[:, dropped] = 0.0
        x[:, 13] = np.delete(p.x[:, :11], dropped, axis=1).std(1)
    if key == "no_early":
        x[:, 14] = 0.0
    if key == "no_similarity_to_picks":
        v[-1] = 0.0
    return replace(p, x=x), v


def selections(d):
    original, _ = locked(d)
    p = batch(d, TEST)
    path = folder(d)
    params = read(path / "settings.csv").set_index("method", verify_integrity=True)
    records = []
    for method in [RIDGE, PRIMARY, PRIMARY + " (251)", GAME, GAME + " (251)"]:
        if method not in original:  # failed run
            continue
        w = params.loc[method, W].to_numpy(float)
        for key in MASKS:
            q, v = restrict(p, w, key)
            ids = q.ids[q.order(v)].tolist()
            archived = method if key == "full" else method + " / " + key
            if archived in original and ids != original[archived]:
                raise ValueError("Changed previously recorded choices")
            for rank, ident in enumerate(ids, 1):
                records.append(
                    {
                        "method": method,
                        "inputs": key,
                        "rank": rank,
                        "id": ident,
                        "original": ident in original[method],
                    }
                )
    return pd.DataFrame(records)


def run(d, write):
    root = folder(d)
    lists = selections(d)
    obs = read(root.parent / "measured.csv")
    v = lists.merge(
        obs[["id", "group", "outcome", "warning"]], on="id", how="left", validate="m:1"
    )
    if v.outcome.isna().any() or v.duplicated(["method", "inputs", "id"]).any():
        raise ValueError("Unmatched or repeated entry")
    summary = []
    for (m, k), a in v.groupby(["method", "inputs"], sort=False):
        hits = a[a.outcome.eq("pass")]
        summary.append(
            {
                "method": m,
                "inputs": k,
                "shared": int(a.original.sum()),
                "hits": len(hits),
                "families": hits.group.nunique(),
                "warnings": int(a.warning.sum()),
                "unknown": int(a.outcome.eq("unknown").sum()),
                "success": " | ".join(hits.id),
            }
        )
    save(root / "input_lists.csv", v, write)
    save(root / "input_checks.csv", pd.DataFrame(summary), write)
    print(d, len(summary), "lists", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for project in TASKS:
        run(project, args.write)
