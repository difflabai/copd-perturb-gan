"""Rebuild randomized development cells using pretreatment function and later outcomes."""

import argparse
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table
from functional_checkpoint.development import source_file

EXPECTED = 51


def records(path):
    parts = []
    for sheet, arm in [
        ("expt group (n=25)", "active"),
        ("ctrl group (n=26)", "control"),
    ]:
        r = (
            pd.read_excel(path, sheet_name=sheet, header=2)
            .dropna(subset=["Participant"])
            .set_index("Participant")
        )
        start = r["6MWD pre (m)"].astype("Float64")
        parts.append(
            pd.DataFrame(
                {
                    "arm": arm,
                    "marker": start,
                    "success": r["6MWD post (m)"].astype("Float64") - start >= 30,
                }
            )
        )
    return pd.concat(parts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    rows = records(source_file(args.source))
    if (
        len(rows) != EXPECTED
        or not rows.index.is_unique
        or rows.index.hasnans
        or rows.arm.isna().any()
    ):
        raise ValueError("Unexpected source inventory")
    cut = float(rows.marker.median())
    available = rows.dropna(subset=["marker"]).copy()
    available["lower"] = (available.marker <= cut).astype(int)
    cells, flow = [], []
    for (arm, low), part in available.groupby(["arm", "lower"], sort=True):
        events = int(part.success.sum())
        cells.append([f"{arm}_{low}", len(part), events])
        flow.append([arm, low, len(part), part.success.count(), events])
    if len(cells) != 4 or any(n < 2 for _, n, _ in cells):
        raise ValueError("Insufficient development support")
    table(HERE / "development.csv", ["profile", "n", "events"], cells, args.write)
    table(
        HERE / "source_cells.csv",
        ["arm", "lower", "participants", "assessed", "successes"],
        flow,
        args.write,
    )
    table(
        HERE / "source_cutoff.csv",
        ["baseline_median", "included_arms", "baseline_available"],
        [[cut, len(rows), len(available)]],
        args.write,
    )


if __name__ == "__main__":
    main()
