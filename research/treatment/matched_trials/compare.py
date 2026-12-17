"""Repeated clinical comparisons using the prespecified endpoints."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from analysis_core import Z, average, chosen, participants, read, registry, study, write

STAT = "NCT01061671"
HASH = "d14136c0cfe217297dc5668ee62c16fbb8ff53cb57020376b002a79f401f8d08"


def calculate(cache):
    chosen("CHEMBL1064")
    (austrian,) = read("published.csv")
    doc = registry(cache, STAT, HASH)
    groups = list(participants(STAT, doc))
    assert [g["arm"] for g in groups] == ["Simvastatin", "Placebo"]
    write("participants.csv", groups)
    outcomes = doc["outcomeMeasuresModule"]["outcomeMeasures"]
    rates = []
    for idx, r in enumerate(outcomes, 1):
        assert [g["title"] for g in r["groups"]] == ["Simvastatin", "Placebo"]
        group_ids = [g["id"] for g in r["groups"]]
        denom = {x["groupId"]: int(x["value"]) for x in r["denoms"][0]["counts"]}
        (visit,) = r["classes"]
        (category,) = visit["categories"]
        by_group = {m["groupId"]: m for m in category["measurements"]}
        for arm, g in enumerate(group_ids):
            val = by_group[g]
            rates.append(
                {
                    "measure": idx,
                    "outcome": r["title"],
                    "arm": groups[arm]["arm"],
                    "people": denom[g],
                    "scale": r["unitOfMeasure"],
                    "type": r["paramType"],
                    "value": val["value"],
                    "spread_type": r["dispersionType"],
                    "spread": val.get("spread", ""),
                    "lower": val.get("lowerLimit", ""),
                    "upper": val.get("upperLimit", ""),
                }
            )
    write("statcope.csv", rates)
    a, b = rates[:2]
    assert a["scale"] == b["scale"] == "exacerbations/person-year"
    assert a["spread_type"] == b["spread_type"] == "Standard Deviation"
    assert a["type"] == b["type"] == "MEAN"
    # Distinct people and events are both reported for this safety term.
    (term,) = [
        e
        for e in doc["adverseEventsModule"]["seriousEvents"]
        if e["term"] == "COPD Exacerbation"
    ]
    serious = []
    for r in groups:
        (s,) = [v for v in term["stats"] if v["groupId"] == r["group"]]
        assert s["numAtRisk"] == r["serious_n"]
        serious.append(
            {
                "arm": r["arm"],
                "at_risk": s["numAtRisk"],
                "people_affected": s["numAffected"],
                "events": s["numEvents"],
                "people_per_100": 100 * s["numAffected"] / s["numAtRisk"],
                "events_per_100": 100 * s["numEvents"] / s["numAtRisk"],
            }
        )
    write("serious.csv", serious)
    ratio = float(a["value"]) / float(b["value"])
    var = sum(
        (float(g["spread"]) / float(g["value"])) ** 2 / g["people"] for g in (a, b)
    )
    se = math.sqrt(var)
    measure = "Treated flare-ups per year"
    dose = "40 mg"
    effects = [
        study(
            STAT,
            measure,
            dose,
            ratio,
            ratio * math.exp(-Z * se),
            ratio * math.exp(Z * se),
            "ratio",
            "means with arm SDs",
            se=se,
        ),
        study(
            "Schenk",
            measure,
            dose,
            *[float(austrian[f]) for f in ("rate_ratio", "low", "high")],
            "ratio",
        ),
    ]
    if (
        abs(
            float(austrian["treated_rate"]) / float(austrian["placebo_rate"])
            - effects[1]["estimate"]
        )
        > 0.01
    ):
        raise ValueError("Check reported ratio")
    write("effects.csv", effects)
    write("combined.csv", [average(measure, effects)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    calculate(parser.parse_args().cache)
