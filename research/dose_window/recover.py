"""Extract complete, same-lineage concentration series from the published PRISM release."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from prepare import DESIGN, DOSES, ROOT, write
from rdkit import RDLogger

PARENT = ROOT.parent / "molecular_counterscreen"
sys.path.insert(0, str(PARENT))
from extract import identity, source


def extract(cache, out, catalog=None):
    RDLogger.DisableLog("rdApp.warning")
    cache.mkdir(parents=True, exist_ok=True)
    values, annotations, cells = source(cache, "secondary")
    if catalog is None:
        catalog = (
            pd.read_csv(PARENT / "coverage.csv")
            .dropna(subset=["point"])
            .sort_values("rank")
            .drop_duplicates("point")
        )
    meta = pd.read_csv(annotations)
    # Some released tables round the same nominal fourfold dilution differently.
    ratio = abs(meta.dose.to_numpy()[:, None] / DOSES[None, :] - 1.0)
    meta["index"] = np.argmin(ratio, axis=1)
    meta = meta[ratio.min(axis=1) <= 0.005].copy()
    meta["point"] = [identity(s)[0] for s in meta.smiles]
    meta = meta[meta.point.isin(catalog.point)].set_index("column_name")
    lines = pd.read_csv(cells).set_index("row_name")
    select = (
        lines.ccle_name.eq("A549_LUNG")
        if DESIGN["project"] == "copd"
        else lines.secondary_tissue.eq("osteosarcoma")
    )
    lines = lines[select & lines.passed_str_profiling.eq(True)]
    matrix = pd.read_csv(values, index_col=0)
    lines = lines.loc[lines.index.intersection(matrix.index)]
    if not lines.depmap_id.is_unique or not meta.index.is_unique:
        raise ValueError("duplicate source samples or cell lines")
    # Collapse technical columns within a cell line, then retain each line across all seven doses.
    wide = (
        matrix.loc[lines.index, meta.index]
        .T.groupby([meta.point, meta["index"]])
        .median()
    )
    long = wide.rename_axis(columns="line").stack().rename("response").reset_index()
    series = (
        long.pivot(index=["point", "line"], columns="index", values="response")
        .reindex(columns=range(7))
        .dropna()
    )
    count = series.groupby(level="point").size()
    curves = (
        series.groupby(level="point")
        .median()
        .loc[count >= DESIGN["min_series"]]
        .add_prefix("r")
    )
    results = catalog[["point", "name", "scaffold"]].set_index("point").join(curves)
    results["n_series"] = count.reindex(results.index, fill_value=0)
    return write(results.reset_index().sort_values("point"), out / "curves.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--out", type=Path, default=ROOT)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    extract(args.cache, args.out)
