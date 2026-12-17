"""Check the public unbound plasma peak for the one high repeat in the lung holdout."""

import argparse

import numpy as np

from study import HERE, ROOT, read, save

IDENTITY = "HUFOZJXAKZVRNJ-UHFFFAOYSA-N"
SOURCE = "https://www.ema.europa.eu/en/documents/withdrawal-report/withdrawal-assessment-report-xegafri_en.pdf#page=11"
KEY = "CHEMBL3545308"


def run(check):
    a = read(HERE / "history_repeats.csv")
    if (
        a[a["repeat"].eq(1)].key.tolist() != [KEY]
        or read(HERE / "history_drugs.csv").set_index("key").loc[KEY, "inchikey"]
        != IDENTITY
    ):
        raise ValueError("Wrong repeat identity")
    level = read(ROOT / "wider_plates/levels.csv.gz")
    c = level[level.key.eq(KEY) & level.held.eq(0)].copy()
    b = read(ROOT / "wider_plates/plates.csv.gz")
    p = b[b.key.eq(KEY)].copy()
    if (
        not p.pert_dose.isin(c.pert_dose).all()
        or p.duplicated(["pert_dose", "rna_plate"]).any()
    ):
        raise ValueError("Unmatched observations")
    r = a.set_index("key").loc[KEY]
    c = c[
        [
            "key",
            "pert_dose",
            "direct",
            "plates",
            "first",
            "later_direct",
            "min_direct",
            "growth",
            "panel",
            "A549",
        ]
    ]
    c["reported_unbound_nM"] = 65
    c["peak_uM"] = c.reported_unbound_nM / 1000
    c["within"] = c.pert_dose.le(c.peak_uM)
    c["cutoff"] = r.cutoff
    g = p.groupby("pert_dose")
    np.testing.assert_array_equal(c.plates, c.pert_dose.map(g.size()))
    c["above"] = c.pert_dose.map(g.direct.apply(lambda x: int((x > r.cutoff).sum())))
    c["source"] = SOURCE
    c["identity"] = "https://pubchem.ncbi.nlm.nih.gov/compound/57335384"
    save(c, "rociletinib.csv", check)
    print(c[c.within][["pert_dose", "plates", "above"]].values.tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
