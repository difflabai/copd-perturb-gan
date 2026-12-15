"""Rank targets from frozen ParticleGAN contrasts before reading any evidence tables."""

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from resources import (
    HERE,
    LEADS,
    PROJECTS,
    cli,
    folder,
    freeze,
    percentile,
    read,
    save,
    sha,
)

sys.path[:0] = [str(HERE.parent), str(HERE.parent / "current_v17")]
from generate import REVISION, batches
from score import decode, decoder
from v17 import VERSION, configuration

# The frozen human-target panel predates the current runtime pin. Preserve its provenance.
PANEL_RELEASE = "0.18.0"
AXES = ("direct", "empirical", "conditional", "separate")


def symbols():
    g = read("target", ["id", "approvedSymbol", "biotype", "genomicLocation"])
    g = g[
        (g.biotype == "protein_coding") & (~g.approvedSymbol.duplicated(keep=False))
    ].copy()
    g["chromosome"] = g.genomicLocation.str["chromosome"]
    g["position"] = g.genomicLocation.str["start"]
    g = g[g.chromosome.isin([str(i) for i in range(1, 23)] + ["X", "Y"])]
    return g.rename(columns={"id": "target", "approvedSymbol": "gene"})[
        ["target", "gene", "chromosome", "position"]
    ]


def mechanisms():
    y = read(
        "drug_mechanism_of_action",
        ["targetType", "targets", "chemblIds", "mechanismOfAction", "actionType"],
    )
    m = y[
        (y.targetType == "single protein")
        & (y.targets.str.len() == 1)
        & (y.chemblIds.str.len() > 0)
    ].copy()
    m["target"] = m.targets.str[0]
    m = m.explode("chemblIds").rename(columns={"chemblIds": "drug"})
    return m[["target", "drug", "mechanismOfAction", "actionType"]].drop_duplicates()


def collapse(matrix):
    sets = {}
    for key in AXES:
        part = matrix.filter(regex="-" + key + "$")
        folds = part.columns.str.rsplit("-", n=1).str[0]
        if len(folds) < 2 or not folds.is_unique:
            raise ValueError("Fold count")
        sets[key] = set(folds)
    if any(sets[k] != sets["direct"] for k in AXES):
        raise ValueError("Fold mismatch")
    if not matrix.index.is_unique or not np.isfinite(matrix.to_numpy()).all():
        raise ValueError("Invalid reconstructions")
    return pd.DataFrame(
        {name: matrix.filter(regex="-" + name + "$").mean(axis=1) for name in AXES}
    )


@torch.inference_mode()
def residuals(area):
    base = Path(os.environ["GEMMA"])
    if base.name != REVISION:
        raise ValueError("Unexpected CellGemma revision")
    net = decoder(base)
    profiles = []
    docs = set()
    for fn, cfg, _, baseline in batches(area, base):
        obj = json.loads((area / "draws" / fn).read_text())
        if obj["config"] != cfg or fn in docs:
            raise ValueError("Changed prompt or duplicate batch")
        docs.add(fn)
        shifts = {}
        for key, row in zip(cfg["keys"], obj["rows"], strict=True):
            v, _, n = decode(row, baseline, net)
            if not n or key in shifts:
                raise ValueError("Empty output or duplicate")
            shifts[key] = v
        blank = (shifts.pop("blank1") + shifts.pop("blank2")) / 2
        delta = np.stack([abs(v - blank) for v in shifts.values()])
        profiles.append(pd.Series(delta.mean(0), index=baseline.index))
    if docs != {p.name for p in (area / "draws").glob("*.json")}:
        raise ValueError("Extra batches")
    df = pd.concat(profiles, axis=1)
    if not np.isfinite(df.values).all() or not df.index.is_unique:
        raise ValueError("Mixed vocabulary")
    return df.mean(axis=1), len(profiles), len(shifts)


def prepare(study, genes, medicine, write):
    root = folder(study)
    area = root.parent
    path = area / "current_v17/recon_vectors.csv.gz"
    vectors = collapse(pd.read_csv(path, index_col="gene", keep_default_na=False))
    state = area / "cell_state/profiles.csv.gz"
    reference = pd.read_csv(state, index_col="gene", keep_default_na=False).reference
    drug_response, n, exposures = residuals(area)
    if not reference.index.is_unique:
        raise ValueError("Ambiguous reference")
    common = vectors.index.intersection(reference.index).intersection(
        drug_response.index
    )
    counts = medicine.groupby("target").drug.nunique()
    candidates = genes.copy()
    candidates["lead"] = candidates.gene.isin(LEADS[study])
    candidates["popularity"] = candidates.target.map(counts).fillna(0).astype(int)
    candidates = candidates[candidates.lead | (candidates.popularity > 0)].copy()
    candidates["has_contrast"] = candidates.gene.isin(vectors.index)
    candidates["has_reference"] = candidates.gene.isin(reference.index)
    candidates["has_decode"] = candidates.gene.isin(drug_response.index)
    candidates["eligible"] = candidates.gene.isin(common)
    if set(candidates.loc[candidates.lead, "gene"]) != set(LEADS[study]):
        raise ValueError("Unmapped research target")
    candidates = candidates.sort_values("target")
    save(root / "eligibility.csv", candidates, write)
    d = candidates[candidates.eligible].iloc[:, :6].copy()
    for name in AXES:
        d["change_" + name] = d.gene.map(vectors[name])
        d[name] = d["change_" + name].abs()
    d["abundance"] = d.gene.map(reference)
    d["google"] = d.gene.map(drug_response)
    d["combination"] = (percentile(d.separate) + percentile(d.google)) / 2
    # Verify the current release on every project, even if only reading the reconstructed table.
    matches = []
    for k in [
        "generate.py",
        "score.py",
        "current_v17/v17.py",
        "current_v17/independent.py",
    ]:
        if sha(HERE.parent / k) != sha(area / k):
            raise ValueError("Expected identical inference code")
    panel_file = area / "panel.json"
    for f in [path, state, panel_file, *sorted((area / "draws").glob("*.json"))]:
        matches.append(
            {
                "file": f.relative_to(area).as_posix(),
                "sha256": sha(f),
                "release": PANEL_RELEASE,
                "recipe": "unified_v17",
                "decoder": REVISION,
            }
        )
    save(root / "model_inputs.csv", pd.DataFrame(matches), write)
    freeze(d, study, 0, write)
    print(
        study,
        len(candidates),
        len(d),
        "targets",
        n,
        "batches",
        exposures,
        "exposures",
        flush=True,
    )


if __name__ == "__main__":
    write = cli(__doc__)
    torch.set_num_threads(1)
    if configuration()["recipe"] != "unified_v17" or VERSION != "0.18.1":
        raise RuntimeError("Require current ALZ formulation")
    g, m = symbols(), mechanisms()
    for name in PROJECTS:
        prepare(name, g, m, write)
