"""Bound the direction and magnitude of the contrasts without assuming paired identities."""

import argparse
from itertools import permutations

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from points import CONDITIONS, HERE, save

HIGH = {"2A": True, "2B": False, "1": False, "6B": True, "2D": False, "2E": False}


def favorable_limits(center, error, inner):
    """Intervals for order statistics, allowing unresolved interiors to range from min to max."""
    v = np.sort(center)
    low = v.copy()
    high = v.copy()
    if inner:
        assert len(center) == 4
        low[1:-1] = low[0]
        high[1:-1] = high[-1]
    return np.stack([v, low - error, high + error])


def pair_range(test, control):
    assert test.shape == control.shape
    changes = test[None, :] - np.asarray(list(permutations(control)))
    good = (changes > 0).sum(axis=1)
    return good.min(), good.max(), changes.min(), changes.max()


def groups(cal, pixels):
    curves = {}
    summary = []
    for r in pixels.itertuples():
        direction = 1 if HIGH[r.figure] else -1
        scale = cal.loc[r.figure]
        y = np.array([getattr(r, f"y{j + 1}") for j in range(r.count)])
        raw = y * scale.slope + scale.intercept
        err = abs(scale.slope) * (r.error_px + scale.max_residual_px)
        data = favorable_limits(raw * direction, err, r.any_inner)
        assert (data[1] <= data[0]).all() and (data[0] <= data[2]).all()
        key = (r.figure, r.condition, r.acy_um)
        curves[key] = data
        summary.append(
            {
                "figure": r.figure,
                "condition": r.condition,
                "acy_um": r.acy_um,
                "donors": r.donors,
                "plotted_n": r.count,
                "mean": raw.mean(),
                "min": raw.min(),
                "max": raw.max(),
                "pixel_error_units": err,
                "mean_lo": (data * direction).mean(axis=1).min(),
                "mean_hi": (data * direction).mean(axis=1).max(),
            }
        )
    return curves, pd.DataFrame(summary)


def contrast(ref, active, direction, n):
    obs = pair_range(active[0], ref[0])
    worst = pair_range(active[1], ref[2])
    best = pair_range(active[2], ref[1])
    delta = (active[0] - ref[0]).mean()
    minimum = active[1].mean() - ref[2].mean()
    maximum = active[2].mean() - ref[1].mean()
    assert minimum <= delta + 1e-8 <= maximum + 1e-8
    # The single-donor experiment has two technical replicates and contributes one sign.
    if n == 1:
        good = int(delta > 0)
        lo = hi = good
        min_limit = int(minimum > 0)
        max_limit = int(maximum > 0)
    else:
        lo, hi = obs[:2]
        min_limit, max_limit = worst[0], best[1]
    return {
        "donors": n,
        "vehicle": ref[0].mean() * direction,
        "treated": active[0].mean() * direction,
        "ratio_displayed": active[0].mean() / ref[0].mean(),
        "treated_minus_vehicle": delta * direction,
        "favorable": delta,
        "lower": minimum,
        "upper": maximum,
        "pairings": len(list(permutations(range(n)))),
        "min_improved": lo,
        "max_improved": hi,
        "min_improved_stress": min_limit,
        "max_improved_stress": max_limit,
        "p_if_all_signs_match": binomtest(n, n, 0.5).pvalue,
    }


def estimate(curves, summary):
    rows = []
    for (fig, c, amount), v in curves.items():
        if amount == 0:
            continue
        n = int(summary[summary.figure == fig].donors.max())
        ref = curves[(fig, c, 0.0)]
        direction = 1 if HIGH[fig] else -1
        r = contrast(ref, v, direction, n)
        rec = {"figure": fig, "condition": c, "acy_um": amount, **r}
        if fig.startswith("2"):
            rec.update(
                {
                    "ratio_if_log10": 10 ** (r["treated_minus_vehicle"]),
                    "ratio_if_log10_low": 10
                    ** min(r["lower"] * direction, r["upper"] * direction),
                    "ratio_if_log10_high": 10
                    ** max(r["lower"] * direction, r["upper"] * direction),
                }
            )
        if fig == "6B":
            rec["fraction_gap"] = r["favorable"] / (100 - ref[0].mean())
        if fig.startswith("2") and c != CONDITIONS[fig][0]:
            zero = CONDITIONS[fig][0]
            base = curves[(fig, zero, 0.0)]
            acy = curves[(fig, zero, amount)]
            prior = contrast(base, acy, direction, n)
            gap = base[0].mean() - ref[0].mean()
            rec.update(
                {
                    "challenge_loss": gap,
                    "unchallenged_difference": prior["favorable"],
                    "extra_over_unchallenged": r["favorable"] - prior["favorable"],
                    "extra_low": r["lower"] - prior["upper"],
                    "extra_high": r["upper"] - prior["lower"],
                    "fraction_gap": r["favorable"] / gap if gap > 0 else np.nan,
                }
            )
        rows.append(rec)
    return pd.DataFrame(rows)


def decide(table):
    selected = (
        table[
            ((table.figure.isin(["2A", "2B"])) & (table.condition == "50"))
            | ((table.figure == "6B") & (table.acy_um == 10))
        ]
        .copy()
        .set_index("figure")
    )
    assert selected.shape[0] == 3
    majority = selected.min_improved_stress > selected.donors / 2
    gates = {
        "all_means_favorable": (selected.lower > 0).all(),
        "barrier_majority": majority[["2A", "2B"]].any(),
        "transport_majority": majority["6B"],
    }
    gates["seek_replication"] = all(gates.values())
    return pd.DataFrame([gates])


def main(write):
    cal = pd.read_csv(HERE / "calibration.csv", dtype={"figure": str}).set_index(
        "figure"
    )
    cells = pd.read_csv(HERE / "pixels.csv", dtype={"figure": str, "condition": str})
    curves, summary = groups(cal, cells)
    comp = estimate(curves, summary)
    gate = decide(comp)
    for key, table in [
        ("measurements", summary),
        ("effects", comp),
        ("decision", gate),
    ]:
        save(key, table, write)
    print(
        comp[
            [
                "figure",
                "condition",
                "acy_um",
                "vehicle",
                "treated",
                "favorable",
                "lower",
                "upper",
                "min_improved_stress",
                "max_improved_stress",
                "extra_over_unchallenged",
                "fraction_gap",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(gate.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)
