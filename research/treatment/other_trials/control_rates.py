"""Compare the prespecified outcomes and the exact serious COPD term for the same trial."""

import argparse
from pathlib import Path

from compare import BASE, emit, index, read, rows
from extract_results import verified

RATES = {
    "NCT00297102": [(2, "moderate or severe")],
    "NCT00297115": [(2, "moderate or severe")],
    "NCT01005901": [(13, "moderate or severe")],
    "NCT01329029": [(1, "moderate or severe"), (3, "severe")],
    "NCT01443845": [(1, "moderate or severe"), (2, "severe")],
}
TERM = "Chronic obstructive pulmonary disease"


def extract(cache):
    prior = index(rows(BASE / "direct_trials/comparisons.csv"), ["trial", "key"])
    records = index(read("records.csv.gz"), ["trial"])
    harms = index(
        [
            r
            for r in read("event_pairs.csv")
            if r["term"] == TERM and r["status"] == "paired"
        ],
        ["trial", "key"],
    )
    shared = [
        r
        for r in read("frozen.csv")
        if r["earlier_comparison"] == "1" and r["events"] == "1"
    ]
    if len(shared) != len(RATES) or {r["trial"] for r in shared} != set(RATES):
        raise ValueError("Earlier comparison set changed")
    for r in shared:
        n = r["trial"]
        a = prior[n, r["key"]]
        h = harms[n, r["key"]]
        doc, digest = verified(cache, "results", n, r["updated"])
        if digest != records[n,]["results_hash"]:
            raise ValueError(n)
        raw = doc["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
        for j, severity in RATES[n]:
            o = raw[j - 1]
            if (
                "exacerbation" not in o["title"].lower()
                or "year" not in o["unitOfMeasure"]
            ):
                raise ValueError((n, j))
            # Independently check each outcome's group order.
            treated = "OG001" if n == "NCT01443845" else "OG000"
            g, b = sorted(o["groups"], key=lambda t: t["id"] != treated)
            if (
                a["name"] not in g["title"].lower()
                or "placebo" not in b["title"].lower()
            ):
                raise ValueError((n, j))
            (category,) = o["classes"]
            (values,) = category["categories"]
            paired = index(values["measurements"], ["groupId"])
            (counts,) = o["denoms"]
            if counts["units"] != "Participants":
                raise ValueError(n)
            pop = index(counts["counts"], ["groupId"])
            analyses = o.get("analyses", [])
            # Keep subgroup analyses separately in links to the registry.
            t = analyses[0] if analyses else {}
            if t and (
                t["paramType"].lower() != "rate ratio"
                or t["ciPctValue"] != "95"
                or set(t["groupIds"]) != {g["id"], b["id"]}
            ):
                raise ValueError(n)
            yield {
                "trial": n,
                "name": r["name"],
                "outcome": j,
                "kind": o["type"],
                "severity": severity,
                "time": o["timeFrame"],
                "unit": o["unitOfMeasure"],
                "analysis": 1 if t else "",
                "with_group": g["id"],
                "control_group": b["id"],
                "with_rate": paired[g["id"],]["value"],
                "control_rate": paired[b["id"],]["value"],
                "with_n": pop[g["id"],]["value"],
                "control_n": pop[b["id"],]["value"],
                "ratio": t.get("paramValue", ""),
                "lower": t.get("ciLowerLimit", ""),
                "upper": t.get("ciUpperLimit", ""),
                "p": t.get("pValue", ""),
                "serious_term": h["term"],
                "position": h["position"],
                **{
                    "safety_" + k: h[k]
                    for k in (
                        "with_group",
                        "control_group",
                        "with_affected",
                        "control_affected",
                        "with_at_risk",
                        "control_at_risk",
                    )
                },
                "smoking": a["smoking"],
                "source": h["source"],
            }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    emit("control_rates.csv", list(extract(a.cache)), a.check)
