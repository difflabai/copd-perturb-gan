"""Secondary extension from distal ciliated aggregates to same-cell detection."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

# isort: off
from cell_counts import GENES, HERE, aggregate, save
from distal import get_data


def run(folder, write):
    prior = json.loads((folder / "rustam.json").read_text())
    counts, codes, data, info = get_data()
    if (
        info["selection_sha256"]
        != "7eae5ab5ad00de7598c5e112ed51310719609d8c5747562a7a8ed40c811316eb"
        or info["dataset"] != prior["dataset"]
        or info["shape"] != prior["shape"]
        or info["version"] != prior["version"]
    ):
        raise ValueError("Changed public selection")
    m = csr_matrix(data.X)
    if not ((m.data >= 0) & (m.data == np.floor(m.data))).all():
        raise ValueError("Counts")
    m = m.astype(np.int64)
    genes = data.var.feature_name.astype(str).to_numpy()
    x = pd.DataFrame(
        {g: np.asarray(m[:, genes == g].sum(1)).reshape(-1) for g in GENES}
    )
    labels = pd.DataFrame([s.split("_") for s in codes], columns=["donor", "type"])
    labels["smoke"] = "unknown"
    labels["group"] = labels.donor.map(counts.set_index("donor").group)
    if labels.group.isna().any():
        raise ValueError("Missing donors")
    result = aggregate(labels, np.asarray(m.sum(1)).reshape(-1), x)
    old = pd.read_csv(folder / "rustam_counts.csv.gz", index_col=0)
    previous = pd.read_csv(folder / "rustam_depths.csv", index_col=0).total
    for _, r in result.iterrows():
        col = r.donor + "_" + r.type
        if (
            r.depth != previous[col]
            or r.cells != counts.set_index("donor").loc[r.donor, r.type]
        ):
            raise ValueError("Unexpected cell counts")
        np.testing.assert_array_equal(
            r[list(GENES)].to_numpy(dtype=float),
            old.loc[list(GENES), col].to_numpy(dtype=float),
        )
    save(HERE / "distal.csv", result, write)
    save(HERE / "distal.json", info, write)
    print("Verified cell-level and prior aggregate counts", len(result))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.write)
