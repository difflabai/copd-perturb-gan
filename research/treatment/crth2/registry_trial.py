"""Compare registered AZD1981 arm-level results with the published trial contrasts."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
NCT = "NCT00690482"
DIGEST = "18e0e21de1c66a604e9acad5ede141839b30145161ed7d9c12a6b7bbcc47b83e"
# Trial report https://doi.org/10.1016/j.rmed.2013.06.006
# Text and Table 2. AZD1981 minus placebo. Final entry is signed benchmark.
PAPER = {
    "FEV1": (-0.015, -0.100, 0.070, 0.1),
    "Clinical COPD Questionnaire": (0.042, -0.21, 0.30, -0.4),
    "COPD Symptom Breathing Score": (-0.082, -0.239, 0.075, None),
    "COPD Symptom Sleep Score": (-0.067, -0.232, 0.099, None),
    "COPD Symptom Cough Score": (-0.111, -0.286, 0.063, None),
    "COPD Symptom Sputum Score": (0.003, -0.176, 0.181, None),
    "walk_m": (-2.7, -20.0, 15.0, 25.0),
}


def save(name, t, write):
    f = HERE / (name + ".csv")
    data = pd.DataFrame(t).to_csv(index=False, float_format="%.9g", lineterminator="\n")
    if write:
        f.write_text(data)
    elif f.read_text() != data:
        raise ValueError(name)
    print(name, len(t))


def read(folder):
    f = folder / (NCT + ".json")
    raw = f.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Check source version")
    j = json.loads(raw)
    study = j["protocolSection"]["identificationModule"]
    if study["nctId"] != NCT or study["orgStudyIdInfo"]["id"] != "D9831C00001":
        raise ValueError("Study")
    return j["resultsSection"]


def ordered(d, groups, field):
    by = {x["groupId"]: float(x[field]) for x in d}
    return np.array([by[groups[k]] for k in ["AZD1981", "Placebo"]])


def mapping(groups):
    val = {g["title"]: g["id"] for g in groups}
    if len(val) != 2 or set(val) != {"AZD1981", "Placebo"}:
        raise ValueError("Trial arms")
    return val


def wilson(k, n):
    if not 0 <= k <= n or n <= 0:
        raise ValueError("Events")
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    return (
        p
        + z * z / (2 * n)
        + np.array([-1.0, 1.0]) * z * np.sqrt((p * (1 - p) + z * z / (4 * n)) / n)
    ) / (1 + z * z / n)


def risk(k, n):
    p, q = k / n
    a, b = wilson(k[0], n[0])
    c, d = wilson(k[1], n[1])
    return {
        "treated": k[0],
        "active_n": n[0],
        "control": k[1],
        "placebo_n": n[1],
        "diff": p - q,
        "lo": p - q - np.hypot(p - a, d - q),
        "hi": p - q + np.hypot(b - p, q - c),
    }


def bounds(x, n, total, minimum, maximum):
    if np.any(total < n) or np.any(x < minimum) or np.any(x > maximum):
        raise ValueError("Range")
    lo = (n * x + (total - n) * minimum) / total
    hi = (n * x + (total - n) * maximum) / total
    return lo[0] - hi[1], hi[0] - lo[1]


def compare(r):
    flow = r["participantFlowModule"]
    map0 = mapping(flow["groups"])
    period = flow["periods"][0]
    nums = {
        q["type"]: ordered(q["achievements"], map0, "numSubjects")
        for q in period["milestones"]
    }
    totals = nums["STARTED"]
    np.testing.assert_equal(totals, [61, 57])
    np.testing.assert_equal(nums["COMPLETED"] + nums["NOT COMPLETED"], totals)
    events = [dict(endpoint="stopped", **risk(nums["NOT COMPLETED"], totals))]
    dropped = next(t for t in period["dropWithdraws"] if t["type"] == "Adverse Event")
    events.append(
        dict(
            endpoint="stopped_for_AE",
            **risk(ordered(dropped["reasons"], map0, "numSubjects"), totals),
        )
    )
    ag = r["adverseEventsModule"]["eventGroups"]
    safety = {q["title"]: q for q in ag}
    at_risk = np.array(
        [safety[name]["seriousNumAtRisk"] for name in ["AZD1981", "Placebo"]]
    )
    np.testing.assert_equal(at_risk, [61, 56])
    events.append(
        dict(
            endpoint="serious",
            **risk(
                np.array(
                    [
                        safety[name]["seriousNumAffected"]
                        for name in ["AZD1981", "Placebo"]
                    ]
                ),
                at_risk,
            ),
        )
    )
    rows = []
    source = {t["title"]: t for t in r["outcomeMeasuresModule"]["outcomeMeasures"]}
    if any("walk" in s.lower() for s in source):
        raise ValueError("New data")
    for key in [*PAPER, "Adverse Event"]:
        if key == "walk_m":
            summary = {}
        else:
            row = source[key]
            ids = mapping(row["groups"])
            n = ordered(row["denoms"][0]["counts"], ids, "value")
            v = row["classes"][0]["categories"][0]["measurements"]
            x = ordered(v, ids, "value")
            if key == "Adverse Event":
                np.testing.assert_equal(n, at_risk)
                events.append(dict(endpoint="any_AE", **risk(x, n)))
                continue
            if row["paramType"] != "MEAN" or row["dispersionType"] != "Full Range":
                raise ValueError("Reported scale changed")
            summary = {
                "azd": x[0],
                "active_n": n[0],
                "control": x[1],
                "placebo_n": n[1],
                "raw": x[0] - x[1],
            }
            if row["type"] == "PRIMARY":
                a = ordered(v, ids, "lowerLimit").min()
                b = ordered(v, ids, "upperLimit").max()
                summary["range_lo"], summary["range_hi"] = bounds(x, n, totals, a, b)
                if key == "Clinical COPD Questionnaire":
                    summary["scale_lo"], summary["scale_hi"] = bounds(
                        x, n, totals, -6.0, 6.0
                    )
        delta, lo, hi, tag = PAPER[key]
        rows.append(
            dict(
                endpoint=key,
                **summary,
                published=delta,
                lo=lo,
                hi=hi,
                benchmark=tag,
                compatible=lo <= tag <= hi if tag is not None else None,
            )
        )
    return pd.DataFrame(rows), pd.DataFrame(events)


def main(args):
    table, adverse = compare(read(args.folder))
    for name, t in [("contrasts", table), ("harms", adverse)]:
        save(name, t, args.write)
        print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    main(p.parse_args())
