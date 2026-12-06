import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "participant_outcomes"))


def pairs():
    parent = ROOT.parent / "functional_transport"
    inputs = pd.read_csv(parent / "target_inputs.csv")
    outcomes = pd.read_csv(parent / "target_outcomes.csv")
    joined = inputs.merge(outcomes, on="key", validate="one_to_one")
    return joined.loc[joined.arm.eq("WBBE"), ["key", "earlier", "later"]].rename(
        columns={"earlier": "before", "later": "after"}
    )
