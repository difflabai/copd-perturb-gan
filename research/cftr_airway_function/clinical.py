"""Verify selected results in four randomized COPD trials."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

from sources import table

TRIALS = {
    "NCT02449018": "0466220df00de2618d0d3a6284f68e1c19423bddbd8c0752ca2097f439821ad2",
    "NCT04268823": "b5cf5490a1ae531038d341bc96efa00089ad510f348b632657336be5cf14b796",
    "NCT03085485": "9313471d36f7597f72f46448da28bedbeaa43832938e9f23d725f9aab2e73113",
    "NCT04072887": "7233136a53011921cb2722b4e52cae8900865f59d9aa90d8653349e3f4ebfff2",
}


# Arm titles can differ between outcome and adverse-event modules of one record.
STUDY_ARMS = {
    "NCT03085485": ("Ivacaftor", "Ivacaftor"),
    "NCT04072887": ("QBW251 300 mg", "QBW251 300 mg"),
    "NCT04268823": ("QBW251 300mg", "QBW251 300 mg b.i.d"),
    "NCT02449018": ("QBW251", "QBW251 300 mg Bid"),
}
ENDPOINTS = {
    "NCT03085485": [(6, None, "FEV1_registry"), (8, None, "BCSS"), (9, None, "CAT")],
    "NCT04072887": [
        (0, None, "FEV1_week12"),
        (1, "Week 24", "FEV1_week24"),
        (3, "Week 24", "cough_sputum_week24"),
        (8, "Day 169", "Cmax_day169"),
    ],
    "NCT04268823": [(2, None, "CAT_week12")],
    "NCT02449018": [(0, None, "LCI_day29")],
}


def registry(cache, write):
    cache.mkdir(exist_ok=True, parents=True)
    values = []
    events = []
    contrasts = []
    for trial, digest in TRIALS.items():
        path = cache / f"{trial}.json"
        if path.is_file():
            content = path.read_bytes()
        else:
            with urlopen(
                f"https://clinicaltrials.gov/api/v2/studies/{trial}", timeout=45
            ) as r:
                content = r.read()
        study = json.loads(content)
        canonical = json.dumps(study, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(canonical).hexdigest() != digest:
            raise ValueError(f"Registry snapshot changed for {trial}")
        if not path.is_file():
            path.write_bytes(content)
        results = study["resultsSection"]
        measures = results["outcomeMeasuresModule"]["outcomeMeasures"]
        efficacy_arm, safety_arm = STUDY_ARMS[trial]
        arms = [efficacy_arm, "Placebo"]
        for group in results["adverseEventsModule"]["eventGroups"]:
            if group["title"] in [safety_arm, "Placebo"]:
                events.append(
                    (
                        trial,
                        group["title"],
                        group["seriousNumAffected"],
                        group["seriousNumAtRisk"],
                    )
                )
        for idx, visit, endpoint in ENDPOINTS[trial]:
            m = measures[idx]
            selected = next(c for c in m["classes"] if c.get("title") == visit)
            numbers = {
                x["groupId"]: x["value"]
                for x in selected.get("denoms", m["denoms"])[0]["counts"]
            }
            for group in m["groups"]:
                if group["title"] not in arms:
                    continue
                ident = group["id"]
                val = next(
                    v
                    for v in selected["categories"][0]["measurements"]
                    if v["groupId"] == ident
                )
                values.append(
                    (
                        trial,
                        endpoint,
                        group["title"],
                        numbers[ident],
                        val["value"],
                        val.get("spread"),
                        m["unitOfMeasure"],
                        m["paramType"],
                        m["dispersionType"],
                    )
                )
            if endpoint in ["FEV1_week12", "CAT_week12", "LCI_day29"]:
                ids = {g["id"] for g in m["groups"] if g["title"] in arms}
                a = next(v for v in m["analyses"] if set(v["groupIds"]) == ids)
                contrasts.append(
                    (
                        trial,
                        endpoint,
                        a["paramValue"],
                        a["ciPctValue"],
                        a["ciLowerLimit"],
                        a["ciUpperLimit"],
                        a.get("pValue"),
                    )
                )
    table(
        pd.DataFrame(
            contrasts,
            columns=[
                "trial",
                "endpoint",
                "active_minus_placebo",
                "interval_percent",
                "low",
                "high",
                "p",
            ],
        ),
        "clinical_contrasts.csv",
        write,
    )
    table(
        pd.DataFrame(
            values,
            columns=[
                "trial",
                "endpoint",
                "arm",
                "registry_n",
                "value",
                "spread",
                "units",
                "summary",
                "spread_type",
            ],
        ),
        "clinical_outcomes.csv",
        write,
    )
    table(
        pd.DataFrame(
            events, columns=["trial", "arm", "people_with_serious_event", "at_risk"]
        ),
        "registry_safety.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    registry(a.cache, a.write)
