"""Convert marked curve coordinates to cumulative repeat exacerbations per participant."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    visits = read(ROOT / "visits.csv")
    frozen = {
        row["method"]: float(row["estimate"])
        for row in read(ROOT.parent / "prospective" / "forecasts.csv")
    }
    tolerance_px = 4
    results, historical = [], []
    for row in visits:
        trial, day = row["trial"], int(row["day"])
        # The plotted x range runs from day 0 at pixel 58 to day 364 at pixel 557.
        if int(row["x_px"]) != round(58 + (557 - 58) * day / 364):
            raise ValueError(f"Unexpected x coordinate for {trial} day {day}")
        zero, one = int(row["y_zero_px"]), int(row["y_one_px"])
        active, control = [
            (zero - float(row[k])) / (zero - one)
            for k in ("dupilumab_y_px", "placebo_y_px")
        ]
        radius = tolerance_px / (zero - one)
        ratio = active / control
        low, high = (
            (active - radius) / (control + radius),
            (active + radius) / (control - radius),
        )
        results.append(
            [
                trial,
                day,
                f"{active:.4f}",
                f"{control:.4f}",
                f"{control - active:.4f}",
                f"{ratio:.4f}",
                f"{low:.4f}",
                f"{high:.4f}",
            ]
        )
        if day == 90:
            for name, value in frozen.items():
                historical.append(
                    [
                        trial,
                        name,
                        f"{value:.6f}",
                        f"{abs(ratio - value):.6f}",
                        "yes" if low <= value <= high else "no",
                    ]
                )
    table(
        ROOT / "timecourse.csv",
        [
            "trial",
            "day",
            "dupilumab_mean_count",
            "placebo_mean_count",
            "attacks_averted_per_participant",
            "count_ratio",
            "ratio_low_graphic_sensitivity",
            "ratio_high_graphic_sensitivity",
        ],
        results,
        args.write,
    )
    table(
        ROOT / "historical_distances.csv",
        [
            "trial",
            "frozen_target_method",
            "estimate",
            "absolute_distance_to_source_day_90",
            "inside_graphic_sensitivity",
        ],
        historical,
        args.write,
    )


if __name__ == "__main__":
    main()
