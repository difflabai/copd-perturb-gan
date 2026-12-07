"""Score opposite-arm forecasts and summarize participant-linked outcomes."""

import argparse
import json
from math import hypot, sqrt
from statistics import NormalDist

import numpy as np

from data import ARMS, ROOT, arm_data, record


def wilson(events, total):
    z = NormalDist().inv_cdf(0.975)
    p = events / total
    d = 1 + z**2 / total
    mid = (p + z**2 / (2 * total)) / d
    half = z * sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / d
    return mid - half, mid + half


def difference(first, second):
    a, b = first[0] / first[1], second[0] / second[1]
    la, ua = wilson(*first)
    lb, ub = wilson(*second)
    return [a - b, a - b - hypot(a - la, ub - b), a - b + hypot(ua - a, b - lb)]


def paired_table(rows, endurance):
    counts = {"both": 0, "endurance_only": 0, "relief_only": 0, "neither": 0}
    for r in rows:
        key = (("neither", "relief_only"), ("endurance_only", "both"))[
            int(endurance(r))
        ][int(r["borg_relief"])]
        counts[key] += 1
    return counts


def score():
    sums = {}
    arms = {}
    for held, source in (ARMS, ARMS[::-1]):
        totals, events, digest = arm_data(source)
        held_rows = json.loads((ROOT / "sources" / f"{held}.json").read_text())
        train_rows = json.loads((ROOT / "sources" / f"{source}.json").read_text())
        if {r["figure_id"] for r in held_rows} & {r["figure_id"] for r in train_rows}:
            raise ValueError("Participant present in both arms")
        cond = [int(r["endurance_gain_percent"] >= 34) for r in held_rows]
        observed = np.array([r["borg_relief"] for r in held_rows])
        rates = {
            "conditional_frequency": events / totals,
            "overall_frequency": np.repeat(events.sum() / totals.sum(), 2),
            "endurance_as_relief": np.array([0.0, 1.0]),
        }
        for variant in ("primary", "challenger"):
            draws = []
            for seed in (22, 251):
                fit = json.loads(
                    (ROOT / "fits" / f"{source}-{variant}-{seed}.json").read_text()
                )
                if (
                    fit["source_sha256"],
                    fit["arm"],
                    fit["seed"],
                    fit["variant"],
                    fit["draws"],
                ) != (digest, source, seed, variant, 4096):
                    raise ValueError("Held estimate has incorrect provenance")
                draws.append(np.array(fit["relief_draws"]) / fit["draws"])
            rates[variant] = np.mean(draws, axis=0)
        for name, rate in rates.items():
            loss = np.square(rate[cond] - observed)
            sums[name] = sums.get(name, 0.0) + loss.sum()
        arms[held] = {
            "n": len(held_rows),
            "relative_gain": paired_table(
                held_rows, lambda r: r["endurance_gain_percent"] >= 34
            ),
            "absolute_gain_including_contact": paired_table(
                held_rows, lambda r: r["absolute_line"] != "below"
            ),
            "absolute_gain_excluding_contact": paired_table(
                held_rows, lambda r: r["absolute_line"] == "above"
            ),
            "predictions_from_other_arm_below_then_above_threshold": {
                k: v.tolist() for k, v in rates.items()
            },
        }
    contrast = difference(
        *[(arms[a]["relative_gain"]["both"], arms[a]["n"]) for a in ARMS]
    )
    return {
        "paired_outcomes": arms,
        "both_difference_face_minus_no_fan_and_95pct_CI": contrast,
        "held_participant_brier": {
            k: float(v / sum(f["n"] for f in arms.values())) for k, v in sums.items()
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "results.json", score(), p.parse_args().write)
