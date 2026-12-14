"""Keep eligibility and trial results separate. Refuse scoring on an unfrozen panel."""

import argparse
import json

import pandas as pd

from registry import (
    API,
    CONTEXT,
    PROJECTS,
    ROOT,
    download,
    fetch,
    manifests,
    save,
    therapy,
)

EFFECTS = "NCTId,LastUpdatePostDate,HasResults,ParticipantFlowModule,AdverseEventsModule,OutcomeMeasuresModule"


def selected_rows():
    frames = []
    for s in PROJECTS:
        d = pd.read_csv(therapy(s) / "screen.csv", keep_default_na=False)
        rows = d[d.status.eq("selected")]
        if (
            not rows.parent.is_unique
            or len(rows) != {"copd": 21, "osteo": 8, "alz": 21}[s]
        ):
            raise ValueError("Check selection")
        frames.append(rows.assign(study=s))
    df = pd.concat(frames, ignore_index=True)
    if not df.trial.is_unique:
        raise ValueError("Repeated study")
    return df


def require_picks():
    from trial_rank import freeze

    for study in PROJECTS:
        for stage, filename in enumerate(("targets.csv", "molecules.csv")):
            frame = pd.read_csv(
                therapy(study) / filename,
                keep_default_na=False,
                float_precision="round_trip",
            )
            freeze(study, frame, stage, False)


def local(nct, which):
    if which not in ("protocol", "context", "results"):
        raise ValueError("Unknown cache")
    obj = json.loads((ROOT / which / (nct + ".json")).read_text())
    p = obj["protocolSection"]
    if p["identificationModule"]["nctId"] != nct or not obj.get("hasResults"):
        raise ValueError("Trial identity or flag")
    if which == "results":
        return obj["resultsSection"]
    if "resultsSection" in obj:
        raise ValueError("Unexpected clinical outcome")
    return p


def snapshots(what, network, write):
    df = selected_rows()
    results = what == "results"
    if results:
        require_picks()
    meta = ROOT / (what + "_version.json")
    if network:
        before = download(API + "version")
        missing = fetch(
            df.trial,
            EFFECTS if results else CONTEXT,
            ROOT / what,
            allow_results=results,
        )
        if missing or before != download(API + "version"):
            raise ValueError(f"Incomplete snapshot of {what}: {missing}")
        if meta.exists() and json.loads(meta.read_text()) != before:
            raise ValueError("Dates changed. Use a fresh cache for a new snapshot.")
        meta.write_text(json.dumps(before, indent=2, sort_keys=True) + "\n")
    source = json.loads(meta.read_text())
    print(what, source)
    for s in PROJECTS:
        ids = df.loc[df.study == s, "trial"]
        records = manifests(ids, ROOT / what)
        for nct in ids:
            if not local(nct, what):
                raise ValueError("Missing module")
        earlier = pd.read_csv(
            therapy(s) / "protocol_hashes.csv.gz", keep_default_na=False
        ).set_index("trial")
        if (records.last_update != records.trial.map(earlier.last_update)).any():
            raise ValueError(
                "Study updated since protocol selection. Review the changed study."
            )
        records["registry_release"] = source["apiVersion"]
        records["data_timestamp"] = source["dataTimestamp"]
        save(therapy(s) / (what + "_hashes.csv"), records, write)
        print(s, len(records))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("module", choices=["context", "results"])
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--write", action="store_true")
    opts = ap.parse_args()
    snapshots(opts.module, opts.download, opts.write)
