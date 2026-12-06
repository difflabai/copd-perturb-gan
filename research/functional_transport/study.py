import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "everyday_function"))
from trial_source import read_trial


def read_source(path):
    d = read_trial(path)
    return d[["walk_baseline", "secondary"]].rename(
        columns={"walk_baseline": "earlier", "secondary": "later"}
    )


def read_target(path, outcomes):
    frames = []
    for sheet, arm in [
        ("expt group (n=25)", "ACBT + WBBE"),
        ("ctrl group (n=26)", "WBBE"),
    ]:
        column = "6MWD post (m)" if outcomes else "6MWD pre (m)"
        d = (
            pd.read_excel(
                path, sheet_name=sheet, header=2, usecols=["Participant", column]
            )
            .dropna(subset=["Participant"])
            .set_index("Participant")
        )
        d.index = [f"{arm}/{i}" for i in d.index]
        frames.append(
            d.rename(columns={column: "later"})
            if outcomes
            else d.rename(columns={column: "earlier"}).assign(arm=arm)
        )
    return pd.concat(frames)
