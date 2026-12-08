"""Bound responder counts without choosing a unique path through overlapping plot lines."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from figure import PANELS, SCALE, ZERO, image_data
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment, linprog
from scipy.sparse import csc_matrix, vstack
from source import HERE, design, save


def grid_paths(im, arm):
    left, right, top = PANELS[arm]
    # Four pixels on the endpoint grid are 22 steps. A path gets extra room for rasterization.
    grid = np.arange(top - 50, ZERO + 41, 4.0)
    start, end = np.meshgrid(grid, grid)
    start, end = start.ravel(), end.ravel()
    missed = np.zeros(len(start), dtype=int)
    for x in np.rint(
        np.linspace(left + 0.12 * (right - left), left + 0.88 * (right - left), 51)
    ).astype(int):
        t = (x - left) / (right - left)
        dist = distance_transform_edt(im[:, x] >= 165)
        missed += dist[np.rint(start * (1 - t) + end * t).astype(int)] > 8
    keep = missed <= 2
    start, end = start[keep], end[keep]
    # In the central part of each panel only participant traces remain above the axis.
    rows = []
    for x in np.rint(
        np.linspace(left + 0.35 * (right - left), left + 0.65 * (right - left), 9)
    ).astype(int):
        t = (x - left) / (right - left)
        cross = (1 - t) * start + t * end
        bands = np.flatnonzero(np.diff(np.r_[False, im[:, x] < 150, False])).reshape(
            -1, 2
        )
        for a, b in bands:
            if a < top or b > ZERO - 7 or b - a < 7:
                continue
            rows.append(
                csc_matrix(((cross >= a - 8) & (cross <= b + 8))[None, :], dtype=float)
            )
    return (ZERO - start) * SCALE, (ZERO - end) * SCALE, vstack(rows, format="csc")


def solutions(im, arm, margin):
    b, e, bands = grid_paths(im, arm)
    # A line can represent multiple overlapping participants. Uncertain paths remain available.
    change = e - b
    if arm == "Interv":
        measured = design()
        final = pd.read_csv(HERE / "six_months.csv").set_index("id").steps.dropna()
        groups = []
        min_events = []
        max_events = []
        for key, y in final.items():
            idx = np.flatnonzero(abs(e - y) <= margin)
            if key in measured.index:
                x = measured.loc[key, "steps_pre"]
                idx = idx[abs(b[idx] - x) <= margin]
                event = bool(y - x >= 600)
                low = high = np.full(len(idx), event)
            else:
                low = change[idx] >= 600 + margin
                high = change[idx] >= 600 - margin
            assert len(idx) > 0, key
            groups.append(idx)
            min_events.append(low)
            max_events.append(high)
        ids = np.concatenate(groups)
        constraint = bands[:, ids]
        group_rows = np.repeat(np.arange(len(groups)), [len(g) for g in groups])
        totals = csc_matrix(
            (np.ones(len(ids)), (group_rows, np.arange(len(ids)))),
            shape=(len(groups), len(ids)),
        )
        counts = np.ones(len(groups))
        low = np.concatenate(min_events)
        high = np.concatenate(max_events)
        n = len(groups)
    else:
        n = 35
        constraint = bands
        totals = csc_matrix(np.ones((1, len(b))))
        counts = [n]
        low = change >= 600 + margin
        high = change >= 600 - margin
    kwargs = {
        "A_ub": -constraint,
        "b_ub": -np.ones(constraint.shape[0]),
        "A_eq": totals,
        "b_eq": counts,
        "bounds": (0, None),
        "method": "highs",
    }
    a = linprog(low.astype(float), **kwargs)
    z = linprog(-high.astype(float), **kwargs)
    if not (a.success and z.success):
        raise RuntimeError(f"Plot model infeasible: {a.message}, {z.message}")
    return {
        "arm": arm,
        "margin_steps": margin,
        "with_outcome": n,
        "lower_gain_count": int(np.ceil(a.fun - 1e-5)),
        "upper_gain_count": int(np.floor(-z.fun + 1e-5)),
        "required_ink_bands": len(kwargs["b_ub"]),
    }


def check_lines(write):
    measured = design()[["steps_pre", "steps_post"]].to_numpy()
    g = (
        pd.read_csv(HERE / "figure_traces.csv")
        .query("arm=='Interv'")[["baseline", "six_months"]]
        .to_numpy()
    )
    distance = np.max(abs(measured[:, None, :] - g[None, :, :]), axis=2)
    i, j = linear_sum_assignment(np.where(distance <= 160, distance, 1e6))
    ok = distance[i, j] <= 160
    d = pd.DataFrame(
        [
            {
                "exact_pairs": len(measured),
                "distinct_trace_matches": ok.sum(),
                "max_endpoint_error": distance[i[ok], j[ok]].max(),
                "max_gain_error": abs(
                    np.diff(measured[i[ok]], axis=1) - np.diff(g[j[ok]], axis=1)
                ).max(),
            }
        ]
    )
    save(d, "plot_validation.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    im = image_data(a.cache)
    check_lines(a.write)
    rows = [solutions(im, arm, margin) for margin in (200, 300) for arm in PANELS]
    save(pd.DataFrame(rows), "plot_bounds.csv", a.write)
