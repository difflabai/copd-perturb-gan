"""Check molecule and target coverage and within-study reported arm differences."""

import argparse
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / k) for k in ("mechanisms", "transfer")]

# isort: off
from enrol import CELL, PROJECTS, chemistry, loaded, save, place
from transfer import links
from rank_targets import symbols
from trial_rank import model_tables, structures
# isort: on

SYNONYM = {"Carbocisteine": "CARBOCYSTEINE", "Sodium oligomannate": "GV-971"}


def human(s):
    return place(s).parent / "human_use"


def differences(arms):
    per = {
        "events/person-year": ("events per 100 person-years", 100),
        "percent KM": ("percentage points KM", 1),
        "percent": ("percentage points", 1),
        "days": ("days", 1),
        "points": ("points", 1),
        "mL": ("mL", 1),
    }
    if arms.duplicated(["study", "measure"]).any():
        raise ValueError("Repeated comparison")
    rows = []
    for r in arms.itertuples():
        a, b = Decimal(r.active), Decimal(r.control)
        if r.unit.startswith("percent") and not (0 <= min(a, b) and max(a, b) <= 100):
            raise ValueError("Probability")
        if r.unit == "events/person-year" and min(a, b) < 0:
            raise ValueError("Rate")
        unit, factor = per[r.unit]
        delta = (a - b) * factor
        rows.append(
            {
                "study": r.study,
                "measure": r.measure,
                "role": r.role,
                "active_minus_control": str(delta),
                "unit": unit,
            }
        )
    return pd.DataFrame(rows)


def check_coverage(s, genes, write):
    m = chemistry()
    panel = pd.read_csv(human(s) / "panel.csv")
    if len(panel) != 3 or not panel.key.is_unique:
        raise ValueError("Panel size")
    prior = pd.read_csv(place(s).parent / "trial_effects/populations.csv")
    if set(panel.key) & set(prior.iloc[:, 1]):
        raise ValueError("Duplicate trial panel")
    full, _ = model_tables(s)
    wide = pd.read_csv(HERE.parent / "mechanisms/linkage.csv", keep_default_na=False)
    known = loaded(s)
    panel_rows = []
    valid = []
    for r in panel.itertuples():
        drug = m.loc[r.key]
        if SYNONYM.get(r.name, r.name.upper()) != drug["name"] or drug.parent != r.key:
            raise ValueError("Identity " + r.name)
        ok = (
            pd.notna(drug.canonicalSmiles)
            and pd.notna(drug.inchiKey)
            and drug.drugType == "Small molecule"
        )
        if ok:
            z = structures(pd.DataFrame({"parent": [r.key]}), m)
            if len(z) != 1:
                raise ValueError("Structure")
            valid.extend(z)
        part = known[known.key == r.key]
        panel_rows.append(
            {
                "key": r.key,
                "name": r.name,
                "inchikey": drug.inchiKey if ok else "",
                "single_structure": ok,
                "in_24h_library": r.key in set(wide.key),
                "target_context": CELL[s],
                "at_10uM": "missing"
                if part.empty
                else ("held" if part.test.item() else "training"),
            }
        )
    terms = links()
    action = (
        panel[["name", "key"]]
        .merge(terms, on="key", how="left", validate="1:m")
        .merge(
            genes[["target", "gene"]],
            how="left",
            left_on="targets",
            right_on="target",
            validate="m:1",
        )
        .drop(columns="target")
    )
    listed = action.merge(full.reset_index(), on="gene", how="left", validate="m:1")
    listed["in_model"] = np.isfinite(listed["direct"])
    save(human(s) / "coverage.csv", pd.DataFrame(panel_rows), write)
    save(human(s) / "small.json", valid, write)
    save(human(s) / "targets.csv", listed, write)
    print(
        s,
        listed[["name", "gene", "actionType", "direct", "separate"]]
        .round(5)
        .to_string(index=False),
    )


def main(write):
    genes = symbols()
    for s in PROJECTS:
        arms = pd.read_csv(human(s) / "measurements.csv", dtype=str)
        save(human(s) / "contrasts.csv", differences(arms), write)
        check_coverage(s, genes, write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    main(cli.parse_args().write)
