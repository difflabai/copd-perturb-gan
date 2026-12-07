"""Range of plug-in Greenwood variances compatible with the risk-table intervals."""

import numpy as np

# Figures 2A and 3A, baseline and days 100, 200, 300. Order matches forecast.ARMS.
AT_RISK = {
    "severe": [[190, 180, 172, 164], [198, 178, 162, 154]],
    "moderate_or_severe": [[190, 122, 84, 63], [198, 100, 70, 52]],
}


def variance_range(survival, counts):
    """Bound unknown event times, ties and risk sets between observed grid points."""
    # A(t) is remaining area through the restricted horizon. Monotonicity
    # bounds each one-day integral between the right and left rectangles.
    low = np.r_[np.cumsum(survival[1:][::-1])[::-1], 0.0]
    high = np.r_[np.cumsum(survival[:-1][::-1])[::-1], 0.0]
    group = np.arange(len(survival) - 1) // 100
    y_start, y_end = np.asarray(counts)[group], np.asarray(counts)[group + 1]
    ratio = survival[:-1] / survival[1:]
    assert (ratio >= 1).all() and (y_end > 0).all()
    return np.array(
        [
            np.sum(low[1:] ** 2 * np.log(ratio) / y_start),
            np.sum(high[:-1] ** 2 * (ratio - 1) / y_end),
        ]
    )


def grouped_uncertainty(curves, endpoint):
    # At day 400 both published risk sets are zero. Stop at the final supported
    # positive landmark for the uncertainty analysis.
    survival = 1 - curves[:301]
    areas = ((survival[:-1] + survival[1:]) / 2).sum(axis=0)
    diff = float(areas[1] - areas[0])
    var = sum(
        variance_range(s, counts)
        for s, counts in zip(survival.T, AT_RISK[endpoint], strict=True)
    )
    se = np.sqrt(var)
    return {
        "horizon_days": 300,
        "treatment_minus_sham_days": diff,
        "se_range_days": se.tolist(),
        "wider_approximate_95_interval": [diff - 1.96 * se[1], diff + 1.96 * se[1]],
        "narrower_approximate_95_interval": [diff - 1.96 * se[0], diff + 1.96 * se[0]],
    }
