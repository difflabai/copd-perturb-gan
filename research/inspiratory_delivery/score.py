"""Score the frozen contrasts against the registered independent randomized trial."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from source import ARMS, HERE, source_file, table
from statsmodels.stats.proportion import confint_proportions_2indep

TRIAL = "NCT05165485"
SHA = "e27ca8ca1e4e13e4246f2699bb29628ae4a9e23bd30a06f4b420cae00525de1b"
ENDPOINTS = ("day85", "average", "day30", "day60", "fvc85", "response", "compex")


def extract(cache):
    path = source_file(
        cache,
        TRIAL + ".json",
        "https://clinicaltrials.gov/api/v2/studies/" + TRIAL,
        SHA,
    )
    j = json.loads(path.read_bytes())
    r = j["resultsSection"]
    rows = []
    for endpoint, m in zip(
        ENDPOINTS, r["outcomeMeasuresModule"]["outcomeMeasures"], strict=True
    ):
        (a,) = m["analyses"]
        group_ids = {g["id"]: g["title"].lower() for g in m["groups"]}
        assert set(group_ids.values()) == set(ARMS)
        vals = {
            group_ids[item["groupId"]]: float(item["value"])
            for item in m["classes"][0]["categories"][0]["measurements"]
        }
        n = {
            group_ids[v["groupId"]] + "_n": int(v["value"])
            for v in m["denoms"][0]["counts"]
        }
        rows.append(
            {
                "endpoint": endpoint,
                "title": m["title"],
                "time": m["timeFrame"],
                "units": m["unitOfMeasure"],
                **vals,
                **n,
                "contrast": a["paramType"],
                "estimate": float(a["paramValue"]),
                "ci_low": float(a["ciLowerLimit"]),
                "ci_high": float(a["ciUpperLimit"]),
                "registered_p": a.get("pValue"),
            }
        )
    arms = {}
    flow = r["participantFlowModule"]
    g = {v["id"]: v["title"].lower() for v in flow["groups"]}
    phases = flow["periods"][0]["milestones"]
    assert "23 enrolled participants from 2 sites" in phases[0]["comment"]
    for phase in phases:
        arms[phase["type"].lower()] = {
            g[a["groupId"]]: int(a["numSubjects"]) for a in phase["achievements"]
        }
    for key in ("deaths", "serious", "other"):
        arms[key] = {
            e["title"].lower(): int(e[key + "NumAffected"])
            for e in r["adverseEventsModule"]["eventGroups"]
        }
        arms[key + "_denominator"] = {
            e["title"].lower(): int(e[key + "NumAtRisk"])
            for e in r["adverseEventsModule"]["eventGroups"]
        }
    assert (
        "not obtained were counted as nonresponders"
        in r["outcomeMeasuresModule"]["outcomeMeasures"][5]["description"]
    )
    enrolled = j["protocolSection"]["designModule"]["enrollmentInfo"]["count"]
    assert enrolled == 404 and enrolled - sum(arms["started"].values()) == 23
    return pd.DataFrame(rows), pd.DataFrame(arms).rename_axis("arm").reset_index()


def score(cache, write):
    obs, flow = extract(cache)
    table(obs, "replication.csv", write)
    table(flow, "disposition.csv", write)
    indexed = obs.set_index("endpoint")
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    resp = indexed.loc["response"]
    c0, n0 = int(resp.tiotropium), int(resp.tiotropium_n)
    c1, n1 = int(resp.revefenacin), int(resp.revefenacin_n)
    rd = c1 / n1 - c0 / n0
    lo, hi = confint_proportions_2indep(
        c1, n1, c0, n0, method="newcomb", compare="diff"
    )
    table(
        pd.DataFrame(
            [
                {
                    "difference": rd,
                    "low": lo,
                    "high": hi,
                    "extra_revefenacin_responders_to_match": int(np.ceil(n1 * c0 / n0))
                    - c1,
                }
            ]
        ),
        "responder_difference.csv",
        write,
    )
    rows = []
    for f in forecasts.itertuples():
        for end in (
            ("response",) if f.metric == "response" else ("day30", "day60", "day85")
        ):
            if f.method.endswith("_duration") and end != "day85":
                continue
            row = indexed.loc[end]
            actual = rd if end == "response" else row.estimate
            record = {
                "method": f.method,
                "last_bin_fraction": f.last_bin_fraction,
                "endpoint": end,
                "forecast": f.difference,
                "observed": actual,
                "absolute_error": abs(f.difference - actual),
            }
            for arm in ARMS:
                arm_obs = row[arm] / row[arm + "_n"] if end == "response" else row[arm]
                record[arm + "_error"] = getattr(f, arm) - arm_obs
            rows.append(record)
    table(pd.DataFrame(rows), "scores.csv", write)
    # Restore the one known never-dosed revefenacin participant and vary the unknown
    # treatment allocation and binary outcomes of all 23 excluded site participants.
    bounds = []
    for extra in range(24):
        n_rev, n_tio = 1 + extra, 23 - extra
        bounds.append(
            {
                "excluded_sites_assigned_revefenacin": extra,
                "low": c1 / (n1 + n_rev) - (c0 + n_tio) / (n0 + n_tio),
                "high": (c1 + n_rev) / (n1 + n_rev) - c0 / (n0 + n_tio),
            }
        )
    table(pd.DataFrame(bounds), "exclusion_bounds.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)
