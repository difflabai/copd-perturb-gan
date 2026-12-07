"""Compare high versus low eosinophil groups using the published rate ratios."""

import argparse
import sys
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "risk_readout"))
from calibrate import read, table


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    rows = defaultdict(dict)
    for row in read(HERE / "exacerbation_rates.csv"):
        rows[row["series"]][row["marker"]] = row
    out = []
    # Widen each published marginal 95% interval on the log scale to 97.5%.
    # Bonferroni then permits an approximate joint 95% comparison without a covariance estimate.
    multiplier = NormalDist().inv_cdf(0.9875) / NormalDist().inv_cdf(0.975)
    for series, groups in rows.items():
        low, high = groups["EOS <100"], groups["EOS >=300"]
        ratios = []
        limits = []
        for row in (low, high):
            rr = float(row["rate_ratio"])
            ratios.append(rr)
            limits.append(
                [
                    rr * (float(row[k]) / rr) ** multiplier
                    for k in ("lower95", "upper95")
                ]
            )
        out.append(
            [
                series,
                *[
                    f"{x:.10f}"
                    for x in (
                        ratios[1] / ratios[0],
                        limits[1][0] / limits[0][1],
                        limits[1][1] / limits[0][0],
                    )
                ],
            ]
        )
    table(
        HERE / "exacerbation_interaction.csv",
        [
            "series",
            "high_vs_low_ratio_of_rate_ratios",
            "approx_lower95",
            "approx_upper95",
        ],
        out,
        cli.parse_args().write,
    )


if __name__ == "__main__":
    main()
