"""Recover the same parent and cell-line measurements from both PRISM phases."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import RDLogger

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "molecular_counterscreen"))
from extract import STUDY, identity, source


def read_stage(cache, stage, parents):
    matrix_file, drugs_file, lines_file = source(cache, stage)
    drugs = pd.read_csv(drugs_file).query("dose == 2.5").copy()
    drugs["point"] = [identity(s)[0] for s in drugs.smiles]
    drugs = drugs[drugs.point.isin(parents)].set_index(
        "column_name", verify_integrity=True
    )
    cells = pd.read_csv(lines_file).set_index("row_name", verify_integrity=True)
    tissue = (
        cells.ccle_name.eq("A549_LUNG")
        if STUDY == "copd"
        else cells.secondary_tissue.eq("osteosarcoma")
    )
    cells = cells[cells.passed_str_profiling.eq(True) & tissue]
    if cells.depmap_id.isna().any() or not cells.depmap_id.is_unique:
        raise ValueError("Ambiguous cell identity")
    values = pd.read_csv(matrix_file, index_col=0)
    shared = cells.index.intersection(values.index)
    values = values.loc[shared, drugs.index].T.groupby(drugs.point).median()
    values.columns = pd.Index(cells.loc[shared, "depmap_id"], name="line")
    return values.stack().rename(stage)


def recover(cache, out):
    RDLogger.DisableLog("rdApp.warning")
    panel = pd.read_csv(ROOT.parent / "assay_clearance/external_inputs.csv").set_index(
        "point", verify_integrity=True
    )
    samples = (
        pd.concat(
            [
                read_stage(cache, stage, set(panel.index))
                for stage in ("primary", "secondary")
            ],
            axis=1,
            join="inner",
        )
        .dropna()
        .sort_index()
    )
    n = samples.groupby("point").size()
    enough = 1 if STUDY == "copd" else 3
    samples = samples[
        samples.index.get_level_values("point").isin(n.index[n >= enough])
    ]
    if not np.isfinite(samples).all().all() or samples.empty:
        raise ValueError("Missing finite pairs")
    h = samples.groupby("point").median().join(panel[["name", "scaffold"]])
    h["lines"] = samples.groupby("point").size()
    h["proxy"] = h.primary + 1
    h["target"] = h.secondary + 1
    out.mkdir(parents=True, exist_ok=True)
    samples.reset_index().to_csv(
        out / "line_pairs.csv", index=False, float_format="%.12g"
    )
    h.reset_index().to_csv(out / "pairs.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--out", type=Path, default=ROOT)
    args = p.parse_args()
    recover(args.cache, args.out)
