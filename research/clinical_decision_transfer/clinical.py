"""Calculate direct randomized contrasts and sensitivity analyses for the decision."""

import csv
import itertools
import json
from math import hypot
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parent


def counts(file):
    with (ROOT / file).open() as stream:
        return list(csv.DictReader(stream))


def difference(a, n, b, m):
    pa, pb = a / n, b / m
    la, ua = binomtest(a, n).proportion_ci(method="wilson")
    lb, ub = binomtest(b, m).proportion_ci(method="wilson")
    return [
        pa - pb,
        pa - pb - hypot(pa - la, ub - pb),
        pa - pb + hypot(ua - pa, pb - lb),
    ]


def run():
    design = json.loads((ROOT / "design.json").read_text())
    source = {
        (r["subgroup"], r["arm"]): (int(r["events"]), int(r["total"]))
        for r in counts("development.csv")
    }
    targets = {}
    for r in counts("evaluation.csv"):
        targets.setdefault(r["endpoint"], {})[r["subgroup"], r["arm"]] = (
            int(r["events"]),
            int(r["total"]),
        )
    direct = []
    for ep, table in targets.items():
        for g in design["stratum_sizes"]:
            for x, y in itertools.combinations(design["actions"], 2):
                a, b = x["name"], y["name"]
                # Later-listed option minus earlier-listed option on the event scale.
                point, lo, hi = difference(*table[g, b], *table[g, a])
                direct.append(
                    dict(
                        endpoint=ep,
                        subgroup=g,
                        arm=b,
                        comparison=a,
                        difference_per_1000=1000 * point,
                        lower95=1000 * lo,
                        upper95=1000 * hi,
                    )
                )
    with (ROOT / "direct_effects.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=direct[0], lineterminator="\n")
        w.writeheader()
        w.writerows(direct)
    practical = {}
    primary = targets["primary"]
    direction = design["orientation"]
    # Solve all pairwise inequalities in t for target net value = outcome - t * burden.
    intervals = []
    for g in design["stratum_sizes"]:
        for action in design["actions"]:
            low, high = 0.0, float("inf")
            for other in design["actions"]:
                if other == action:
                    continue
                a, n = primary[g, action["name"]]
                b, m = primary[g, other["name"]]
                delta = direction * (a / n - b / m)
                cost = action["burden"] - other["burden"]
                if cost > 0:
                    high = min(high, delta / cost)
                elif cost < 0:
                    low = max(low, delta / cost)
                elif delta < 0:
                    high = -1.0
            intervals.append(
                dict(
                    subgroup=g,
                    action=action["name"],
                    optimal_at_some_nonnegative_burden=low <= high,
                    lower=low if low <= high else None,
                    upper=high if low <= high and high != float("inf") else None,
                )
            )
    practical["observed_threshold_ranges"] = intervals
    bounds = []
    for g in design["stratum_sizes"]:
        arm = {}
        for option in design["actions"]:
            a = option["name"]
            e, n = source[g, a]
            q, m = primary[g, a]
            if n != m:
                raise ValueError("The two endpoints need the same denominator")
            both_min = max(0, e + q - n)
            both_max = min(e, q)
            arm[a] = dict(
                n=n,
                exercise=e,
                quality=q,
                both=[both_min, both_max],
                quality_without_exercise=[q - both_max, q - both_min],
            )
        a, b = arm["surgery"], arm["medical"]
        u = a["quality_without_exercise"]
        v = b["quality_without_exercise"]
        bounds.append(
            dict(
                subgroup=g,
                arms=arm,
                quality_only_risk_difference_bounds_per_1000=[
                    1000 * (u[0] / a["n"] - v[1] / b["n"]),
                    1000 * (u[1] / a["n"] - v[0] / b["n"]),
                ],
            )
        )
    practical["possible_overlap_in_observed_sample"] = bounds
    subset_sizes = {
        g: sum(primary[g, a["name"]][1] for a in design["actions"])
        for g in design["stratum_sizes"]
    }
    rules = {}
    for row in counts("frozen_rules.csv"):
        if float(row["threshold"]) == design["primary_threshold"]:
            rules.setdefault(row["method"], {})[row["subgroup"]] = row["action"]
    alternatives = []
    for method, by_group in rules.items():
        gain = 0.0
        treated = 0
        for g, action in by_group.items():
            n = subset_sizes[g]
            if action == "surgery":
                treated += n
                a, na = primary[g, "surgery"]
                b, nb = primary[g, "medical"]
                gain += n * (a / na - b / nb)
        total = sum(subset_sizes.values())
        alternatives.append(
            dict(
                method=method,
                eligible_n=total,
                active_fraction=treated / total,
                functional_cohort_benefit_per_1000=1000 * gain / total,
                functional_cohort_net_per_1000=1000
                * (gain - design["primary_threshold"] * treated)
                / total,
            )
        )
    practical["functional_cohort_weight_sensitivity"] = alternatives

    (ROOT / "clinical_details.json").write_text(
        json.dumps(practical, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
