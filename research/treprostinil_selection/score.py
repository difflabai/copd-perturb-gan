"""Score held-out walks, fixed COPD forecasts, and partial crossover outcomes."""

import argparse
import json
from pathlib import Path

import numpy as np
from forecast import walk_forecasts

ROOT = Path(__file__).resolve().parent


def pilot():
    a = np.genfromtxt(ROOT / "pilot.csv", delimiter=",", names=True)
    by_model = {}
    for fold in (0, 1, 2):
        f = walk_forecasts(fold)
        lin = f["regression"]
        for r in a[a["fold"] == fold]:
            delta = r["week16"] - r["baseline"]
            group = int(r["baseline"] > f["cutoff"])
            pred = (
                lin["intercept"]
                + lin["slope"] * r["baseline"]
                + np.asarray(lin["residuals"])
            )
            methods = {
                m: [rows[k][group] for k in ("mean", "median", "gain30")]
                for m, rows in f["forecasts"].items()
            }
            methods["linear"] = [pred.mean(), np.median(pred), np.mean(pred >= 30)]
            for method, (mean, median, prob) in methods.items():
                by_model.setdefault(method, []).append(
                    [
                        abs(mean - delta),
                        abs(median - delta),
                        (prob - int(delta >= 30)) ** 2,
                    ]
                )
    return {
        m: dict(
            zip(
                ("mean_mae", "median_mae", "brier30"),
                np.mean(vals, axis=0).tolist(),
                strict=True,
            )
        )
        for m, vals in by_model.items()
    }


def learning_curve():
    t = np.genfromtxt(ROOT / "pilot.csv", delimiter=",", names=True)
    curves = {}
    for variant in ("primary", "challenger"):
        scores = {}
        for step in (750, 1500, 3000):
            errors = []
            losses = []
            for fold in (0, 1, 2):
                test = t[t["fold"] == fold]
                observed = test["week16"] - test["baseline"]
                means, probs = [], []
                for seed in (22, 251):
                    with np.load(
                        ROOT / "weights" / f"walk{fold}-{variant}-{seed}.npz"
                    ) as w:
                        group = (test["baseline"] > w["cutoff"]).astype(int)
                        means.append(w[f"mean_{step}"][group])
                        probs.append(w[f"gain30_{step}"][group])
                errors.extend(abs(observed - np.mean(means, axis=0)))
                losses.extend(((observed >= 30) - np.mean(probs, axis=0)) ** 2)
            scores[step] = {
                "mean_mae": float(np.mean(errors)),
                "brier30": float(np.mean(losses)),
            }
        curves[variant] = scores
    return curves


def crossover(n, active_only, placebo_only, ae, pe, common=None):
    feasible = []
    for a in range(max(0, ae - active_only), min(n, ae) + 1):
        for p in range(max(0, pe - placebo_only), min(n, pe) + 1):
            if common is None or max(0, a + p - n) <= common <= min(a, p):
                feasible.append((a - p) / n)
    return [min(feasible), max(feasible)]


def mix_bounds(row, cut):
    # At least one baseline observation on each side (published range).
    # A median above cut permits at most floor(n/2) values at or below cut.
    n = row["n"]
    lo, hi = row["baseline_range"]
    assert lo < cut < row["baseline_median"] < hi
    return [k / n for k in range(1, n // 2 + 1)]


def both(p):
    return [float(np.min(p)), float(np.max(p))]


def median_over_mix(samples, low_counts, n):
    # Exact masses on two empirical distributions, including the average at
    # an even-sample median. Network groups have 8,192 draws each.
    a, b = samples
    ordered = np.argsort(np.r_[a, b], kind="stable")
    values = np.r_[a, b][ordered]
    ans = []
    for low in low_counts:
        mass = np.r_[
            np.repeat(low * len(b), len(a)), np.repeat((n - low) * len(a), len(b))
        ][ordered]
        cdf = 2 * np.cumsum(mass)
        left = np.searchsorted(cdf, mass.sum(), side="left")
        right = np.searchsorted(cdf, mass.sum(), side="right")
        ans.append(float((values[left] + values[right]) / 2))
    return both(ans)


def source_draws():
    t = np.genfromtxt(ROOT / "pilot.csv", delimiter=",", names=True)
    y = t["week16"] - t["baseline"]
    low = t["baseline"] <= np.median(t["baseline"])
    values = {"zero": ([0.0], [0.0]), "pooled": (y, y), "group": (y[low], y[~low])}
    for variant in ("primary", "challenger"):
        groups = []
        for seed in (22, 251):
            with np.load(ROOT / "weights" / f"walk-1-{variant}-{seed}.npz") as w:
                groups.append(
                    w["draws"].astype(float) * float(w["sd"]) + float(w["mean"])
                )
        values[variant] = np.concatenate(groups, axis=1)
    return values


def run():
    f = json.loads((ROOT / "forecasts.json").read_text())
    c = json.loads((ROOT / "clinical.json").read_text())
    walk = f["walk"]
    split = walk["cutoff"]
    ext = {}
    distributions = source_draws()
    for k in ("crossover_drug", "parallel_drug"):
        r = c["walk"][k]
        weights = np.array(mix_bounds(r, split))
        results = {}
        for model, stats in walk["forecasts"].items():
            vals = weights * stats["mean"][0] + (1 - weights) * stats["mean"][1]
            results[model] = {
                "feasible_means_outer": both(vals),
                "feasible_medians_outer": median_over_mix(
                    distributions[model], np.rint(weights * r["n"]).astype(int), r["n"]
                ),
                "absolute_mean_error_outer": both(abs(vals - r["change_mean"])),
                "at_source_mix": float(
                    np.dot(
                        [
                            walk["training_low_fraction"],
                            1 - walk["training_low_fraction"],
                        ],
                        stats["mean"],
                    )
                ),
            }
        lin = walk["regression"]
        results["linear_mean"] = lin["slope"] * r["baseline_mean"] + lin["intercept"]
        ext[k] = results
    arm = [c["safety"][a] for a in ("Treprostinil", "Placebo")]
    e, n = np.array(arm).T[:2]
    safety = {}
    for model, forecast in f["safety"].items():
        r = np.asarray(forecast)
        loss = (e * (1 - r) ** 2 + (n - e) * r**2).sum() / n.sum()
        safety[model] = {
            "brier": float(loss),
            "drug_minus_placebo": float(r[0] - r[1]),
            "arm_errors": (r - e / n).tolist(),
        }
    bounds = {
        key: crossover(
            c["both_exposures"], c["active_only"], c["placebo_only"], a, p, o
        )
        for key, (a, p, o) in {
            "any_sae": (int(e[0]), int(e[1]), None),
            "functional_response": (7, 5, 1),
            "adverse_response": (24, 16, 3),
        }.items()
    }
    pos = np.array(c["responders_fev1_mpap"])
    deaths = np.array(c["deaths_fev1_mpap_dlco"])
    tp = int(np.sum((pos[:, 0] > 40) & (pos[:, 1] > 40)))
    known_neg = len(pos) - tp
    return {
        "pilot": pilot(),
        "held_out_learning_curve": learning_curve(),
        "external": ext,
        "safety": safety,
        "paired_risk_difference_bounds": bounds,
        "joint_rule_hits": tp,
        "rule_ppv_bounds_using_response_list_only": [tp / (n[0] - known_neg), 1.0],
        "deaths_with_dlco_at_most25": int(sum(deaths[:, 2] <= 25)),
        "deaths_meeting_all_three_thresholds": int(
            sum((deaths[:, 0] > 40) & (deaths[:, 1] > 40) & (deaths[:, 2] > 25))
        ),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    dest = ROOT / "results.json"
    if args.write:
        dest.write_text(data)
    else:
        assert dest.read_text() == data
    print(
        "Verified patient-held-out forecasts, external exercise and safety scores, and crossover bounds."
    )
