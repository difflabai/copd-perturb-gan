"""Score the frozen rules and quantify trial outcomes with their actual denominators."""

import argparse
import json
import math
from statistics import NormalDist

from forecast import ROOT, coefficients, forecasts, record


def score_interval(events, total):
    z = NormalDist().inv_cdf(0.975)
    p = events / total
    divisor = 1 + z**2 / total
    center = (p + z**2 / (2 * total)) / divisor
    radius = z * math.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / divisor
    return center - radius, center + radius


def difference(events, totals):
    rates = [e / n for e, n in zip(events, totals, strict=True)]
    control, guided = rates
    (cl, cu), (gl, gu) = (
        score_interval(e, n) for e, n in zip(events, totals, strict=True)
    )
    delta = guided - control
    return {
        "events": events,
        "assessed": totals,
        "risk": rates,
        "difference": delta,
        "ci95": [
            delta - math.hypot(guided - gl, cu - control),
            delta + math.hypot(gu - guided, control - cl),
        ],
    }


def analyze():
    dutch = json.loads((ROOT / "catch.json").read_text())
    uk = json.loads((ROOT / "pace.json").read_text())
    effects = {}
    for name in [
        "initial_antibiotics",
        "day30_failures",
        "one_year_serious_adverse_event",
    ]:
        effects["catch_" + name] = difference(dutch[name], dutch["randomized"])
    during = [
        a + b
        for a, b in zip(
            dutch["initial_antibiotics"], dutch["later_antibiotic_starts"], strict=True
        )
    ]
    effects["catch_initial_or_rescue"] = difference(during, dutch["randomized"])
    for name in ["initial_prescription", "week4_prescription", "week4_reported_use"]:
        observed = uk[name]
        effects["pace_" + name] = difference(observed["events"], observed["assessed"])
    observed = uk["week4_reported_use"]
    control, guided = [
        (e, n - observed_n, n)
        for e, observed_n, n in zip(
            observed["events"],
            observed["assessed"],
            uk["analysis_population"],
            strict=True,
        )
    ]
    missing_bounds = [
        guided[0] / guided[2] - (control[0] + control[1]) / control[2],
        (guided[0] + guided[1]) / guided[2] - control[0] / control[2],
    ]
    base, actual = effects["pace_initial_prescription"]["risk"]
    table = {}
    for name, p in forecasts(coefficients(), base).items():
        table[name] = {
            "forecast": p,
            "error": abs(actual - p),
            "brier": actual * (1 - p) ** 2 + (1 - actual) * p**2,
        }
    primary = table["primary"]
    passed = primary["forecast"] < base and all(
        primary["error"] < table[r]["error"]
        for r in (
            "count_odds_ratio",
            "count_risk_ratio",
            "count_risk_difference",
            "no_change",
        )
    )
    rule_counts = json.loads((ROOT / "catch_rules.json").read_text())
    # Both policies can be counted on the recorded first-day measurements.
    symptom_counts = [
        a + b
        for a, b in zip(
            rule_counts["symptoms_type1"],
            rule_counts["symptoms_type2_with_purulence"],
            strict=True,
        )
    ]
    crp_counts = rule_counts["peak_crp_at_least_50_first_day"]
    n = sum(dutch["randomized"])
    # The overlap in each arm is unknown. Bound the number with differing recommendations.
    lower = sum(abs(s - c) for s, c in zip(symptom_counts, crp_counts, strict=True))
    upper = sum(
        min(s + c, 2 * arm_n - s - c)
        for s, c, arm_n in zip(
            symptom_counts, crp_counts, dutch["randomized"], strict=True
        )
    )
    return {
        "catch_exploratory_rule_counts": {
            "n": n,
            "symptoms": sum(symptom_counts),
            "crp": sum(crp_counts),
            "net_difference": (sum(crp_counts) - sum(symptom_counts)) / n,
            "discordant_count_bounds": [lower, upper],
        },
        "effects": effects,
        "pace_missing_use_difference_bounds": missing_bounds,
        "scores": table,
        "advance_primary": bool(passed),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("results.json", analyze(), p.parse_args().write)
