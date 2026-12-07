"""Cross-check grouped predictions with individual-outcome metrics and clinical intervals."""

import numpy as np
from sklearn.metrics import brier_score_loss, roc_auc_score
from statsmodels.stats.proportion import confint_proportions_2indep
from study import load

results = load("results")
forecasts = load("forecasts")
for name, group in load("validation").items():
    n = np.array(group["patients"])
    deaths = np.array(group["died"])
    assert (n.sum(), deaths.sum()) == {"uk": (1725, 132), "jamshoro_icu": (162, 21)}[
        name
    ]
    people = np.repeat(np.arange(7), n)
    y = np.concatenate([np.arange(k) < d for k, d in zip(n, deaths, strict=True)])
    for method, record in results["external"][name]["models"].items():
        p = np.take(forecasts[method], np.minimum(5, people))
        low = people <= 1
        np.testing.assert_allclose(
            [record["brier"], record["low_brier"], record["auc"]],
            [
                brier_score_loss(y, p),
                brier_score_loss(y[low], p[low]),
                roc_auc_score(y, p),
            ],
            atol=1e-12,
        )
        for cutoff, selected in record["thresholds"].items():
            accept = p <= float(cutoff)
            assert (selected["patients"], selected["deaths"]) == (
                accept.sum(),
                y[accept].sum(),
            )


def check_intervals(item):
    if isinstance(item, dict) and "difference" in item and "events" in item:
        a, b = item["events"]
        h, u = item["sizes"]
        ci = confint_proportions_2indep(a, h, b, u, method="newcomb", compare="diff")
        np.testing.assert_allclose(item["ci"], ci, atol=1e-12)
    elif isinstance(item, dict):
        for value in item.values():
            check_intervals(value)
    elif isinstance(item, list):
        for value in item:
            check_intervals(value)


clinical = results["trial"]
check_intervals(clinical)
assert not results["advance_model"]
np.testing.assert_allclose(clinical["days_saved"]["total"], 4.2)
np.testing.assert_allclose(
    clinical["service_cost"]["break_even_value_per_day"], 218.7 / 4.2
)
bounds = clinical["readmission_by_score_bounds"]["standardized"]
w = 74 / 118


# Reweight each score stratum to the combined randomized distribution.
def standardized(home_score_one, ward_score_one):
    home = (22 - home_score_one) / 17 * (1 - w) + home_score_one / 43 * w
    ward = (23 - ward_score_one) / 27 * (1 - w) + ward_score_one / 31 * w
    return home - ward


corners = [standardized(h, u) for h in (5, 22) for u in (0, 23)]
np.testing.assert_allclose(bounds, [min(corners), max(corners)])
print(
    "Verified participant-level scores, triage counts, risk intervals and allocation bounds."
)
