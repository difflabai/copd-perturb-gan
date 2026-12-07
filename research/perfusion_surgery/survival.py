"""Recover death-probability step paths and integrate survival by randomized arm."""

import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np
import pymupdf

ROOT = Path(__file__).resolve().parent
# Sequence numbers of the two survival paths in each original Figure 1 panel.
PATHS = {"A1": 139, "A2": 122, "A3": 105, "B1": 37, "B2": 20, "B3": 3}


def read_steps(page):
    ds = {d["seqno"]: d for d in page.get_drawings()}
    curves = {}
    for panel, seq in PATHS.items():
        axes = ds[seq + 2]["items"]
        y_one = axes[1][1].y
        y_zero = axes[5][1].y
        x_zero = axes[7][1].x
        x_ten = ds[seq + 12]["items"][0][1].x
        assert 117 < x_ten - x_zero < 121 and 90 < y_zero - y_one < 93
        for i, arm in enumerate(["medical", "surgery"]):
            path = ds[seq + i]
            assert (
                (0.48 < path["color"][0] < 0.49)
                if arm == "medical"
                else (0.67 < path["color"][0] < 0.68)
            )
            line = path["items"]
            assert all(item[0] == "l" for item in line)
            points = np.asarray([tuple(line[0][1]), *[tuple(item[2]) for item in line]])
            x = 10 * (points[:, 0] - x_zero) / (x_ten - x_zero)
            y = (y_zero - points[:, 1]) / (y_zero - y_one)
            assert np.all(np.diff(x) >= -1e-5) and np.all(np.diff(y) >= -1e-5)
            assert abs(x[0]) < 0.001 and abs(y[0]) < 0.001 and x[-1] > 7
            changes = np.r_[True, np.diff(y) > 1e-6]
            curves[panel, arm] = (np.maximum(0, x[changes]), np.maximum(0, y[changes]))
    return curves


def death(curve, times):
    x, y = curve
    return y[np.maximum(0, np.searchsorted(x, times, side="right") - 1)]


def snapshot(times, delta, area, t):
    j = np.searchsorted(times, t)
    return {
        "survival_difference": round(float(delta[j]), 6),
        "months_alive_difference": round(12 * float(area[j]), 5),
    }


# After early postoperative losses, find the last upward passage through
# zero, when positive survival or accumulated time then persists to year 7.
def sustained(times, values, continuous):
    if values[-1] <= 0:
        return None
    i = np.where(values <= 0)[0][-1]
    if not continuous or values[i + 1] == values[i]:
        return round(float(times[i + 1]), 4)
    return round(
        float(
            times[i]
            - values[i] * (times[i + 1] - times[i]) / (values[i + 1] - values[i])
        ),
        4,
    )


def endpoints(curves):
    results = {}
    for panel in PATHS:
        med, surg = [curves[panel, arm] for arm in ("medical", "surgery")]
        times = np.unique(np.concatenate(([0, 0.25, 1, 3, 5, 7], med[0], surg[0])))
        times = times[times <= 7]
        delta = death(med, times) - death(surg, times)
        area = np.r_[0, np.cumsum(np.diff(times) * delta[:-1])]

        results[panel] = {
            "horizons": {
                str(t): snapshot(times, delta, area, t) for t in (0.25, 1, 3, 5, 7)
            },
            "last_survival_crossover_year": sustained(times, delta, False),
            "last_time_alive_crossover_year": sustained(times, area, True),
        }
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    curves = read_steps(pymupdf.open(args.pdf)[2])
    periods = io.StringIO(newline="")
    writer = csv.writer(periods, lineterminator="\n")
    writer.writerow(["panel", "arm", "year", "cumulative_mortality"])
    for (panel, arm), (x, y) in curves.items():
        writer.writerows(
            (panel, arm, round(a, 7), round(b, 7)) for a, b in zip(x, y, strict=True)
        )
    for name, content in [
        ("mortality_steps.csv", periods.getvalue()),
        ("survival.json", json.dumps(endpoints(curves), indent=2) + "\n"),
    ]:
        if args.write:
            (ROOT / name).write_text(content)
        elif (ROOT / name).read_text() != content:
            raise ValueError(f"Survival extraction differs for {name}")
    print(
        "Verified twelve Figure 1 death curves and horizon-specific survival integrals"
    )
