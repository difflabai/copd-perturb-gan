"""Combine earlier trial estimates before reading the head-to-head responder outcomes."""

import argparse
import csv
import hashlib
import json

import numpy as np

from sources import ROOT, save


def clinical_rates(records):
    x = np.array(
        [
            [float(r[k]) for k in ("fev1_relative_percent", "sgrqc_points", "walk_m")]
            for r in records
        ]
    )
    f, h, w = x.T
    return {
        "fev15": np.mean(f >= 15),
        "health4": np.mean(h <= -4),
        "walk25": np.mean(w >= 25),
        "walk26": np.mean(w >= 26),
        "health4_walk25": np.mean((h <= -4) & (w >= 25)),
    }


def forecasts():
    impact = json.loads((ROOT / "impact.json").read_text())
    with (ROOT / "valve_patients.csv").open() as f:
        observed = [r for r in csv.DictReader(f) if r["footnote"] != "c"]
    out = {}
    for endpoint in ("cat", "dyspnoea", "paired"):
        if endpoint == "paired":
            rows = [r for r in observed if r["collateral_ventilation"] != "Yes"]
            result = {
                "empirical": clinical_rates(rows),
                "known negative": clinical_rates(
                    [r for r in rows if r["collateral_ventilation"] == "No"]
                ),
            }
            path = ROOT / "valve_patients.csv"
        else:
            src = impact[endpoint]
            one_year = {"cat": (17, 43), "dyspnoea": (12, 42)}[endpoint]
            result = {
                "empirical": src["improved"][1] / src["n"][1],
                "pooled": sum(src["improved"]) / sum(src["n"]),
                "half": 0.5,
                "one-year IMPACT": one_year[0] / one_year[1],
            }
            path = ROOT / "impact.json"
        for var in ("primary", "challenger"):
            probs = []
            for seed in (22, 251):
                name = f"{endpoint}-{var}-{seed}"
                fit = json.loads((ROOT / "fits" / (name + ".json")).read_text())
                if fit["source_sha256"] != hashlib.sha256(
                    path.read_bytes()
                ).hexdigest() or (fit["endpoint"], fit["variant"], fit["seed"]) != (
                    endpoint,
                    var,
                    seed,
                ):
                    raise ValueError(f"Wrong source fit for {name}")
                probs.append(fit["probabilities"])
            means = {k: (probs[0][k] + probs[1][k]) / 2 for k in probs[0]}
            result[var] = means if endpoint == "paired" else means["valves"]
        out[endpoint] = result
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("forecasts.json", forecasts(), p.parse_args().write)
