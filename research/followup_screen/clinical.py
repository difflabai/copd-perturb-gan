"""Tabulate the prespecified supplemental screens on actual participants."""

from pathlib import Path
import pandas as pd
from evaluate import tally, write

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".inputs"


def main():
    earlier = pd.read_csv(CACHE / "training.csv").set_index(
        "key", verify_integrity=True
    )
    later = pd.read_csv(CACHE / "outcomes.csv").set_index("key", verify_integrity=True)
    d = earlier.join(later[["value"]], validate="one_to_one")
    rules = []
    import hashlib
    import json
    from project import fetch

    source = json.loads((ROOT / "design.json").read_text())["source"]
    walks = pd.read_excel(fetch(source), sheet_name="Database_PLOS")
    group = "Group (1= patients with COPD; 2 = healthy elderly)"
    walks = walks.loc[walks[group].eq(1)].set_index("Subject", verify_integrity=True)
    walks.index = [
        hashlib.sha256(f"screen-rule-v1/{v}".encode()).hexdigest() for v in walks.index
    ]
    if set(walks.index) != set(d.index):
        raise ValueError(
            "Supplemental walk records do not match the source participants"
        )
    walks = walks.loc[d.index]
    for setting in ("Overground", "GRAIL"):
        first = walks[f"{setting} 1 Saturation Post (%)"]
        second = walks[f"{setting} 2 Saturation Post (%)"]
        for cutoff in (86, 88, 90):
            rules.append(
                (
                    f"{setting} post-walk <= {cutoff}% on both tests",
                    first.gt(cutoff),
                    second.le(cutoff).where(second.notna()),
                )
            )
    resting = walks["Overground 1 Saturation Pre (%)"]
    rules.append(
        (
            "Resting <= 88% vs second hallway post-walk <= 88%",
            resting.gt(88),
            d.value.le(88).where(d.value.notna()),
        )
    )
    rows = []
    for name, skip, outcome in rules:
        for label, group in [("full cohort", d), ("held out", d.loc[d.fold.eq(1)])]:
            ids = group.index
            rows.append(
                dict(panel=label, rule=name, **tally(outcome.loc[ids], skip.loc[ids]))
            )
    write(rows, "clinical_screens.csv")


if __name__ == "__main__":
    main()
