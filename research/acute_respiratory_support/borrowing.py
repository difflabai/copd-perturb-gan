"""Sensitivity to common effects using exact conditional likelihoods for RENOVATE."""

import argparse
from copy import deepcopy

import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import brentq
from scipy.special import expit, gammaln, logit, logsumexp
from scipy.stats import nchypergeom_fisher
from score import counts, load_observations, save_or_check

LIMIT = 1.55
PROBABILITY = 0.992
WEIGHTS = (0.0, 0.05, 0.1, 0.25, 0.5, 1.0)


def log_choose(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


def conditional(grid, pair):
    (a, n), (c, m) = pair
    total = a + c
    k = np.arange(max(0, total - m), min(n, total) + 1)
    base = log_choose(n, k) + log_choose(m, total - k)
    log_p = (
        a * grid
        - logsumexp(base[None, :] + grid[:, None] * k, axis=1)
        + log_choose(n, a)
        + log_choose(m, c)
    )
    check = np.array([len(grid) // 3, len(grid) // 2, 2 * len(grid) // 3])
    expected = nchypergeom_fisher.logpmf(a, n + m, n, total, np.exp(grid[check]))
    np.testing.assert_allclose(log_p[check], expected, atol=1e-8)
    return log_p - log_p.max()


def scenario(cohorts, grid, prior_sd, excluded=()):
    tables = {
        k: conditional(grid, counts(v)) for k, v in cohorts.items() if k not in excluded
    }
    target = tables.pop("copd") - 0.5 * (grid / prior_sd) ** 2
    external = sum(tables.values())

    def posterior(weight):
        logp = target + weight * external
        cdf = cumulative_trapezoid(np.exp(logp - logp.max()), grid, initial=0)
        cdf /= cdf[-1]
        return {
            "probability": np.interp(np.log(LIMIT), grid, cdf),
            "odds_ratio_quantiles": np.exp(
                np.interp([0.025, 0.5, 0.975], cdf, grid)
            ).tolist(),
        }

    curve = [posterior(w) | {"weight": w} for w in WEIGHTS]
    # Search for the earliest crossing even if the curve is not globally monotone.
    mesh = np.linspace(0, 1, 101)
    values = [posterior(w)["probability"] - PROBABILITY for w in mesh]
    first = None
    for i, value in enumerate(values):
        if value >= 0:
            first = (
                0.0
                if i == 0
                else brentq(
                    lambda w: posterior(w)["probability"] - PROBABILITY,
                    mesh[i - 1],
                    mesh[i],
                )
            )
            break
    return {
        "curve": curve,
        "first_crossing": first,
        "probability_by_percent_weight": [float(v + PROBABILITY) for v in values],
    }


def run():
    cohorts = load_observations()["renovate"]
    grid = np.linspace(-12, 12, 6001)
    main = scenario(cohorts, grid, 2.5)
    fine = scenario(cohorts, np.linspace(-12, 12, 12001), 2.5)
    for x, y in zip(main["curve"], fine["curve"], strict=True):
        assert abs(x["probability"] - y["probability"]) < 0.0001
    alt = deepcopy(cohorts)
    alt["covid"]["mask"]["total"] = 437
    q = cohorts["copd"]["mask"]["events"] / cohorts["copd"]["mask"]["total"]
    return {
        "primary": main,
        "wider_prior": scenario(cohorts, grid, 5.0),
        "omit": {
            key: scenario(cohorts, grid, 2.5, (key,))
            for key in cohorts
            if key != "copd"
        },
        "covid_437": scenario(alt, grid, 2.5),
        "margin_absolute_increase": expit(logit(q) + np.log(LIMIT)) - q,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    save_or_check("borrowing.json", run(), parser.parse_args().write)
