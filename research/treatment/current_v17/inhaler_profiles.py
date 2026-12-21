"""Lock the airway and drug response vectors before comparing people in DISARM."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import comparators_rank as cr
    from comparators_rank import HERE, publish, read, stamp
with local_imports():
    import airway_direction as a
with local_imports():
    import treated_score as ts
require_local(cr, cr.inf, a, ts)
ROOT = HERE.parent
with local_imports():
    sys.path[:0] = [str(ROOT / "tissue_check"), str(ROOT / "bronchial")]
    import disarm as ds
    import sources as healthy
if (
    Path(ds.__file__).parent != ROOT / "tissue_check"
    or Path(healthy.__file__).parent != ROOT / "bronchial"
):
    raise ValueError("Wrong sources")
P = HERE / "inhaler"
PLAN = "c7367fd3a0ba515754d85d938d478a47ad0ad3eb"
ROSTER = cr.P / "panel.csv"
MAIN = "CHEMBL1370"
AXIS = a.PG
BASE = "both"
STATES = ("generated", "direct", "projected", "reference")
VIEWS = (*STATES, *(u + "_adjusted" for u in STATES[:-1]))
FILES = ["airway.csv.gz", "drugs.csv.gz", "vocabulary.csv", "identity.csv"]


def air():
    bank = a.read()
    tab = a.a.read("symbols.csv")
    genes = pd.Index(tab.loc[tab.primary, "gene"])
    if len(genes) != 861:
        raise ValueError("Changed panel")
    items = []
    for method, size in a.PREDICTORS:
        exclude = [None]
        if method in [a.PG, a.RAW, a.MAP] and size == "all":
            exclude.extend(sorted(set(a.a.SITES)))
        for omit in exclude:
            for status in a.SETS:
                if not a.sources(omit, status):
                    continue
                direction = a.decode(bank, method, size, genes, status, omit)
                items.append(
                    dict(
                        method=method,
                        size=size,
                        smoke=status,
                        exclude=omit or "none",
                        **dict(zip(genes, direction, strict=True)),
                    )
                )
    result = pd.DataFrame(items)
    if result.duplicated(["method", "size", "smoke", "exclude"]).any():
        raise ValueError("Repeated airway rule")
    np.testing.assert_allclose(
        np.linalg.norm(result[genes], axis=1), 1, atol=1e-12, rtol=0
    )
    return result, genes


def all_drugs(genes):
    keys, tissue, signals = cr.inf.frozen()
    q = read(ROSTER).set_index("key", verify_integrity=True)
    if (
        keys != ["blank", *q.index]
        or len(keys) != 10
        or q.loc[MAIN, "name"] != "budesonide"
        or not q.um.eq(1).all()
    ):
        raise ValueError("Drug controls")
    if not tissue.gene.is_unique:
        raise ValueError("Repeated gene")
    small = tissue.gene.isin(genes)
    if small.sum() != 729:
        raise ValueError("Wrong symbols")
    values = {s: cr.r.by_position(signals[s])["balanced"] for s in STATES}
    for s in STATES[:-1]:
        values[s + "_adjusted"] = values[s] - values["reference"]
    tables = []
    for k, x in values.items():
        if not np.isfinite(x).all() or x.shape != (len(q), len(tissue)):
            raise ValueError("Invalid molecule response")
        z = pd.DataFrame(
            x.astype(float), index=q.index, columns=tissue.gene
        ).reset_index()
        z.insert(0, "state", k)
        tables.append(z)
    names = q[["name", "um", "inchikey"]].reset_index()
    markers = pd.DataFrame({"gene": tissue.gene, "small": small})
    return pd.concat(tables, ignore_index=True), markers, names


def receipt():
    files = [
        HERE / "INHALER_PLAN.md",
        HERE / "inhaler_profiles.py",
        HERE / "airway/directions.json",
        HERE / "airway/symbols.csv",
        HERE / "second_gene_rank.py",
        cr.P / "predictions.json",
        ROSTER,
        *[P / v for v in FILES],
    ]
    return {"plan": PLAN, "files": {str(u.relative_to(HERE)): stamp(u) for u in files}}


def frozen():
    if json.loads((P / "lock.json").read_text()) != receipt():
        raise ValueError("Changed inhaler predictions")
    return [read(P / n) for n in FILES]


def run(check):
    bank, g = air()
    drugs, panel, names = all_drugs(g)
    for k, t in zip(FILES, [bank, drugs, panel, names], strict=True):
        publish(P / k, t, check)
    publish(P / "lock.json", receipt(), check)
    frozen()
    print(len(bank), drugs.shape, len(panel), panel.small.sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
