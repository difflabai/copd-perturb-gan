"""Read randomized arm margins in the two matching ClinicalTrials.gov records."""

import hashlib
import json
import os
import re
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEV, HELD = "NCT01009463", "NCT01017952"
DIGEST = {
    DEV: "84461e919a79ad4e2f8c50ea9492f1e374e7e898222da6de01fb9b1ada56be2a",
    HELD: "194b26d59ee898359e29875df7b2920d64bf8876926d059f949b388aad97edbf",
}
DOSES = [0, 50, 100, 200]
ENDPOINTS = ["exacerbation", "serious_pneumonia"]


def verified_json(data, nct):
    value = json.loads(data)
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(canonical).hexdigest() == DIGEST[nct]
    return value


def record(cache, nct):
    path = cache / (nct + ".json")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            with urlopen(
                "https://clinicaltrials.gov/api/v2/studies/" + nct, timeout=45
            ) as r:
                temp.write_bytes(r.read())
            verified_json(temp.read_bytes(), nct)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    j = verified_json(path.read_bytes(), nct)
    assert j["protocolSection"]["identificationModule"]["nctId"] == nct
    return j["resultsSection"]


def dose(title):
    if "FF" not in title and "VI 25" in title:
        return 0
    match = re.search(r"(50|100|200)\s*/\s*25", title)
    if not match:
        raise ValueError(title)
    return int(match[1])


def measure(results, prefix):
    matches = [
        m
        for m in results["outcomeMeasuresModule"]["outcomeMeasures"]
        if m["title"].lower().startswith(prefix.lower())
    ]
    assert len(matches) == 1, prefix
    return matches[0]


def margins(results):
    m = measure(results, "Time to First Occurrence")
    assert m["paramType"] == "NUMBER" and m["unitOfMeasure"].lower() == "participants"
    titles = {g["id"]: dose(g["title"]) for g in m["groups"]}
    counts = {g["groupId"]: int(g["value"]) for g in m["denoms"][0]["counts"]}
    vals = m["classes"][0]["categories"][0]["measurements"]
    rows = [
        (titles[v["groupId"]], ENDPOINTS[0], counts[v["groupId"]], int(v["value"]))
        for v in vals
    ]
    events = results["adverseEventsModule"]
    groups = {g["id"]: dose(g["title"]) for g in events["eventGroups"]}
    (pneumonia,) = [
        t for t in events["seriousEvents"] if t["term"].casefold() == "pneumonia"
    ]
    rows.extend(
        (groups[s["groupId"]], ENDPOINTS[1], s["numAtRisk"], s["numAffected"])
        for s in pneumonia["stats"]
    )
    frame = pd.DataFrame(
        rows, columns=["dose", "endpoint", "n", "affected"]
    ).sort_values(["endpoint", "dose"])
    assert len(frame) == 8 and not frame.duplicated(["dose", "endpoint"]).any()
    assert (frame.groupby("dose").n.nunique() == 1).all() and set(frame.dose) == set(
        DOSES
    )
    assert ((frame.affected >= 0) & (frame.affected <= frame.n)).all()
    return frame.reset_index(drop=True)


def inputs(frame, endpoint):
    rows = []
    for r in frame.loc[frame.endpoint == endpoint].itertuples():
        k = DOSES.index(r.dose)
        rows.extend([(k, 0)] * (r.n - r.affected) + [(k, 1)] * r.affected)
    raw = np.asarray(rows, dtype="<f8")
    return raw, hashlib.sha256(raw.tobytes()).hexdigest()


def save(name, frame, write):
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    p = HERE / name
    if write:
        p.write_text(content)
    else:
        assert p.read_text() == content, name
