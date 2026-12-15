"""Select targets and build a drug-specific inference panel. No efficacy rows."""

import sys

import numpy as np
import pandas as pd
import torch
from rdkit import Chem

from registry import HERE, PROJECTS, TRAITS, cli, read, save, sha, therapy

sys.path.insert(0, str(HERE.parent / "current_v17"))
sys.path.insert(0, str(HERE.parent))
from rank_targets import AXES, PANEL_RELEASE, collapse, mechanisms, symbols
from v17 import VERSION, configuration

LABELS = {
    "separate": "Separate ParticleGAN",
    "conditional": "Joint ParticleGAN",
    "direct": "Measured change",
    "empirical": "Empirical reconstruction",
    "abundance": "Reference abundance",
    "popularity": "Number of drugs",
    "other": "Other indications",
    "enrolled": "Study enrollment",
    "cell_separate": "Separate ParticleGAN with CellGemma",
    "cell_conditional": "Joint ParticleGAN with CellGemma",
    "cell_direct": "Measured state with CellGemma",
}
MAIN = list(LABELS)[:8]
STATES = ["direct", "conditional", "separate"]
SMALL = {"copd": 14, "osteo": 4, "alz": 13}
SLOTS = {"copd": 4, "osteo": 2, "alz": 4}
ROOTS = ["2026-12-12-placebo", "2026-12-12-placebo-molecules"]
SCOPE = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}


def area(s, stage):
    return therapy(s).parents[1] / "rounds" / ROOTS[stage]


def selected(s):
    t = pd.read_csv(therapy(s) / "screen.csv", keep_default_na=False)
    d = t[t.status.eq("selected")].sort_values("parent").reset_index(drop=True)
    if not d.parent.is_unique or not d.trial.is_unique:
        raise ValueError("One trial per parent")
    return d


def inventory():
    drugs = read(
        "drug_molecule",
        ["id", "name", "parentId", "canonicalSmiles", "inchiKey", "drugType"],
    )
    if not drugs.id.is_unique:
        raise ValueError("Duplicate molecules")
    drugs["parent"] = drugs.parentId.fillna(drugs.id)
    records = read("evidence_clinical_precedence", ["targetId", "diseaseId", "drugId"])
    records = records[~records.diseaseId.isin(TRAITS.values())]
    refs = records.merge(
        drugs[["id", "parent"]],
        left_on="drugId",
        right_on="id",
        validate="many_to_one",
        how="left",
    )
    if refs.parent.isna().any():
        raise ValueError("Unmapped reference parent")
    counts = refs.groupby("targetId").parent.nunique()
    popular = mechanisms().groupby("target").drug.nunique()
    return drugs.set_index("id"), counts, popular


def structures(d, drugs):
    panel = []
    for key in sorted(d.parent):
        r = drugs.loc[key]
        if r.drugType != "Small molecule":
            continue
        mol = Chem.MolFromSmiles(r.canonicalSmiles)
        if mol is None or Chem.MolToInchiKey(mol) != r.inchiKey or key != r.parent:
            raise ValueError("Bad structure " + key)
        panel.append(
            {
                "key": key,
                "name": r["name"].lower(),
                "smiles": r.canonicalSmiles,
                "inchikey": r.inchiKey,
                "um": "1",
            }
        )
    z = pd.DataFrame(panel)
    if not all(z[k].is_unique for k in ["key", "name", "inchikey"]):
        raise ValueError("Duplicate")
    return panel


def model_tables(s):
    source = therapy(s).parent
    if VERSION != "0.18.1" or configuration()["recipe"] != "unified_v17":
        raise ValueError("ParticleGAN release or formulation mismatch")
    for ref in pd.read_csv(source / "human_targets/model_inputs.csv").itertuples():
        if (
            ref.release != PANEL_RELEASE
            or ref.recipe != "unified_v17"
            or sha(source / ref.file) != ref.sha256
        ):
            raise ValueError("Model inputs drifted")
    for key in ("generate.py", "score.py", "current_v17/v17.py"):
        if sha(HERE.parent / key) != sha(source / key):
            raise ValueError("Project mismatch")
    full = collapse(
        pd.read_csv(
            source / "current_v17/recon_vectors.csv.gz",
            index_col="gene",
            keep_default_na=False,
        )
    )
    states = pd.read_csv(
        source / "cell_state/profiles.csv.gz",
        index_col="gene",
        float_precision="round_trip",
        keep_default_na=False,
    )
    if not states.index.is_unique or not np.isfinite(states.to_numpy()).all():
        raise ValueError("State")
    return full, states


def candidates(s, genes, hist, popular):
    d = selected(s)
    links = pd.read_csv(therapy(s) / "trial_links.csv").drop_duplicates(
        ["parent", "trial", "targetId"]
    )
    if set(zip(d.parent, d.trial, strict=True)) != set(
        zip(links.parent, links.trial, strict=True)
    ):
        raise ValueError("Study mismatch")
    genes = genes.rename(columns={"target": "targetId"})
    t = links[["parent", "trial", "targetId"]].merge(
        genes[["targetId", "gene"]], on="targetId", how="left", validate="many_to_one"
    )
    # Require the same one-to-one gene link as in the original tissue audit.
    # PDE4C has two IDs. Keep the annotated target but assign no RNA score.
    t["unique_symbol"] = t.gene.notna()
    lookup = read("target", ["id", "approvedSymbol"]).set_index("id").approvedSymbol
    t["gene"] = t.targetId.map(lookup)
    if t.gene.isna().any():
        raise ValueError("Unidentified target")
    full, states = model_tables(s)
    names = t.gene.where(t.unique_symbol)
    t["in_model"] = names.isin(full.index)
    for k in AXES:
        t[k] = names.map(full[k].abs()).fillna(0.0)
    t["abundance"] = names.map(states.reference).fillna(0.0)
    t["popularity"] = t.targetId.map(popular).fillna(0).astype(int)
    t["other"] = t.targetId.map(hist).fillna(0).astype(int)
    z = t.groupby("parent")
    v = z[MAIN[:-1]].max()
    v["covered"] = z.in_model.any()
    v["genes"] = z.gene.agg(lambda a: "|".join(sorted(set(a))))
    out = d.merge(v, left_on="parent", right_index=True, validate="one_to_one").drop(
        columns=["status", "mask"]
    )
    return out, t, states[STATES]


def order(d, k, n):
    return list(d.sort_values([k, "parent"], ascending=[False, True]).parent.iloc[:n])


def freeze(s, d, stage, write):
    codes = list(LABELS) if stage else MAIN
    n = SLOTS[s] if stage else 5
    if (
        len(d) < n
        or not d.parent.is_unique
        or not np.isfinite(d[codes].to_numpy()).all()
    ):
        raise ValueError("Non-finite scores, duplicates or too few rows")
    dest = area(s, stage)
    save(dest / "picks.json", {LABELS[k]: order(d, k, n) for k in codes}, write)
    save(
        dest / "round.json",
        {
            "title": SCOPE[s]
            + " · placebo comparisons by "
            + ("small molecule" if stage else "mapped target"),
            "endpoint": "Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect.",
            "design": "Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety.",
            "source": "research/treatment/trial_effects/PROTOCOL.md",
        },
        write,
    )
    save(therapy(s) / ("molecules.csv" if stage else "targets.csv"), d, write)


def prepare(s, genes, inventory, write):
    base = therapy(s)
    drugs, hist, popular = inventory
    d, t, states = candidates(s, genes, hist, popular)
    panel = structures(d, drugs)
    if len(panel) != SMALL[s]:
        raise ValueError("Structure count")
    save(base / "genes.csv", t, write)
    save(base / "panel.json", panel, write)
    save(base / "profiles.csv.gz", states.reset_index(), write)
    freeze(s, d, 0, write)
    print(
        s,
        len(d),
        "trials",
        sum(d.covered),
        "at least one gene",
        len(panel),
        "molecules",
    )
    print("Primary", d.set_index("parent").loc[order(d, "separate", 5)].name.to_list())


if __name__ == "__main__":
    torch.set_num_threads(1)
    write = cli(__doc__)
    genes = symbols()
    db = inventory()
    for s in PROJECTS:
        prepare(s, genes, db, write)
