"""Link recorded day-85 questionnaire responses, treatment arms and participant flow."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "revefenacin"
LOCK = P / "receipt.json"
PLAN = HERE / "REVEFENACIN_PLAN.md"
FILES = ["arms.csv", "inputs.csv", "rank.csv"]
RANKS = HERE / "full_decoder" / "ranks.csv"
PAST = HERE / "everyday" / "missing_responses.csv"
HASHES = {
    "NCT02459080.json": "df5bf47bfb82cb564ecebcf3cf326731e12e896caf3fb4d7bd20e9180c9251b0",
    "NCT02512510.json": "5883cda963d1fc27a3cd62d1a035b52f0efb581bdb76809de20fb9b48a800625",
    "NCT05046795.json": "1f01b0b621060da392cfcf91deb777e9a5df71355c46dd54d09e35182e4fc692",
    "210598Orig1s000SumR.pdf": "b24d88a8b30098d777a25febde21e5e4b829bd754e1c7a4a715c43291c99ea88",
    "210598Orig1s000StatR.pdf": "ca848b3a73f245dbb7e351b67da653bb2ca64e1072273a80a708b60d61a182ec",
    "210598Orig1s000CrossR.pdf": "9572870b9db7bd029269f7785420d7e37a8673e0242021e7b222a66abd499ed2",
}
KEYS = {"NCT02459080": "0126", "NCT02512510": "0127", "NCT05046795": "REV-3001"}
FIRST, SECOND, THIRD = list(KEYS)
DOSES = ["88", "175", "placebo"]
QUEST = (
    "St. George's Respiratory Questionnaire (SGRQ) Proportion of Responders on Day 85"
)
CHINA = "Number (%) of SGRQ Responders on Day 85"
US = "https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/"
REG = "https://clinicaltrials.gov/api/v2/studies/"


def stamp(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def publish(path, x, check):
    raw = (
        x.to_csv(index=False, lineterminator="\n", float_format="%.12g")
        if isinstance(x, pd.DataFrame)
        else json.dumps(x, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    if check:
        if raw.encode() != path.read_bytes():
            raise ValueError("Changed " + str(path))
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw.encode())


def sources(folder, fetch):
    out = []
    for name, h in HASHES.items():
        url = REG + name[:11] if name.endswith(".json") else US + name
        if folder:
            f = folder / name
            if fetch and not f.exists():
                folder.mkdir(exist_ok=True, parents=True)
                with urlopen(url, timeout=100) as resp:
                    raw = resp.read()
                if hashlib.sha256(raw).hexdigest() != h:
                    raise ValueError("Different source version " + name)
                f.write_bytes(raw)
            if stamp(f) != h:
                raise ValueError("Changed input " + name)
        out.append({"file": name, "url": url, "sha256": h})
    return pd.DataFrame(out)


def index(v, k="groupId"):
    out = {x[k]: x for x in v}
    if len(out) != len(v):
        raise ValueError("Repeated group")
    return out


def get_arm(group, china):
    title = group["title"]
    desc = group.get("description", "")
    if china:
        if title == "Revefenacin Inhalation Solution 175 mcg QD." and "175 mcg" in desc:
            return "175"
        if title == "Placebo Inhalation Solution QD." and desc.startswith(
            "Placebo inhalation"
        ):
            return "placebo"
    else:
        for t, dose in zip(["TD-4208-1", "TD-4208-2", "Placebo"], DOSES, strict=True):
            if title == t and desc.splitlines()[0] == (
                "Placebo" if dose == "placebo" else dose + " mcg"
            ):
                return dose
    raise ValueError("Unmatched dose")


def group_map(g, china):
    mapping = {get_arm(v, china): v["id"] for v in g}
    if (
        len(mapping) != len(g)
        or len(set(mapping.values())) != len(g)
        or set(mapping) != set(DOSES[1:] if china else DOSES)
    ):
        raise ValueError("Missing arm")
    return mapping


def extract(a, key):
    p = a["protocolSection"]
    r = a["resultsSection"]
    id = p["identificationModule"]
    design = p["designModule"]
    d = design["designInfo"]
    china = key == THIRD
    date = p["statusModule"]["lastUpdatePostDateStruct"]["date"]
    if (
        id["nctId"] != key
        or id["orgStudyIdInfo"]["id"] != KEYS[key]
        or date != ("2024-11-01" if china else "2022-02-24")
        or d["allocation"] != "RANDOMIZED"
        or d["interventionModel"] != "PARALLEL"
        or not {"PARTICIPANT", "INVESTIGATOR"} <= set(d["maskingInfo"]["whoMasked"])
    ):
        raise ValueError("Unexpected trial or design")
    (q,) = [
        v
        for v in r["outcomeMeasuresModule"]["outcomeMeasures"]
        if v["title"] == (CHINA if china else QUEST)
    ]
    if (
        q["type"] != "SECONDARY"
        or q["paramType"] != "COUNT_OF_PARTICIPANTS"
        or q["unitOfMeasure"] != "Participants"
        or q["timeFrame"] not in ("Day 85", "Baseline to Day 85")
        or "decrease" not in q["description"]
        or ("≥4 units" if china else "4 or more units") not in q["description"]
    ):
        raise ValueError("Wrong endpoint")
    (den,) = q["denoms"]
    if den["units"] != "Participants":
        raise ValueError("Invalid counts")
    (cl,) = q["classes"]
    (cat,) = cl["categories"]
    count = index(cat["measurements"])
    measured = index(den["counts"])
    f = r["participantFlowModule"]
    (period,) = f["periods"]
    times = {v["type"]: index(v["achievements"]) for v in period["milestones"]}
    b = r["baselineCharacteristicsModule"]
    (base,) = b["denoms"]
    users = index(base["counts"])
    title = {g["title"]: g["id"] for g in b["groups"]}
    info = r["adverseEventsModule"]
    harm = index(info["eventGroups"], "id")
    om, fm, em = [
        group_map(v, china) for v in [q["groups"], f["groups"], info["eventGroups"]]
    ]
    if set(count) != set(measured) or set(measured) != set(om.values()):
        raise ValueError("Missing questionnaire record")
    label = {g["id"]: g["title"] for g in f["groups"]}
    covars = {}
    for u in b["measures"]:
        if u["title"] in [
            "Smoking Status",
            "Concomitant inhaled corticosteroid use",
            "Concomitant long acting beta agonist use",
        ]:
            for c in u["classes"]:
                for category in c["categories"]:
                    k = (u["title"], c.get("title", category.get("title")))
                    covars[k] = index(category["measurements"])
    result = []
    for dose in DOSES[1:] if china else DOSES:
        flow = fm[dose]
        og = om[dose]
        eg = em[dose]
        bg = title[label[flow]]

        def people(key, flow=flow):
            return int(times[key][flow]["numSubjects"])

        def members(k, value="Yes", bg=bg):
            return int(covars[k, value][bg]["value"])

        group = harm[eg]
        rec = {
            "trial": key,
            "study": KEYS[key],
            "updated": date,
            "dose": dose,
            "flow": flow,
            "baseline": bg,
            "outcome": og,
            "safety": eg,
            "masking": d["maskingInfo"]["masking"],
            "enrollment": design["enrollmentInfo"]["count"],
            "started": people("STARTED"),
            "completed": people("COMPLETED"),
            "stopped": people("NOT COMPLETED"),
            "at_baseline": int(users[bg]["value"]),
            "responders": int(count[og]["value"]),
            "assessed": int(measured[og]["value"]),
            "serious": group["seriousNumAffected"],
            "serious_n": group["seriousNumAtRisk"],
            "deaths": group["deathsNumAffected"],
            "death_n": group["deathsNumAtRisk"],
            "safety_window": info["timeFrame"],
            "current": None if china else members("Smoking Status", "Current Smoker"),
            "former": None if china else members("Smoking Status", "Former Smoker"),
            "ics": members("Concomitant inhaled corticosteroid use") if china else None,
            "laba": members("Concomitant long acting beta agonist use")
            if china
            else None,
        }
        result.append(rec)
    if china:
        (analysis,) = q["analyses"]
        if analysis["groupIds"] != [om["175"], om["placebo"]] or [
            analysis[x]
            for x in ["paramValue", "ciLowerLimit", "ciUpperLimit", "pValue"]
        ] != ["2.1", "1.16", "3.84", "0.0144"]:
            raise ValueError("Changed China analysis")
    return pd.DataFrame(result)


def validate(t):
    keys = [(a, b) for a in KEYS for b in (DOSES if a != THIRD else DOSES[1:])]
    if (
        list(zip(t.trial, t.dose, strict=True)) != keys
        or not (t.started == t.completed + t.stopped).all()
        or not (t.started >= t.at_baseline).all()
        or not (t.at_baseline >= t.assessed).all()
        or not t.responders.between(0, t.assessed).all()
        or not (t.assessed > 0).all()
        or not t.serious.between(0, t.serious_n).all()
        or not t.deaths.between(0, t.death_n).all()
    ):
        raise ValueError("Invalid arm counts")
    prev = pd.read_csv(PAST).set_index("trial", verify_integrity=True)
    for key in KEYS:
        v = t[t.trial.eq(key)].set_index("dose")
        if v.started.sum() + (key == THIRD) != v.enrollment.iloc[0]:
            raise ValueError("Enrollment differs")
        if key == THIRD:
            continue
        if not (v.current + v.former == v.at_baseline).all():
            raise ValueError("Smoking groups")
        a, b = v.loc["88"], v.loc["placebo"]
        if [
            a.responders,
            b.responders,
            a.assessed,
            b.assessed,
            a.started,
            b.started,
        ] != prev.loc[
            key, ["treated", "controls", "assessed", "compared", "started", "placebo"]
        ].tolist():
            raise ValueError("Earlier result differs")
        # Independent arithmetic check against the FDA summary review p. 17.
        pct = (100 * v.responders / v.assessed).round(1).tolist()
        if pct != ([47.3, 48.9, 33.8] if key == FIRST else [46.2, 45.0, 38.6]):
            raise ValueError("Review disagreement")
    return t


def ranks():
    t = pd.read_csv(RANKS)
    a = t[t.panel.eq("daily")]
    methods = [
        "gene_generated",
        "gene_direct",
        "balanced_generated",
        "short_generated",
        "decoded_generated",
        "enrolled",
    ]
    b = a[a.method.isin(methods)]
    if set(b.method) != set(methods) or not b.groupby("method").size().eq(25).all():
        raise ValueError("Different methods")
    q = (
        b[b.parent.eq("CHEMBL3833319")]
        .set_index("method", verify_integrity=True)
        .loc[methods]
        .reset_index()
    )
    if not q.trial.eq(FIRST).all() or not q.picked.eq(q["rank"].le(4)).all():
        raise ValueError("Changed rank")
    return q[["method", "trial", "drug", "rank", "picked"]]


def receipt():
    paths = [PAST, RANKS, PLAN, HERE / "revefenacin_inputs.py", *[P / f for f in FILES]]
    return {str(f.relative_to(HERE)): stamp(f) for f in paths}


def frozen():
    if json.loads(LOCK.read_text()) != receipt():
        raise ValueError("Changed counts")
    return validate(pd.read_csv(P / FILES[0], dtype={"dose": str, "study": str}))


def run(folder, check, fetch):
    if not folder and not check:
        raise ValueError("Supply the registry and review directory")
    s = sources(folder, fetch)
    t = (
        validate(
            pd.concat(
                [
                    extract(json.loads((folder / (k + ".json")).read_bytes()), k)
                    for k in KEYS
                ],
                ignore_index=True,
            )
        )
        if folder
        else frozen()
    )
    for f, x in zip(FILES, [t, s, ranks()], strict=True):
        publish(P / f, x, check)
    publish(LOCK, receipt(), check)
    print(
        frozen()[["study", "dose", "started", "assessed", "responders"]].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", nargs="?", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--fetch", action="store_true")
    run(**vars(p.parse_args()))
