"""Compare lung clearance and symptoms reported for NCT03085485 at 12 weeks."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from public import document
from source import csv_file


def trial(cache):
    root = json.loads(document(cache, "trial").read_bytes())
    measures = root["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    rows = []
    for title, key in [
        ("Central CFTR", "scan"),
        ("Breathlessness, Cough", "BCSS"),
        ("COPD Assessment", "CAT"),
    ]:
        m = next(m for m in measures if m["title"].startswith(title))
        assert m["dispersionType"] == "Standard Deviation"
        assert [g["title"] for g in m["groups"]] == ["Ivacaftor", "Placebo"]
        for group in m["classes"]:
            data = {d["groupId"]: d for d in group["categories"][0]["measurements"]}
            means = [float(data[g["id"]]["value"]) for g in m["groups"]]
            sds = [float(data[g["id"]]["spread"]) for g in m["groups"]]
            ns = {d["groupId"]: int(d["value"]) for d in m["denoms"][0]["counts"]}
            rows.append(
                {
                    "source": "registry",
                    "outcome": key,
                    "visit": group.get("title", "change to day 84"),
                    "active": means[0],
                    "placebo": means[1],
                    "active_sd": sds[0],
                    "placebo_sd": sds[1],
                    "active_n": ns["OG000"],
                    "placebo_n": ns["OG001"],
                    "count_scope": "outcome listing",
                    "active_minus_placebo": means[0] - means[1],
                    "ci_low": np.nan,
                    "ci_high": np.nan,
                }
            )
    # Published complete-case changes. Vijaykumar et al., Fig. 3 and accompanying text.
    # Keeping these summaries separate avoids assigning the registry's arm counts to visits.
    for outcome, active, placebo, s1, s0 in [
        ("CAT", -0.7, -1.0, 7.0, 6.1),
        ("BCSS", -0.7, -1.4, 2.9, 2.3),
    ]:
        n1, n0 = 27, 10
        v1, v0 = s1**2 / n1, s0**2 / n0
        df = (v1 + v0) ** 2 / (v1**2 / (n1 - 1) + v0**2 / (n0 - 1))
        margin = t.ppf(0.975, df) * np.sqrt(v1 + v0)
        diff = active - placebo
        rows.append(
            {
                "source": "publication",
                "outcome": outcome,
                "visit": "change to day 84",
                "active": active,
                "placebo": placebo,
                "active_sd": s1,
                "placebo_sd": s0,
                "active_n": n1,
                "placebo_n": n0,
                "count_scope": "complete changes",
                "active_minus_placebo": diff,
                "ci_low": diff - margin,
                "ci_high": diff + margin,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(trial(a.cache), "clinical_outcomes.csv", a.write)
