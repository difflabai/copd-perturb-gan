"""Score the saved group forecasts against independently extracted walking results."""

import argparse
import pandas as pd

from source import HERE, csv_file

KEY = ["source", "method", "variant", "seed", "step", "mass", "slope"]


def score():
    f = pd.read_csv(HERE / "forecasts.csv", keep_default_na=False)
    obs = pd.read_csv(HERE / "external.csv").set_index("group")
    records = []
    for key, rows in f.groupby(KEY):
        impact = rows.query("group=='impact'").iloc[0]
        for shape, de in rows.query("group!='impact'").groupby("shape"):
            de = de.set_index("group").loc[["very_low", "higher"]]
            dy = de.mean_change_m - obs.loc[de.index, "mean_change_m"]
            dp = de.probability - obs.loc[de.index, "probability"]
            assert len(de) == 2
            records.append(
                dict(
                    zip(KEY, key),
                    shape=shape,
                    low_mean_m=de.mean_change_m.iloc[0],
                    higher_mean_m=de.mean_change_m.iloc[1],
                    low_rate=de.probability.iloc[0],
                    higher_rate=de.probability.iloc[1],
                    equal_group_mae_m=dy.abs().mean(),
                    equal_group_mae_pp=100 * dp.abs().mean(),
                    mean_contrast_error_m=dy.iloc[0] - dy.iloc[1],
                    rate_contrast_error_pp=100 * (dp.iloc[0] - dp.iloc[1]),
                    impact_mean_m=impact.mean_change_m,
                    impact_rate=impact.probability,
                    impact_abs_error_m=abs(
                        impact.mean_change_m - obs.at["impact", "mean_change_m"]
                    ),
                    impact_abs_error_pp=100
                    * abs(impact.probability - obs.at["impact", "probability"]),
                )
            )
    return pd.DataFrame(records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    csv_file(score(), "scores.csv", p.parse_args().write)
