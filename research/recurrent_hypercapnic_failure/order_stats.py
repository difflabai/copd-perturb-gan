"""Feasible incidence counts from three reported quartiles of integer admission counts."""

from itertools import pairwise, product
from math import ceil, floor

import numpy as np

METHODS = ("inverted_cdf", "averaged_inverted_cdf", "linear")


def count_options(n, quartiles, method, tolerance):
    # Applying the method to 0,...,n-1 identifies the ranks and interpolation
    # weight. The three quantile rank pairs do not overlap in these trial arms.
    ranks = np.quantile(np.arange(n), [0.25, 0.5, 0.75], method=method)
    if any(ceil(a) >= floor(b) for a, b in pairwise(ranks)):
        raise ValueError("This enumeration requires disjoint quantile ranks")
    weights = [v for rank in ranks for v in (1 - rank % 1, rank % 1) if v > 0]
    # Positive-weight values above this limit cannot attain any published quartile.
    cap = max(2, ceil((max(quartiles) + tolerance) / min(weights)) + 1)
    options = []
    for zero in range(n + 1):
        for one in range(n - zero + 1):

            def values(rank, zero=zero, one=one):
                if rank < zero:
                    return (0,)
                if rank < zero + one:
                    return (1,)
                return range(2, cap + 1)

            previous = 0
            for rank, target in zip(ranks, quartiles, strict=True):
                lo, hi = floor(rank), ceil(rank)
                frac = rank - lo
                pairs = (
                    ((v, v) for v in values(lo))
                    if lo == hi
                    else product(values(lo), values(hi))
                )
                right = [
                    b
                    for a, b in pairs
                    if previous <= a <= b
                    and abs((1 - frac) * a + frac * b - target) <= tolerance
                ]
                if not right:
                    break
                # The smallest possible endpoint leaves every later admissible rank available.
                previous = min(right)
            else:
                options.append((n - zero, n - zero - one))
    return options
