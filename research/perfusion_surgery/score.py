"""Score the frozen forecasts on year-three SGRQ response in the other exercise group."""

import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
GROUPS = ("low", "high")
ARMS = ("medical", "surgery")


def observed(rows, exercise):
    selected = {
        (r["perfusion"], r["arm"]): r
        for r in rows
        if r["exercise"] == exercise and r["year"] == "3" and r["outcome"] == "SGRQ"
    }
    groups = [selected[g, a] for g, a in itertools.product(GROUPS, ARMS)]
    # A half percentage point in either direction leaves a unique count in each arm.
    return (
        np.array([int(r["compatible_counts"]) for r in groups]).reshape(2, 2),
        np.array([int(r["eligible"]) for r in groups]).reshape(2, 2),
    )


def brier(forecast, rates, weight):
    return float(
        np.average(
            rates * (1 - forecast) ** 2 + (1 - rates) * forecast**2, weights=weight
        )
    )


def simple(source, n):
    pooled = np.tile(np.average(source, weights=n, axis=0), (2, 1))
    return {"source": source, "pooled": pooled, "half_shrunk": (source + pooled) / 2}


def group_ci(counts, n):
    def wilson(k, total):
        z = norm.ppf(0.975)
        p = k / total
        den = 1 + z * z / total
        center = (p + z * z / (2 * total)) / den
        half = z * np.sqrt(p * (1 - p) / total + z * z / (4 * total**2)) / den
        return center - half, center + half

    intervals = []
    for ks, ns in zip(counts, n, strict=True):
        m, s = ks / ns
        (ml, mu), (sl, su) = [wilson(k, v) for k, v in zip(ks, ns, strict=True)]
        intervals.append(
            [
                float(s - m - np.hypot(s - sl, mu - m)),
                float(s - m + np.hypot(su - s, m - ml)),
            ]
        )
    return np.array(intervals)


def gain(p):
    return p[:, 1] - p[:, 0]


def run():
    with (ROOT / "functional.csv").open() as f:
        rows = list(csv.DictReader(f))
    k, n = observed(rows, "low")
    target_k, target_n = observed(rows, "high")
    source = k / n
    rates = target_k / target_n
    methods = simple(source, n)
    source_hash = hashlib.sha256((ROOT / "development.json").read_bytes()).hexdigest()
    for variant in ("primary", "challenger"):
        by_seed = []
        for seed in (22, 251):
            with np.load(
                ROOT / "weights" / f"{variant}-{seed}.npz", allow_pickle=False
            ) as saved:
                assert str(saved["source_sha256"]) == source_hash
                draws = saved["draws"]
                assert draws.shape == (4, 4096, 1)
                by_seed.append(
                    [
                        saved["risk_750"],
                        saved["risk_1500"],
                        (draws > 0).mean(axis=(1, 2)),
                    ]
                )
        for step, forecast in zip(
            (750, 1500, 3000), np.mean(by_seed, axis=0), strict=True
        ):
            methods[f"{variant}_{step}"] = forecast.reshape(2, 2)
    scores = {k: brier(q, rates, target_n) for k, q in methods.items()}
    primary = methods["primary_3000"]
    improvements = []
    for step in itertools.product((-0.005, 0.005), repeat=8):
        shift = np.array(step).reshape(2, 2, 2)
        proxy = np.clip(rates + shift[1], 0, 1)
        simple_loss = min(
            brier(q, proxy, target_n)
            for q in simple(np.clip(source + shift[0], 0, 1), n).values()
        )
        improvements.append(simple_loss - brier(primary, proxy, target_n))
    gain_error = {
        name: np.abs(gain(q) - gain(rates)).tolist() for name, q in methods.items()
    }
    bases = ["source", "pooled", "half_shrunk"]
    primary_improvement = min(scores[m] for m in bases) - scores["primary_3000"]
    thresholds = {}
    w = np.array([278, 126]) / 404
    for cost in (0.10, 0.20, 0.30):
        policy = {name: gain(q) >= cost for name, q in methods.items()}
        policy.update(
            all=np.ones(2, bool),
            none=np.zeros(2, bool),
            low_perfusion=np.array([True, False]),
        )
        thresholds[str(cost)] = {
            name: {
                "offers_per_100": float(100 * (w @ offer)),
                "extra_responders_per_100": float(100 * (w @ (offer * gain(rates)))),
                "after_burden_per_100": float(
                    100 * (w @ (offer * (gain(rates) - cost)))
                ),
            }
            for name, offer in policy.items()
        }
    interval = group_ci(target_k, target_n)
    d = gain(rates)
    interaction = d[0] - d[1]
    uncertainty = [
        interaction - np.hypot(d[0] - interval[0, 0], interval[1, 1] - d[1]),
        interaction + np.hypot(interval[0, 1] - d[0], d[1] - interval[1, 0]),
    ]
    sur = json.loads((ROOT / "survival.json").read_text())
    weight = np.array([202, 82, 278, 126]) / 688
    responder = np.r_[gain(source), gain(rates)]
    plans = {
        "low_exercise": [1, 1, 0, 0],
        "low_perfusion": [1, 0, 1, 0],
        "either": [1, 1, 1, 0],
        "both": [1, 0, 0, 0],
        "all": [1, 1, 1, 1],
        "none": [0, 0, 0, 0],
    }
    clinical = {}
    for name, offers in plans.items():
        wt = weight * np.array(offers)
        horizons = {}
        for year in ("0.25", "1", "3", "5", "7"):
            h = [sur[p]["horizons"][year] for p in ["A2", "A3", "B2", "B3"]]
            horizons[year] = {
                "extra_survivors_per_100": float(
                    round(
                        100
                        * sum(
                            w * s["survival_difference"]
                            for w, s in zip(wt, h, strict=True)
                        ),
                        10,
                    )
                ),
                "mean_extra_months_alive": float(
                    round(
                        sum(
                            w * s["months_alive_difference"]
                            for w, s in zip(wt, h, strict=True)
                        ),
                        10,
                    )
                ),
            }
        clinical[name] = {
            "surgeries_per_100": float(100 * sum(wt)),
            "extra_responders_per_100": float(100 * wt @ responder),
            "survival": horizons,
        }
    return {
        "forecast": {k: q.tolist() for k, q in methods.items()},
        "target_events": target_k.tolist(),
        "target_eligible": target_n.tolist(),
        "target_gain": d.tolist(),
        "target_gain_ci": interval.tolist(),
        "target_gain_interaction": float(interaction),
        "target_interaction_ci": list(map(float, uncertainty)),
        "brier": scores,
        "gain_error": gain_error,
        "primary_brier_improvement": primary_improvement,
        "rounding_range_improvement": [min(improvements), max(improvements)],
        "advances": bool(
            primary_improvement >= 0.005
            and np.all(
                np.array(gain_error["primary_3000"])
                < np.min([gain_error[k] for k in bases], axis=0)
            )
        ),
        "held_out_policies": thresholds,
        "upper_lobe_policies": clinical,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    file = ROOT / "scores.json"
    txt = json.dumps(run(), indent=2, allow_nan=False) + "\n"
    if args.write:
        file.write_text(txt)
    elif file.read_text() != txt:
        raise ValueError("Forecast and policy results differ from archive")
    print("Verified functional forecasts, rate sensitivities and treatment policies")
