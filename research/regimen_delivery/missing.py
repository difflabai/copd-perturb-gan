"""Bound CAT and SGRQ response when some randomized participants lack a classification."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    coverage = pd.read_csv(ROOT / "coverage.csv")
    source = pd.read_csv(ROOT / "source.csv").assign(study="source")
    target = pd.read_csv(ROOT / "target.csv")
    counts = pd.concat([source, target], ignore_index=True)
    keys = ["study", "endpoint", "arm"]
    data = counts.merge(
        coverage, on=keys, how="outer", validate="one_to_one", indicator=True
    )
    if (data._merge != "both").any() or (
        (data.events > data.classified) | (data.classified > data.total)
    ).any():
        raise ValueError("Inconsistent outcome coverage")
    rows = []
    for (study, ep), g in data.groupby(["study", "endpoint"], sort=False):
        a, b = g.set_index("arm").loc[["simpler", "reference"]].itertuples()
        lower = a.events / a.total - (b.events + b.total - b.classified) / b.total
        upper = (a.events + a.total - a.classified) / a.total - b.events / b.total
        rows.append(
            {
                "study": study,
                "endpoint": ep,
                "simpler_classified": a.classified,
                "reference_classified": b.classified,
                "difference_among_classified": a.events / a.classified
                - b.events / b.classified,
                "lower_bound": lower,
                "upper_bound": upper,
            }
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "missing_bounds.csv", index=False, float_format="%.15g"
    )


if __name__ == "__main__":
    main()
