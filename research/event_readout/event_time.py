"""Bound individual gains in restricted first-event-free time from two Kaplan–Meier curves."""

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, kron, vstack

from readout import TIMING, rows, write


def marginal(segments):
    previous, boundary = 1.0, 0.0
    times, masses = [], []
    for row in segments:
        start, end, survival = [
            float(row[k])
            for k in ("start_month", "end_month", "admission_free_probability")
        ]
        if start != boundary or end <= start or not 0 <= survival <= previous:
            raise ValueError("Invalid survival steps")
        if survival < previous:
            times.append(start)
            masses.append(previous - survival)
        previous, boundary = survival, end
    if boundary != 12:
        raise ValueError("Expected a 12-month horizon")
    if previous > 0:
        times.append(12.0)
        masses.append(previous)
    return np.array(times), np.array(masses)


def attainable(indicator, constraints, margins):
    optima = []
    for direction in (1, -1):
        result = linprog(
            direction * indicator.ravel().astype(float),
            A_eq=constraints,
            b_eq=margins,
            bounds=(0, None),
            method="highs",
        )
        if not result.success or not np.allclose(
            constraints @ result.x, margins, atol=1e-8, rtol=0
        ):
            raise ValueError("Could not reproduce both marginal time distributions")
        optima.append(float(indicator.ravel() @ result.x))
    return optima


def analyze():
    steps = rows(TIMING / "curve_steps.csv")
    (a, pa), (c, pc) = [
        marginal([r for r in steps if r["arm"] == arm]) for arm in ("NIV", "control")
    ]
    constraints = vstack(
        [
            kron(eye(len(a)), csr_matrix(np.ones((1, len(c))))),
            kron(csr_matrix(np.ones((1, len(a)))), eye(len(c))),
        ],
        format="csr",
    )
    rhs = np.r_[pa, pc]
    duration = np.subtract.outer(a, c)
    results = []
    for threshold in (1, 2.99, 3, 3.01, 6):
        gain = attainable(duration >= threshold, constraints, rhs)
        loss = attainable(duration <= -threshold, constraints, rhs)
        results.append(
            dict(
                months=threshold,
                gain_min=gain[0],
                gain_max=gain[1],
                loss_min=loss[0],
                loss_max=loss[1],
            )
        )
    write("time_bounds.csv", results)
    write(
        "time_summary.csv",
        [
            dict(
                active_mean_months=a @ pa,
                control_mean_months=c @ pc,
                unadjusted_mean_gain=a @ pa - c @ pc,
                active_end_risk=1 - pa[a == 12].sum(),
                control_end_risk=1 - pc[c == 12].sum(),
            )
        ],
    )


if __name__ == "__main__":
    analyze()
