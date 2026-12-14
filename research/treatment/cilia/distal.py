"""Fetch and aggregate human distal airway counts from a pinned CELLxGENE Census release."""

import argparse
import hashlib
import json
from pathlib import Path

import cellxgene_census as census
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from panel import GENES

RELEASE = "2025-11-17"
DATASET = "b61a921b-7fa3-4b42-b455-aaaf32447920"
VERSION = "861b6b12-f9c9-4434-8d09-695a5156ce23"
TYPES = {
    "respiratory basal cell": "Basal",
    "multiciliated columnar cell of tracheobronchial tree": "Ciliated",
}
GROUP = {"chronic obstructive pulmonary disease": "COPD", "normal": "Control"}
COLUMNS = [
    "soma_joinid",
    "dataset_id",
    "donor_id",
    "disease",
    "is_primary_data",
    "cell_type",
    "tissue",
    "assay",
]
QUERY = f"dataset_id == '{DATASET}' and tissue == 'bronchus' and cell_type in {list(TYPES)!r}"


def subset(raw):
    tab = raw.copy()
    assert tab.is_primary_data.all() and tab.soma_joinid.is_unique
    assert set(tab.disease) == set(GROUP) and not tab.donor_id.isna().any()
    for key, levels in [("disease", GROUP), ("cell_type", TYPES)]:
        tab[key] = tab[key].astype(str).map(levels)
    assert "unknown" not in set(tab.donor_id)
    assert tab.groupby("donor_id", observed=True).disease.nunique().max() == 1
    ids = {d: f"R{i:02d}" for i, d in enumerate(sorted(set(tab.donor_id)), 1)}
    tab["donor"] = tab.donor_id.astype(str).map(ids)
    counts = (
        tab.groupby(["donor", "disease", "cell_type"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reset_index()
        .rename(columns={"disease": "group"})
    )
    counts["primary"] = counts[["Basal", "Ciliated"]].min(axis=1) >= 10
    counts["smoking_history"] = "unknown"
    assert counts[counts.primary].group.value_counts().to_dict() == {
        "COPD": 5,
        "Control": 9,
    }
    keep = tab.loc[tab.donor.isin(counts[counts.primary].donor)].copy()
    keep["code"] = keep.donor + "_" + keep.cell_type
    return counts, keep.set_index("soma_joinid").sort_index()


def get_data():
    with census.open_soma(census_version=RELEASE) as db:
        ds = (
            db["census_info"]["datasets"]
            .read(value_filter=f"dataset_id == '{DATASET}'")
            .concat()
            .to_pandas()
        ).iloc[0]
        assert str(ds.dataset_version_id) == VERSION
        obs = census.get_obs(
            db, "homo_sapiens", value_filter=QUERY, column_names=COLUMNS
        )
        counts, selected = subset(obs)
        matrix = db["census_data"]["homo_sapiens"].ms["RNA"][
            "feature_dataset_presence_matrix"
        ]
        present = (
            matrix.read(([int(ds.soma_joinid)],))
            .tables()
            .concat()["soma_dim_1"]
            .to_numpy()
        )
        print(
            f"Fetching {len(selected)} selected cells, {len(present)} genes", flush=True
        )
        data = census.get_anndata(
            db,
            "homo_sapiens",
            obs_coords=selected.index.to_numpy(dtype=np.int64),
            X_name="raw",
            obs_column_names=COLUMNS,
            var_column_names=["soma_joinid", "feature_id", "feature_name"],
        )
        data = data[:, np.isin(data.var.soma_joinid.to_numpy(), present)].copy()
    index = data.obs.soma_joinid.to_numpy()
    assert np.array_equal(np.sort(index), selected.index.to_numpy()) and len(
        data.var
    ) == len(present)
    assert np.array_equal(
        selected.loc[index, "donor_id"].astype(str).to_numpy(),
        data.obs.donor_id.astype(str).to_numpy(),
    )
    assert np.array_equal(
        selected.loc[index, "cell_type"].to_numpy(),
        data.obs.cell_type.astype(str).map(TYPES).to_numpy(),
    )
    info = {
        "dataset": DATASET,
        "version": VERSION,
        "release": RELEASE,
        "query": QUERY,
        "citation": str(ds.citation),
        "selection_sha256": hashlib.sha256(
            selected.index.to_numpy(dtype="<i8").tobytes()
        ).hexdigest(),
        "assay": selected.assay.value_counts().loc[lambda x: x > 0].to_dict(),
        "shape": list(data.shape),
    }
    return counts, selected.loc[index, "code"], data, info


def collect(folder):
    counts, codes, data, info = get_data()
    matrix = csr_matrix(data.X)
    assert (matrix.data >= 0).all() and (matrix.data == np.floor(matrix.data)).all()
    matrix = matrix.astype(np.int64)
    assert data.var.feature_name.notna().all() and (matrix.sum(axis=1) > 0).all()
    genes = data.var.feature_name.astype(str).to_numpy()
    targets = {g: np.flatnonzero(genes == g) for g in GENES}
    assert all(len(targets[g]) == 1 for g in ["EPHX2", "KRT5", "FOXJ1"])
    sums, pos = {}, {}
    for code in sorted(codes.unique()):
        d, cell = code.split("_")
        x = matrix[(codes == code).to_numpy()]
        assert x.shape[0] == counts.set_index("donor").loc[d, cell]
        sums[code] = np.ravel(x.sum(axis=0))
        pos[code] = [int((x[:, ix].sum(axis=1) > 0).sum()) for ix in targets.values()]
    by_gene = pd.DataFrame(sums, index=genes).groupby(level=0).sum().rename_axis("gene")
    positive = pd.DataFrame(pos, index=GENES).rename_axis("gene")
    assert (by_gene.reindex(GENES, fill_value=0) >= positive).all().all()
    assert by_gene.values.sum() == matrix.sum()
    x = np.log1p(by_gene * 10000 / by_gene.sum(axis=0))
    by_gene.sum().rename_axis("group").rename("total").to_csv(
        folder / "rustam_depths.csv"
    )
    counts.to_csv(folder / "rustam_subjects.csv", index=False)
    x.to_csv(folder / "rustam_scores.csv.gz", float_format="%.12g")
    by_gene.to_csv(folder / "rustam_counts.csv.gz")
    positive.to_csv(folder / "rustam_positive.csv")
    (folder / "rustam.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info["shape"], "saved", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    collect(p.parse_args().folder)
