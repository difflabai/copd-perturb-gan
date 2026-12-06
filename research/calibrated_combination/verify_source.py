"""Verify the recorded patient counts against a ClinicalTrials.gov v2 study JSON."""

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


TITLES = [
    "Placebo",
    "Aclidinium 400 μg",
    "Formoterol 12 μg",
    "Aclidinium/Formoterol 400/12 μg",
]
STUDIES = {"NCT01462942": ("acliform", TITLES), "NCT01437397": ("augment", TITLES)}


def verify(path):
    doc = json.loads(path.read_bytes())
    trial_id = doc["protocolSection"]["identificationModule"]["nctId"]
    name, arm_names = STUDIES[trial_id]
    res = doc["resultsSection"]
    flow = res["participantFlowModule"]
    period = flow["periods"][0]
    groups = {g["title"]: g["id"] for g in flow["groups"]}
    milestones = {
        m["type"]: {r["groupId"]: int(r["numSubjects"]) for r in m["achievements"]}
        for m in period["milestones"]
    }
    for arm, title in zip(["neither", "first", "second", "both"], arm_names):
        group = groups[title]
        n = milestones["STARTED"][group]
        done = milestones["COMPLETED"][group]
        reasons = {
            reason["type"]: next(
                int(r["numSubjects"])
                for r in reason["reasons"]
                if r["groupId"] == group
            )
            for reason in period["dropWithdraws"]
        }
        if done + sum(reasons.values()) != n:
            raise ValueError("Incomplete trial flow")
        ae, lack = reasons["Adverse Event"], reasons["Lack of Efficacy"]
        observed = [done, n - done - ae - lack, ae, lack]
        with (ROOT / name / f"{arm}.csv").open() as stream:
            locked = {
                (r["first"], r["second"]): int(r["people"])
                for r in csv.DictReader(stream)
            }
        if locked != dict(
            zip([("no", "no"), ("no", "yes"), ("yes", "no"), ("yes", "yes")], observed)
        ):
            raise ValueError(f"{trial_id} count mismatch in {arm}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study_json", type=Path)
    verify(cli.parse_args().study_json)
    print("Verified registry flow and study endpoint counts")
