"""Check how the measured primary outcome relates to the treatment decision."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "functional_transport"))
from prepare import fetch

PLAN = json.loads((ROOT / "design.json").read_text())
STUDY = json.loads((ROOT.parent / "functional_transport/design.json").read_text())[
    PLAN["source"]
]


def clinical(path):
    raw = pd.read_excel(path, sheet_name="Feuil1", header=None)
    out = []
    for offset, arm in [(0, PLAN["active"]), (21, PLAN["control"])]:
        d = raw.iloc[offset + 2 : offset + 18].copy()
        d.columns = raw.iloc[offset + 1].astype(str).str.strip()
        gain = (d["6MWT post"] - d["6MWT pre"]).astype(float)
        pressure = (d["PImax post"] - d["PImax pre"]).astype(float)
        if not (gain.notna() & pressure.notna()).all():
            raise ValueError("Missing linked measurement")
        strength = pressure.ge(13.5)
        walking = gain.ge(30)
        out.append(
            dict(
                arm=arm,
                paired=len(d),
                walking_gain_m=gain.mean(),
                pressure_gain_cmH2O=pressure.mean(),
                pressure_response=int(strength.sum()),
                walking_response=int(walking.sum()),
                both=int((strength & walking).sum()),
                pressure_only=int((strength & ~walking).sum()),
                walking_only=int((~strength & walking).sum()),
                neither=int((~strength & ~walking).sum()),
            )
        )
    return out


def main():
    rows = clinical(fetch(STUDY))
    pd.DataFrame(rows).to_csv(ROOT / "clinical.csv", index=False, float_format="%.9f")
    scenario = json.loads((ROOT / "reference_design.json").read_text())
    from sizing import normal_count, t_count

    rows = []
    for target in sorted({PLAN["planning_effect"], scenario["effect"]}):
        variance = 2 * scenario["sd"] ** 2
        n = normal_count(variance, target)
        rows.append(
            dict(
                reference=scenario["study"],
                sd=scenario["sd"],
                effect=target,
                analyzable_per_arm=int(np.ceil(n)),
                t_per_arm=t_count(variance, target),
            )
        )
    pd.DataFrame(rows).to_csv(ROOT / "reference_planning.csv", index=False)


if __name__ == "__main__":
    main()
