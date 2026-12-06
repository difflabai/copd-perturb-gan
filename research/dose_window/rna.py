"""Juxtapose nominal A549 RNA doses with same-dose or flanking abundance measurements."""

import numpy as np
import pandas as pd
from prepare import ROOT, write


def main():
    source = pd.read_csv(ROOT / "rna_source.csv")
    curves = pd.read_csv(ROOT / "case_curves.csv")
    rows = []
    for (name, dose), group in source[source.identity_and_unit_verified].groupby(
        ["name", "dose_uM"]
    ):
        series = (
            curves[curves.name.eq(name)]
            .dropna(subset=["observed"])
            .set_index("dose_uM")
            .observed
        )
        lower = series[series.index <= dose]
        upper = series[series.index >= dose]
        lo = lower.index.max() if len(lower) else None
        hi = upper.index.min() if len(upper) else None
        valid = lo is not None and hi is not None
        if not valid:
            relation = "outside measured range"
        elif lo == hi:
            relation = "same nominal dose"
        else:
            relation = "two measured brackets"
        primary = group.primary_rna.median()
        replication = group.replication_rna.median()
        rows.append(
            {
                "name": name,
                "rna_uM": dose,
                "experiments": len(group),
                "median_primary_rna": primary,
                "median_replication_rna": replication,
                "positive_both_medians": primary > 0 and replication > 0,
                "all_experiments_positive_both": bool(
                    (group[["primary_rna", "replication_rna"]] > 0).all().all()
                ),
                "abundance_comparison": relation,
                "lower_uM": lo,
                "upper_uM": hi,
                "lower_log2": lower.at[lo] if lo is not None else np.nan,
                "upper_log2": upper.at[hi] if hi is not None else np.nan,
                "both_observations_above_half": bool(
                    lower.at[lo] > -1 and upper.at[hi] > -1
                )
                if valid
                else None,
            }
        )
    write(pd.DataFrame(rows), ROOT / "rna_doses.csv")


if __name__ == "__main__":
    main()
