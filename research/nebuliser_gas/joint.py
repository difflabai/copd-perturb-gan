"""Enumerate possible paired tables from published early and late counts."""

from math import erf, sqrt
from statistics import NormalDist

Z95 = NormalDist().inv_cdf(0.975)


def possibilities(record, max_union=None):
    n = record["n"]
    early, late = record["early_positive"], record["late_positive"]
    candidates = []
    for both in range(max(0, early + late - n), min(early, late) + 1):
        union = early + late - both
        if max_union is not None and union > max_union:
            continue
        delta = (late - early) / n
        discordant = early + late - 2 * both
        se = sqrt((discordant / n - delta**2) / n)
        interval = [100 * (delta + direction * Z95 * se) for direction in (-1, 1)]
        p = 1 - erf(abs(delta / se) / sqrt(2)) if se else float(delta == 0)
        candidates.append(
            {
                "both": both,
                "total_by_early": [n - early, early],
                "events_by_early": [late - both, both],
                "paired_ci_percent": interval,
                "paired_p": p,
            }
        )
    return candidates


def reconstruct(record):
    # The first interval is printed to 0.1 percentage point. The second
    # differs at one endpoint by 0.15 point under the same formula.
    candidates = [
        c
        for c in possibilities(record)
        if max(
            abs(x - y)
            for x, y in zip(
                c["paired_ci_percent"],
                record["paired_difference_percent_ci"],
                strict=True,
            )
        )
        <= 0.2
        and abs(c["paired_p"] - record["paired_p"]) <= 0.005
    ]
    if len(candidates) != 1:
        raise ValueError("Paired inference is ambiguous under the stated precision")
    return candidates[0]
