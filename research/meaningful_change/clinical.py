"""Compare walking response with health status measured in the same participants."""

import sys

import pandas as pd
from common import PREVIOUS, TRIAL, crosstab, write

sys.path.insert(0, str(PREVIOUS))
from prepare import fetch, keyed


def collateral(trial, forecasts):
    path = fetch(TRIAL["target"])
    groups = []
    for sheet, arm in [
        ("expt group (n=25)", TRIAL["active"]),
        ("ctrl group (n=26)", TRIAL["control"]),
    ]:
        d = (
            pd.read_excel(
                path,
                sheet_name=sheet,
                header=2,
                usecols=["Participant", "CAT pre", "CAT post"],
            )
            .dropna(subset=["Participant"])
            .set_index("Participant")
        )
        d.index = [f"{arm}/{i}" for i in d.index]
        delta = d["CAT post"] - d["CAT pre"]
        groups.append(
            pd.DataFrame({"cat_improved_two": delta.le(-2).where(delta.notna())})
        )
    known = keyed(pd.concat(groups), "target")
    d = trial.merge(known, on="key", validate="one_to_one")
    write(pd.DataFrame(crosstab(d, "cat_improved_two")), "collateral.csv")
