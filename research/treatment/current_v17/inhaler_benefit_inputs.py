"""Verify the transcribed PDF fields against the stable trial groups and earlier reports."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "inhaler_benefit"
TRIALS = {"ETHOS": "NCT02465567", "KRONOS": "NCT02497001"}
PLAN = HERE / "INHALER_BENEFIT_PLAN.md"
DATA = P / "records.csv"
SOURCES = {
    "review.pdf": (
        "https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf",
        "827d84942e4715f57abe1f84ffd7a38250e0f14a9c66c984afcb5fd087055a73",
    ),
    "sap0.pdf": (
        "https://cdn.clinicaltrials.gov/large-docs/67/NCT02465567/SAP_001.pdf",
        "331856960fe2f7c3551c66f568c8a878441e9c1381dd73025b3903676273fe8c",
    ),
    "sap1.pdf": (
        "https://cdn.clinicaltrials.gov/large-docs/01/NCT02497001/SAP_000.pdf",
        "da5ab9a1f450d11018c0a291007de66ca66c874ff22f9df6111ef8a089dbb823",
    ),
    "NCT02465567.json": (
        "https://clinicaltrials.gov/api/v2/studies/NCT02465567",
        "79c534499cd4f90b2fdbe2af7878b9f80d1a9e66ae50cb7ec1d992881d276773",
    ),
    "NCT02497001.json": (
        "https://clinicaltrials.gov/api/v2/studies/NCT02497001",
        "d84e16cb7dcdcea506c4959a59e69b2a847467f7b004798b2983ddc8f25a00ad",
    ),
}
EARLIER = {
    "results": "a211c58ac07386530746ab17021b61c78a170d2d0441d063ac532b685b7c2f4a",
    "harms": "b111820f6022d6832f874c7c1a6f8bc6298d3166d538a6fd0e135302a7b028c0",
    "population": "3d704ef27829b25fd5758e924985e80f20f0d64cd71becc66a4dff86e2e6669d",
}
LOCK = P / "sources.json"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, x, check):
    s = (
        x.to_csv(index=False, lineterminator="\n", float_format="%.12g")
        if isinstance(x, pd.DataFrame)
        else json.dumps(x, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    if check:
        if path.read_bytes() != s.encode():
            raise ValueError("Changed file " + path.name)
    else:
        path.write_bytes(s.encode())


def receipt():
    return {
        "plan": "f99ec053aafeebf972073acd93d3541948212981",
        "external": SOURCES,
        "earlier": EARLIER,
        "sha": {
            v.name: sha(v) for v in [PLAN, DATA, HERE / "inhaler_benefit_inputs.py"]
        },
    }


def validate(table):
    groups = table.set_index(["trial", "group"], verify_integrity=True)
    if table.shape != (8, 14) or len(groups) != 8:
        raise ValueError("Different roster")
    values = table.iloc[:, 2:].to_numpy(float)
    v = values[~np.isnan(values)]
    if not np.isfinite(v).all() or (v < 0).any() or not np.equal(v, np.floor(v)).all():
        raise ValueError("Use integer counts")
    for trial, keys in [
        ("ETHOS", ["BGF320", "BGF160", "GFF", "BFF"]),
        ("KRONOS", ["BGF320", "GFF", "BFF", "TBH"]),
    ]:
        z = groups.loc[trial]
        if (
            list(z.index) != keys
            or (
                z[
                    [
                        "started",
                        "efficacy",
                        "safety",
                        "confirmed",
                        "full_confirmed",
                        "serious",
                        "deaths",
                    ]
                ]
                .isna()
                .any()
                .any()
            )
            or not (z.started >= z[["safety", "efficacy"]].max(axis=1)).all()
        ):
            raise ValueError("Unexpected arms")
        for a, b in [
            ("safety", "full_confirmed"),
            ("safety", "serious"),
            ("safety", "deaths"),
            ("serious", "full_serious_confirmed"),
            ("full_confirmed", "confirmed"),
            ("full_serious_confirmed", "serious_confirmed"),
            ("confirmed", "serious_confirmed"),
            ("efficacy", "responders"),
            ("started", "policy"),
        ]:
            if (z[a] < z[b]).any():
                raise ValueError("Impossible totals")
    for item, h in EARLIER.items():
        file = HERE / "comparators" / (item + ".csv")
        if sha(file) != h:
            raise ValueError("Earlier study changed")
        old = pd.read_csv(file)
        for name, trial in TRIALS.items():
            match = old[old.trial.eq(trial)]
            if len(match) != 1:
                raise ValueError("Unknown comparison")
            x = match.iloc[0]
            for group, arm, side in [
                ("BGF320", "active", "a"),
                ("GFF", "control", "b"),
            ]:
                row = groups.loc[name, group]
                if item == "results":
                    val = (
                        row.responders if name == "ETHOS" else row.reported_tenths / 10
                    )
                    if x[arm + "_value"] != val or x[arm + "_n"] != row.efficacy:
                        raise ValueError("Response")
                elif item == "population":
                    if x["started_" + side] != row.started:
                        raise ValueError("Assignment")
                else:
                    for col in ["serious", "deaths"]:
                        if (
                            x[col + "_" + arm] != row[col]
                            or x[col + "_n_" + arm] != row.safety
                        ):
                            raise ValueError("Serious events")
    return table


def records():
    return validate(pd.read_csv(DATA))


def confirm(v, name, rows):
    if v["protocolSection"]["identificationModule"]["nctId"] != TRIALS[name]:
        raise ValueError("Wrong trial")
    expected = {
        "BGF320": "BGF MDI 320/",
        "BGF160": "BGF MDI 160/",
        "BFF": "BFF MDI",
        "GFF": "GFF MDI",
        "TBH": "Symbicort",
    }
    a = v["resultsSection"]
    f = a["participantFlowModule"]
    y = f["periods"][0]["milestones"][0]
    if y["type"] != "STARTED":
        raise ValueError("Started count missing")
    for i, row in enumerate(rows.itertuples()):
        g = f["groups"][i]
        k = a["adverseEventsModule"]["eventGroups"][i]
        u = y["achievements"][i]
        if (
            not g["title"].startswith(expected[row.group])
            or not k["title"].startswith(expected[row.group])
            or u["groupId"] != g["id"]
            or int(u["numSubjects"]) != row.started
        ):
            raise ValueError("Group labels or counts")
        for term in ["serious", "deaths"]:
            if k[term + "NumAtRisk"] != row.safety or k[
                term + "NumAffected"
            ] != getattr(row, term):
                raise ValueError("Different safety counts")
    m = a["outcomeMeasuresModule"]["outcomeMeasures"][3 if name == "ETHOS" else 5]
    if "SGRQ" not in m["title"] or "Week 24" not in m["timeFrame"]:
        raise ValueError("Different response window")
    values = m["classes"][0]["categories"][0]["measurements"]
    if name == "ETHOS":
        for i, row in enumerate(rows.itertuples()):
            g = m["groups"][i]
            d = m["denoms"][0]["counts"][i]
            if (
                not g["title"].startswith(expected[row.group])
                or d["groupId"] != g["id"]
                or values[i]["groupId"] != g["id"]
                or int(d["value"]) != row.efficacy
                or float(values[i]["value"]) != row.responders
            ):
                raise ValueError("Wrong response record")
    elif (
        m["paramType"] != "LEAST_SQUARES_MEAN"
        or not m["groups"][0]["title"].startswith("GFF MDI")
        or m["groups"][0]["id"] != values[0]["groupId"]
        or [values[0][k] for k in ["value", "lowerLimit", "upperLimit"]]
        != ["6.06", "0.30", "11.82"]
    ):
        raise ValueError("The registry provides a difference")


def frozen():
    save(LOCK, receipt(), True)
    return records()


def run(cache, check):
    z = records()
    if cache:
        cache.mkdir(exist_ok=True, parents=True)
        for key, (url, digest) in SOURCES.items():
            p = cache / key
            if not p.exists():
                with urlopen(url, timeout=90) as r:
                    b = r.read()
                if hashlib.sha256(b).hexdigest() != digest:
                    raise ValueError("Source changed " + key)
                p.write_bytes(b)
            if sha(p) != digest:
                raise ValueError("Review new document " + key)
        for name, trial in TRIALS.items():
            confirm(
                json.loads((cache / (trial + ".json")).read_text()),
                name,
                z[z.trial.eq(name)],
            )
    elif not check:
        raise ValueError("Supply source archive")
    save(LOCK, receipt(), check)
    print(len(frozen()), "arms")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
