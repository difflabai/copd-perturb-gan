"""Check how many measured drug responses are lost when a low baseline is required."""

import argparse

import numpy as np
import pandas as pd

from source import CUTS, HEALTHY, csv_file, dataset


def audit():
    donors = dataset("donors.csv")
    pairs = dataset("measured.csv")
    pairs["gain"] = pairs.current - pairs.vehicle
    for drug, out in [("ivacaftor", "ivacaftor_gain"), ("any", "best_gain")]:
        g = pairs if drug == "any" else pairs[pairs.drug == drug]
        donors = donors.merge(
            g.groupby("donor").gain.max().rename(out), on="donor", how="left"
        )
    out = []
    for f in CUTS:
        inside = donors.baseline_current <= f * HEALTHY
        for endpoint in ("ivacaftor_gain", "best_gain"):
            y = donors[endpoint]
            for floor in (0.5, 1.0, 2.0):
                pos = y >= floor
                known_in = (pos & inside).sum()
                known_out = (pos & ~inside).sum()
                miss_in = (y.isna() & inside).sum()
                miss_out = (y.isna() & ~inside).sum()
                denom = known_in + known_out
                out.append(
                    {
                        "healthy_fraction": f,
                        "cut_uA": f * HEALTHY,
                        "endpoint": endpoint,
                        "min_gain": floor,
                        "invited": inside.sum(),
                        "in_measured": (y.notna() & inside).sum(),
                        "hit_in": known_in,
                        "hit_out": known_out,
                        "missing_in": miss_in,
                        "missing_out": miss_out,
                        "min_share": known_in / (denom + miss_out)
                        if denom + miss_out
                        else np.nan,
                        "max_share": (known_in + miss_in) / (denom + miss_in)
                        if denom + miss_in
                        else np.nan,
                    }
                )
    return donors, pd.DataFrame(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    donors, gate = audit()
    csv_file(donors, "donor_outcomes.csv", a.write)
    csv_file(gate, "gates.csv", a.write)
