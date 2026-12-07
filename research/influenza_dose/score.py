"""Score frozen pilot forecasts and quantify absolute benefit in published trials."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
COUNTRIES = ("DANFLU-2", "GALFLU")
THRESHOLD = 1.0


def difference(risks):
    return float(1000 * (risks[1] - risks[0]))


def brier(y, n, p):
    return float(np.sum(y * (1 - p) ** 2 + (n - y) * p**2) / n.sum())


def evaluate():
    forecast = json.loads((ROOT / "forecasts.json").read_text())
    with (ROOT / "outcomes.csv").open() as stream:
        trials = {}
        for row in csv.DictReader(stream):
            counts = [int(row[f"{arm}_events"]) for arm in forecast["arms"]]
            totals = [int(row[f"{arm}_n"]) for arm in forecast["arms"]]
            trials.setdefault(row["population"], {})[row["outcome"]] = np.array(
                [counts, totals]
            )
    benefits = {}
    for pop, endpoints in trials.items():
        y, n = endpoints["composite"]
        risks = y / n
        part = {
            "risk_per_1000": (1000 * risks).tolist(),
            "fewer_per_1000": difference(risks),
            "meets_threshold": difference(risks) >= THRESHOLD,
        }
        if "coded_influenza" in endpoints:
            flu, n_flu = endpoints["coded_influenza"]
            pneumonia, n_pneu = endpoints["pneumonia"]
            assert np.array_equal(n, n_flu) and np.array_equal(n, n_pneu)
            if pop != "FinFluHD":
                overlap = flu + pneumonia - y
                assert (overlap >= 0).all() and (
                    overlap <= np.minimum(flu, pneumonia)
                ).all()
                part.update(
                    {
                        "both_codes": overlap.tolist(),
                        "flu_coded_fewer_per_1000": difference(flu / n),
                        "without_flu_code_fewer_per_1000": difference((y - flu) / n),
                        "control_flu_fraction": float(flu[1] / y[1]),
                    }
                )
            part["conditional_forecast_fewer_per_1000"] = float(
                1000 * forecast["flu_component_relative_reduction"] * flu[1] / n[1]
            )
        benefits[pop] = part

    comparison = {}
    for name, raw in forecast["risks"].items():
        p = np.array(raw)
        scores = {}
        for pop in (*COUNTRIES, "FinFluHD"):
            y, n = trials[pop]["composite"]
            scores[pop] = {
                "brier": brier(y, n, p),
                "difference_error_per_1000": abs(difference(p) - difference(y / n)),
            }
        means = {
            k: float(np.mean([scores[pop][k] for pop in COUNTRIES]))
            for k in scores[COUNTRIES[0]]
        }
        comparison[name] = {
            "predicted_fewer_per_1000": difference(p),
            "meets_threshold": difference(p) >= THRESHOLD,
            "by_country": scores,
            "two_country_mean": means,
        }

    eligible = []
    for name in forecast["risks"].keys() - {"observed", "pooled", "shrunken"}:
        means = comparison[name]["two_country_mean"]
        if all(
            means[key] < comparison[other]["two_country_mean"][key]
            for other in ("observed", "pooled", "shrunken")
            for key in means
        ):
            eligible.append(name)

    yc, nc = trials["CLD"]["composite"]
    yn, nn = trials["no_CLD"]["composite"]
    yall, nall = trials["Overall"]["composite"]
    assert np.array_equal(yc + yn, yall) and (nall - nc - nn).tolist() == [2, 7]
    subgroup = {
        "pooled_CLD_percent": float(100 * yc.sum() / nc.sum()),
        "pooled_no_CLD_percent": float(100 * yn.sum() / nn.sum()),
        "standard_risk_CLD_percent": float(100 * yc[1] / nc[1]),
        "fewer_per_1000_at_measured_control_risk_using_published_relative_limits": [
            float(1000 * yc[1] / nc[1] * e) for e in (-0.102, 0.17)
        ],
    }
    return {
        "one_season": benefits,
        "source_forecasts": comparison,
        "models_passing": sorted(eligible),
        "subgroups": subgroup,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "scores.json"
    result = json.dumps(evaluate(), indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        path.write_text(result)
    else:
        assert path.read_text() == result
