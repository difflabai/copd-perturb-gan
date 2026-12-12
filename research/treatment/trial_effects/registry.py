"""Fetch ClinicalTrials.gov protocol metadata alone, in small batches."""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "human_targets"))
from resources import PROJECTS, TRAITS, cli, read, save, sha

__all__ = [
    "HERE",
    "PROJECTS",
    "ROOT",
    "TRAITS",
    "cli",
    "download",
    "fetch",
    "frame",
    "manifests",
    "read",
    "save",
    "sha",
    "therapy",
]

API = "https://clinicaltrials.gov/api/v2/"
FIELDS = "NCTId,BriefTitle,HasResults,ConditionsModule,DesignModule,ArmsInterventionsModule,OutcomesModule,LastUpdatePostDate,ResultsFirstPostDate,StudyFirstPostDate,StartDate,PrimaryCompletionDate,CompletionDate,OverallStatus"
CONTEXT = "NCTId,LastUpdatePostDate,HasResults,EligibilityModule"
ROOT = Path(os.environ["TRIALS"]).resolve()


def therapy(s):
    return Path(os.environ[PROJECTS[s]]).resolve() / "research/treatment/trial_effects"


def frame():
    src = read(
        "evidence_clinical_precedence",
        [
            "targetId",
            "diseaseId",
            "clinicalStage",
            "clinicalReportId",
            "drugId",
            "qualityControls",
        ],
        TRAITS.values(),
    )
    if src.qualityControls.str.len().any():
        raise ValueError("Evidence flags changed")
    src = src.loc[
        src.clinicalStage.isin(["PHASE_2", "PHASE_2_3", "PHASE_3", "PHASE_4"])
        & src.clinicalReportId.str.fullmatch(r"(?i)nct[0-9]{8}")
    ].drop(columns=["qualityControls"])
    d = read("drug_molecule", ["id", "name", "parentId"])
    src = src.merge(
        d, left_on="drugId", right_on="id", how="left", validate="many_to_one"
    )
    if src.name.isna().any():
        raise ValueError("Unidentified drug")
    src["parent"] = src.parentId.fillna(src.drugId)
    src["trial"] = src.clinicalReportId.str.upper()
    src["project"] = src.diseaseId.map({v: k for k, v in TRAITS.items()})
    return (
        src[
            [
                "project",
                "trial",
                "parent",
                "drugId",
                "name",
                "targetId",
                "clinicalStage",
            ]
        ]
        .drop_duplicates()
        .sort_values(
            ["project", "trial", "parent", "drugId", "targetId", "clinicalStage"]
        )
    )


def download(url):
    for i in range(6):
        time.sleep(1.35 * (1 + i))
        try:
            with urlopen(url, timeout=75) as f:
                return json.load(f)
        except Exception as e:
            if i == 5:
                raise
            print("Retry", str(e)[:80], flush=True)


def fetch(ids, fields, cache, allow_results=False):
    if not allow_results and fields not in {FIELDS, CONTEXT}:
        raise ValueError("Protocol fields only")
    cache.mkdir(exist_ok=True, parents=True)
    ordered = sorted(set(ids))
    missing = []
    for i in range(0, len(ordered), 40):
        chunk = ordered[i : i + 40]
        need = [k for k in chunk if not (cache / (k + ".json")).is_file()]
        if not need:
            continue
        url = (
            API
            + "studies?"
            + urlencode(
                dict(
                    fields=fields,
                    format="json",
                    pageSize=100,
                    countTotal="true",
                    **{"filter.ids": ",".join(need)},
                )
            )
        )
        results = download(url)
        if results["totalCount"] != len(results["studies"]):
            raise ValueError(
                f"Incomplete download, expected {len(need)}, found {results['totalCount']}"
            )
        seen = set()
        for row in results["studies"]:
            key = row["protocolSection"]["identificationModule"]["nctId"]
            if key not in need or key in seen:
                raise ValueError("Unexpected trial")
            if not allow_results and set(row) - {"hasResults", "protocolSection"}:
                raise ValueError("Unexpected fields")
            seen.add(key)
            out = cache / (key + ".json")
            tmp = out.with_suffix(".new")
            tmp.write_text(
                json.dumps(
                    row, sort_keys=True, separators=(",", ":"), ensure_ascii=False
                )
                + "\n"
            )
            tmp.replace(out)
        missing.extend(sorted(set(need) - seen))
        print(
            cache.name,
            i + len(chunk),
            "/",
            len(ordered),
            "absent",
            len(missing),
            flush=True,
        )
    return missing


def manifests(ids, cache):
    rows = []
    for key in sorted(set(ids)):
        src = cache / (key + ".json")
        row = {
            "trial": key,
            "sha256": None,
            "last_update": None,
            "results_posted": None,
        }
        if src.is_file():
            m = json.loads(src.read_text())
            if m["protocolSection"]["identificationModule"]["nctId"] != key:
                raise ValueError(key)
            st = m["protocolSection"]["statusModule"]
            row.update(
                sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                last_update=st["lastUpdatePostDateStruct"]["date"],
                results_posted=m.get("hasResults", False),
            )
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--download", action="store_true")
    args = a.parse_args()
    df = frame()
    print(df.groupby("project").nunique())
    if args.download:
        ROOT.mkdir(parents=True, exist_ok=True)
        before = download(API + "version")
        print("Processed", before)
        missing = fetch(df.trial, FIELDS, ROOT / "protocol")
        print("Missing", missing)
        after = download(API + "version")
        if after != before:
            raise ValueError("Refresh spanned snapshots")
        (ROOT / "protocol_version.json").write_text(
            json.dumps(before, indent=2, sort_keys=True) + "\n"
        )
    dates = manifests(df.trial, ROOT / "protocol")
    print(
        "Total",
        len(dates),
        "missing",
        dates.sha256.isna().sum(),
        "results",
        dates.results_posted.sum(),
    )
