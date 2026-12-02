"""Build a structure-resolved, outcome-independent US marketed drug panel."""

import hashlib
import json
import time
import zipfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests
from atlas import RAW
from rdkit import Chem, RDLogger

# Exact FDA ingredient names, including salts. Marketing is independently checked.
PEPTIDES = [
    "abaloparatide",
    "angiotensin ii acetate",
    "bivalirudin",
    "calcitonin salmon",
    "carbetocin",
    "cetrorelix acetate",
    "cosyntropin",
    "cyclosporine",
    "daptomycin",
    "dasiglucagon",
    "degarelix acetate",
    "desmopressin acetate",
    "dulaglutide",
    "elamipretide hydrochloride",
    "enfuvirtide",
    "eptifibatide",
    "exenatide",
    "glucagon",
    "goserelin acetate",
    "icatibant acetate",
    "lanreotide acetate",
    "leuprolide acetate",
    "linaclotide",
    "liraglutide",
    "lixisenatide",
    "nafarelin acetate",
    "nesiritide",
    "octreotide",
    "oxytocin",
    "pasireotide diaspartate",
    "pegcetacoplan",
    "plecanatide",
    "pramlintide acetate",
    "semaglutide",
    "setmelanotide",
    "somatostatin",
    "teduglutide",
    "teriparatide",
    "tesamorelin acetate",
    "tirzepatide",
    "triptorelin pamoate",
    "vasopressin",
    "ziconotide acetate",
]
OTC = [
    "acetaminophen",
    "acetylcysteine",
    "aspirin",
    "ibuprofen",
    "naproxen sodium",
    "loratadine",
    "fexofenadine hydrochloride",
    "cetirizine hydrochloride",
    "levocetirizine dihydrochloride",
    "diphenhydramine hydrochloride",
    "chlorpheniramine maleate",
    "dextromethorphan hydrobromide",
    "guaifenesin",
    "phenylephrine hydrochloride",
    "pseudoephedrine hydrochloride",
    "famotidine",
    "omeprazole magnesium",
    "lansoprazole",
    "nicotine",
    "nicotine polacrilex",
    "triamcinolone acetonide",
    "fluticasone propionate",
    "mometasone furoate",
    "naloxone hydrochloride",
    "minoxidil",
]
# Some names denote mixtures, complex biologics or variable polymers with no single drug SMILES.
VARIABLE = {
    "bacitracin",
    "bacitracin zinc",
    "insulin",
    "dimethicone",
    "petrolatum",
    "mineral oil",
    "benzalkonium",
    "benzalkonium chloride",
    "polymyxin b sulfate",
    "gentamicin sulfate",
    "neomycin sulfate",
    "nicotine polacrilex",
    "pegcetacoplan",
    "dulaglutide",
    "conjugated estrogens",
    "colistimethate sodium",
    "erythromycin ethylsuccinate mixture",
    "polyethylene glycol 3350",
    "gramicidin",
    "tyrothricin",
    "bleomycin sulfate",
    "heparin sodium",
}
RX = "HUMAN PRESCRIPTION DRUG"
OT = "HUMAN OTC DRUG"
DATE = "20261202"
APPROVED = {"ANDA", "NDA", "BLA", "NDA AUTHORIZED GENERIC"}
BACKBONE = Chem.MolFromSmarts("N-C-C(=O)-N-C-C(=O)-N-C-C(=O)")
PANEL = Path("data/expanded_compounds.csv")
OUT = Path("results/expanded")


def listings():
    filename = RAW / "drug-ndc-0001-of-0001.json.zip"
    with zipfile.ZipFile(filename) as archive:
        (entry,) = archive.namelist()
        with archive.open(entry) as f:
            source = json.load(f)
    assert source["meta"]["last_updated"].replace("-", "") == DATE
    groups = defaultdict(list)
    for product in source["results"]:
        ing = product.get("active_ingredients", [])
        kind, cat = product.get("product_type"), product.get("marketing_category")
        if (
            len(ing) != 1
            or kind not in (RX, OT)
            or not product.get("finished")
            or cat not in APPROVED | {"OTC MONOGRAPH DRUG"}
            or product.get("marketing_start_date", "99999999") > DATE
            or min(
                product.get("marketing_end_date", "99999999"),
                product.get("listing_expiration_date", "99999999"),
            )
            < DATE
        ):
            continue
        name = " ".join(ing[0]["name"].casefold().split())
        groups[name].append(
            (product["product_ndc"], kind, cat, " / ".join(product.get("route", [])))
        )
    output = {}
    for drug, rows in groups.items():
        otc = [r for r in rows if r[1] == OT]
        if (
            not any(r[2] in APPROVED for r in otc)
            and len({r[0].split("-")[0] for r in otc}) < 2
        ):
            otc = []
        rx = [r for r in rows if r[1] == RX and r[2] in APPROVED]
        if rx or otc:
            picked = min(otc or rx, key=lambda r: (r[2] not in APPROVED, r[0]))
            output[drug] = {
                "otc": bool(otc),
                "rx": bool(rx),
                "example_ndc": picked[0],
                "example_category": picked[2],
                "example_route": picked[3],
                "otc_routes": " | ".join(sorted({r[3] for r in otc})),
            }
    return output


def structure(drug, cid=None):
    cache = RAW / "expanded_pubchem"
    cache.mkdir(exist_ok=True)
    path = cache / (
        hashlib.sha256((drug if cid is None else str(cid)).encode()).hexdigest()
        + ".json"
    )
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        + quote(drug, safe="")
        + "/property/SMILES,InChIKey/JSON"
    )
    if cid is not None:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/property/SMILES,InChIKey/JSON"
    if path.exists():
        return json.loads(path.read_text())
    for i in range(6):
        try:
            r = requests.get(url, timeout=(12, 45))
            if r.status_code in (404, 400):
                result = {"reason": f"PubChem HTTP {r.status_code}"}
            else:
                r.raise_for_status()
                values = r.json()["PropertyTable"]["Properties"]
                if len(values) != 1:
                    result = {"reason": "ambiguous PubChem results"}
                else:
                    row = values[0]
                    result = {
                        "cid": row["CID"],
                        "smiles": row.get("SMILES", ""),
                        "inchikey": row.get("InChIKey", ""),
                    }
            result["pubchem_url"] = url
            path.write_text(json.dumps(result))
            return result
        except (requests.RequestException, ValueError):
            if i == 5:
                raise
            time.sleep(2**i)


def main():
    RDLogger.DisableLog("rdApp.warning")
    OUT.mkdir(parents=True, exist_ok=True)
    market = listings()
    broad = pd.read_csv(
        RAW / "repurposing_samples_20200324.txt", sep="\t", comment="!"
    ).query("qc_incompatible == 0")
    broad = broad.dropna(subset=["smiles"]).assign(
        drug=lambda x: x.pert_iname.str.casefold()
    )
    eligible = sorted(set(broad.drug) & market.keys())
    peptides = set(PEPTIDES)
    for row in (
        broad[broad.drug.isin(eligible)]
        .drop_duplicates(["drug", "smiles"])
        .itertuples()
    ):
        mol = Chem.MolFromSmiles(row.smiles)
        if mol is not None and mol.HasSubstructMatch(BACKBONE):
            peptides.add(row.drug)
    legacy = set(pd.read_csv("results/discovery/discovery_ranks.csv").drug) | set(
        pd.read_csv("data/compounds.csv").drug
    )
    selected = (
        peptides | set(OTC) | legacy | {d for d in eligible if market[d]["otc"]}
    ) & market.keys()
    extra = sorted(
        set(eligible) - selected,
        key=lambda d: hashlib.sha256(("copd-expanded-v1/" + d).encode()).hexdigest(),
    )[:192]
    selected.update(extra)
    full, excluded = [], []
    for d in sorted((set(PEPTIDES) | set(OTC) | legacy) - market.keys()):
        excluded.append((d, "no eligible exact-name NDC listing"))
    seen = {}
    for d in sorted(
        selected, key=lambda d: (d not in PEPTIDES, not market[d]["otc"], d)
    ):
        if d in VARIABLE:
            excluded.append((d, "variable composition or complex biologic"))
            continue
        record = structure(d)
        mol = (
            Chem.MolFromSmiles(record.get("smiles", ""))
            if record.get("smiles")
            else None
        )
        if (
            "reason" in record
            or not record.get("inchikey")
            or mol is None
            or not mol.GetNumAtoms()
        ):
            excluded.append((d, record.get("reason", "incomplete molecular structure")))
            continue
        if record["inchikey"] in seen:
            excluded.append((d, "same structure as " + seen[record["inchikey"]]))
            continue
        seen[record["inchikey"]] = d
        peptide = d in PEPTIDES or mol.HasSubstructMatch(BACKBONE)
        full.append(
            {
                "drug": d,
                **market[d],
                "peptide": peptide,
                "stratum": "peptide"
                if peptide
                else "OTC"
                if market[d]["otc"]
                else "Rx",
                "legacy_measured_panel": d in legacy,
                **record,
            }
        )
        if len(full) % 40 == 0:
            print("resolved", len(full), "of", len(selected), flush=True)
    # Append resolved equivalents without changing the identity or batch order of the initial screen.
    additional = {
        "tirzepatide": 156588324,
        "vasopressin": 644077,
        "angiotensin ii": None,
        "metformin hydrochloride": None,
        "losartan potassium": None,
        "trametinib dimethyl sulfoxide": None,
    }
    for row in full:
        row["catalog_batch"] = 0
    for drug, cid in additional.items():
        if drug in {row["drug"] for row in full} or drug not in market:
            continue
        record = structure(drug, cid)
        if "reason" in record or not record.get("smiles") or record["inchikey"] in seen:
            excluded.append(
                (drug, record.get("reason", "duplicate or no molecular structure"))
            )
            continue
        peptide = drug in {"tirzepatide", "vasopressin", "angiotensin ii"}
        full.append(
            {
                "drug": drug,
                **market[drug],
                "peptide": peptide,
                "stratum": "peptide" if peptide else "Rx",
                "legacy_measured_panel": False,
                "catalog_batch": 1,
                **record,
            }
        )
        seen[record["inchikey"]] = drug
        excluded = [(d, reason) for d, reason in excluded if d != drug]
    panel = pd.DataFrame(full).sort_values("drug")
    beta_lactams = {"amoxicillin", "cefaclor", "cefadroxil", "cefprozil", "cephalexin"}
    panel.loc[panel.drug.isin(beta_lactams), ["peptide", "stratum"]] = [False, "Rx"]
    with (
        zipfile.ZipFile(RAW / "drugsfda.json.zip") as archive,
        archive.open(archive.namelist()[0]) as f,
    ):
        apps = json.load(f)["results"]
    otc_approved = {
        r["active_ingredients"][0]["name"].casefold()
        for app in apps
        for r in app.get("products", [])
        if r.get("marketing_status") == "Over-the-counter"
        and len(r.get("active_ingredients", [])) == 1
    }
    panel["otc_drugsfda_exact"] = panel.otc & panel.drug.isin(otc_approved)
    panel.to_csv(PANEL, index=False)
    pd.DataFrame(excluded, columns=["drug", "reason"]).sort_values("drug").to_csv(
        OUT / "catalog_exclusions.csv", index=False
    )
    print(panel.groupby("stratum").size(), flush=True)
    print(
        "Catalog",
        len(selected),
        "listed ingredients before structure checks",
        flush=True,
    )


if __name__ == "__main__":
    main()
