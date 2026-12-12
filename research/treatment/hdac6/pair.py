"""Disaggregate two enzyme timings, cellular activity and a separate human pharmacology study."""

import argparse
import json
from pathlib import Path

import pandas as pd

from chemistry import HERE, identity, output
from download import BASE, client

PAPER = "CHEMBL5370608"
ASSAYS = {
    "CHEMBL5373314": "HDAC6_long",
    "CHEMBL5373329": "HDAC6_short",
    "CHEMBL5373316": "BEAS_tubulin",
    "CHEMBL5373317": "BEAS_H3",
    "CHEMBL5373321": "HDAC1",
    "CHEMBL5373324": "HDAC8",
    "CHEMBL5373326": "HDAC5",
    "CHEMBL5373318": "THP1_viability",
}


def retrieve(s, folder, endpoint, molecule):
    k = molecule.removeprefix("CHEMBL")
    fname = (
        "record" + k if endpoint == "compound_record" else "compound-" + molecule
    ) + ".json"
    path = folder / "hdac" / fname
    if not path.exists():
        params = {"molecule_chembl_id": molecule}
        if endpoint == "activity":
            params.update(limit=1000, order_by="activity_id")
        r = s.get(BASE + endpoint + ".json", params=params, timeout=55)
        r.raise_for_status()
        path.write_text(r.text)
    a = json.loads(path.read_bytes())
    rows = a["activities" if endpoint == "activity" else "compound_records"]
    assert a["page_meta"]["total_count"] == len(rows)
    return [r for r in rows if r["document_chembl_id"] == PAPER]


def verify(folder):
    session = client()
    keys = pd.read_csv(HERE / "panel.csv").set_index("name")
    hit = pd.read_csv(HERE / "cell_outcomes.csv")
    query = hit.loc[(hit.cell == "BEAS-2B") & (hit.cell_nm <= 300)]
    assert len(query) == 1
    rows = []
    for label, mol, key, num in [
        ("ACY-1083", "CHEMBL3935992", keys.loc["ACY-1083", "key"], "1"),
        ("Compound 21", query.iloc[0].molecule, query.iloc[0].key, "21"),
    ]:
        (record,) = retrieve(session, folder, "compound_record", mol)
        assert record["compound_key"] == num
        for r in retrieve(session, folder, "activity", mol):
            if r["assay_chembl_id"] not in ASSAYS:
                continue
            assert identity(r["canonical_smiles"])[0] == key
            assert r["record_id"] == record["record_id"] and r["standard_units"] == "nM"
            rows.append(
                {
                    "label": label,
                    "molecule": mol,
                    "paper": PAPER,
                    "assay": r["assay_chembl_id"],
                    "outcome": ASSAYS[r["assay_chembl_id"]],
                    "type": r["standard_type"],
                    "relation": r["standard_relation"],
                    "nm": float(r["standard_value"]),
                    "activity_id": r["activity_id"],
                }
            )
    table = pd.DataFrame(rows)
    assert table.groupby("molecule").outcome.nunique().eq(len(ASSAYS)).all()
    cell = table.loc[table.outcome.isin(["BEAS_tubulin", "BEAS_H3"])]
    assert cell.loc[cell.outcome == "BEAS_H3"].relation.eq(">").all()
    assert cell.loc[cell.outcome == "BEAS_tubulin"].relation.eq("=").all()
    fold = cell.pivot(index="label", columns="outcome", values="nm")
    fold["ratio_greater_than"] = fold.BEAS_H3 / fold.BEAS_tubulin
    # KA2507 Table 1 (A549) and pharmacokinetics section, doi 10.1158/1078-0432.CCR-21-0238
    mw = keys.loc["KA2507", "mass"]
    human = pd.DataFrame(
        {
            "day": [1, 15],
            "ng_per_ml": [1707.0, 1273.0],
            "bound_fraction": [0.44, 0.44],
            "parent_mass": mw,
            "A549_tubulin_nm": 150.0,
            "A549_H3_nm": 17770.0,
        }
    )
    human["peak_total_nm"] = human.ng_per_ml * 1000 / mw
    human["estimated_peak_free_nm"] = human.peak_total_nm * (1 - human.bound_fraction)
    return {
        "paired_assays": table,
        "cell_separation": fold.reset_index(),
        "human_scale": human,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for name, table in verify(a.folder).items():
        output(table, name, a.write)
