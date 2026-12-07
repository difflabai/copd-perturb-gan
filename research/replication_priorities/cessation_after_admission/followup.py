"""Compare SAVE's tabulated quit rates with the full randomized denominators."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import effect, read, rendered, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    write = parser.parse_args().write
    results = []
    for r in read(HERE / "followup.csv"):
        week = int(r["week"])
        x, y = [int(r[arm + "_events"]) for arm in ("active", "control")]
        n, m = [int(r[arm + "_randomized"]) for arm in ("active", "control")]
        a, b = [int(r[arm + "_table_denominator"]) for arm in ("active", "control")]
        if week in (12, 52):
            (target,) = read(HERE / f"week{week}" / "evaluation.csv")
            if [
                int(target[k])
                for k in (
                    "active_events",
                    "active_total",
                    "control_events",
                    "control_total",
                )
            ] != [x, n, y, m]:
                raise ValueError("Forecast target differs from the reported counts")
        for label, an, bn in (
            ("published table", a, b),
            ("documented per randomized", n, m),
        ):
            results.append(
                [
                    week,
                    label,
                    x,
                    an,
                    y,
                    bn,
                    *rendered([x / an - y / bn, *effect(x, an, y, bn)]),
                ]
            )
    table(
        HERE / "contrasts.csv",
        [
            "week",
            "denominator",
            "active_events",
            "active_n",
            "control_events",
            "control_n",
            "difference",
            "lower95",
            "upper95",
        ],
        results,
        write,
    )
    # The paper gives conflicting numbers available at week 52. Use the
    # primary outcome counts and keep each stated missingness scheme visible.
    last = next(r for r in read(HERE / "followup.csv") if int(r["week"]) == 52)
    x, y, n, m = (
        int(last[key])
        for key in (
            "active_events",
            "control_events",
            "active_randomized",
            "control_randomized",
        )
    )
    flow = {r["arm"]: r for r in read(HERE / "week52_flow.csv")}

    def unassessed(arm):
        row = flow[arm]
        return int(row["randomized"]) - int(row["attended"]) - int(row["death"])

    missing = [
        (
            "table 2 implied",
            n - int(last["active_table_denominator"]),
            m - int(last["control_table_denominator"]),
        ),
        (
            "flow diagram excluding known deaths",
            unassessed("active"),
            unassessed("control"),
        ),
    ]
    bounds = [
        [label, a, b, *rendered([x / n - (y + b) / m, (x + a) / n - y / m])]
        for label, a, b in missing
    ]
    table(
        HERE / "missing.csv",
        [
            "source",
            "active_unknown",
            "control_unknown",
            "lowest_difference",
            "highest_difference",
        ],
        bounds,
        write,
    )


if __name__ == "__main__":
    main()
