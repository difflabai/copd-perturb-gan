"""Verify A549 RNA dose labels against Broad's original GEO signature metadata."""

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from prepare import DESIGN, ROOT, write

PARENT = ROOT.parent / "molecular_counterscreen"
sys.path.insert(0, str(PARENT))
from extract import identity, source

EXPERIMENT_HASH = "43834c0dae11aeb71109311d2487e6d24f5c9dbc6be255ef0b4dc01f9c54dcb2"
FILES = [
    (
        "GSE92742",
        "GSE92742_Broad_LINCS_sig_info.txt.gz",
        "19da29c0ee12ddf27f9698cd0da40beaff58657dcde9d382aae068737e831299",
    ),
    (
        "GSE70138",
        "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz",
        "b78284478d62029f600d4397334c538d363123110affd2454bf0055bd0678e01",
    ),
]


def recover(cache, prism_cache, output):
    cache.mkdir(exist_ok=True, parents=True)
    spectra = []
    cols = ["pert_iname", "pert_id", "pert_itime", "pert_idose", "sig_id", "cell_id"]
    for series, name, digest in FILES:
        path = cache / name
        if not path.exists():
            url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{series[:-3]}nnn/{series}/suppl/{name}"
            with urllib.request.urlopen(url, timeout=120) as response:
                raw = response.read()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError("GEO download changed")
            path.write_bytes(raw)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("GEO hash mismatch")
        data = pd.read_csv(path, sep="\t", usecols=cols, low_memory=False)
        data = data[
            data.cell_id.eq("A549")
            & data.pert_itime.eq("24 h")
            & data.pert_iname.isin(DESIGN["focal_names"])
        ].copy()
        unit = data.pert_idose.str.extract(r"^([0-9.]+) (?:um|µM)$")[0]
        if unit.isna().any():
            raise ValueError("unrecognized GEO concentration unit")
        data["dose_uM"] = pd.to_numeric(unit)
        data["plate"] = data.sig_id.str.split("_").str[0]
        data["series"] = series
        spectra.append(data)
    full = pd.concat(spectra, ignore_index=True)
    _, reagents, _ = source(prism_cache, "secondary")
    reagents = pd.read_csv(reagents).drop_duplicates(["broad_id", "smiles"])
    panel = pd.read_csv(PARENT / "coverage.csv").set_index("name")
    experiments = ROOT.parents[1] / "results/expanded/measured_experiments.csv"
    if hashlib.sha256(experiments.read_bytes()).hexdigest() != EXPERIMENT_HASH:
        raise ValueError("RNA source changed")
    library = pd.read_csv(experiments)
    rows = []
    for row in library[
        library.drug.isin(DESIGN["focal_names"]) & library.line.eq("A549")
    ].itertuples():
        plate = row.experiment.split()[0]
        dose = float(row.experiment.rsplit("-", 1)[1])
        subset = full[
            full.plate.eq(plate)
            & full.pert_iname.eq(row.drug)
            & np.isclose(full.dose_uM, dose, rtol=1e-7)
        ]
        ids = sorted(subset.pert_id.unique())
        match = reagents[reagents.broad_id.str.slice(0, 13).isin(ids)]
        keys = {identity(s)[0] for s in match.smiles}
        verified = len(ids) == 1 and keys == {panel.at[row.drug, "point"]}
        rows.append(
            {
                "name": row.drug,
                "experiment": row.experiment,
                "dose_label": dose,
                "dose_uM": dose if verified else None,
                "identity_and_unit_verified": verified,
                "geo_series": "|".join(sorted(subset.series.unique())),
                "sig_ids": "|".join(sorted(subset.sig_id.unique())),
                "broad_pert_ids": "|".join(ids),
                "primary_rna": row.primary,
                "replication_rna": row.GSE171541,
            }
        )
    write(pd.DataFrame(rows), output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("geo_cache", type=Path)
    p.add_argument("prism_cache", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "rna_source.csv")
    a = p.parse_args()
    recover(a.geo_cache, a.prism_cache, a.out)
