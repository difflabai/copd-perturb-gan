"""Check eligibility or results for each registered comparison in the new screen."""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "trial_effects"))
import functools
import operator

import registry as reg
from collect import EFFECTS
from registry import ROOT, sha

CACHE = ROOT / "multi"


def directory(d):
    return reg.therapy(d).parent / "current_v17" / "multi"


def inputs(d):
    p = directory(d)
    for name, h in json.loads((p / "inputs.json").read_text()).items():
        if sha(p.parent / name) != h:
            raise ValueError("Screens changed")
    return pd.read_csv(p / "screen.csv", keep_default_na=False)


def trials(which):
    matched = {}
    for d in reg.PROJECTS:
        tab = inputs(d)
        matched[d] = tab.loc[~tab.status.eq("exclude"), "trial"].to_list()
        if which == "results":
            folder = directory(d)
            for f, h in json.loads((folder / "lock.json").read_text()).items():
                if sha(folder.parents[2] / f) != h:
                    raise ValueError("Changed predictions")
    ids = functools.reduce(operator.iadd, matched.values(), [])
    if len(set(ids)) != len(ids) or len(ids) != 92:
        raise ValueError("Missing or repeated trial")
    return matched, ids


def entry(nct, which):
    loc = ROOT if which == "protocol" else CACHE
    if which not in ("results", "protocol", "context"):
        raise ValueError(which)
    x = json.loads((loc / which / (nct + ".json")).read_text())
    p = x["protocolSection"]
    if p["identificationModule"]["nctId"] != nct or not x.get("hasResults"):
        raise ValueError("Trial identity or flag")
    if which == "results":
        return x["resultsSection"]
    if "resultsSection" in x:
        raise ValueError("Unexpected result fields")
    return p


def snapshot(which, download, write):
    rows, all_ids = trials(which)
    results = which == "results"
    path = CACHE / which
    meta = CACHE / (which + "_version.json")
    if download:
        before = reg.download(reg.API + "version")
        if meta.exists() and before != json.loads(meta.read_text()):
            raise ValueError("Use a separate snapshot directory")
        missed = reg.fetch(
            all_ids, EFFECTS if results else reg.CONTEXT, path, allow_results=results
        )
        if missed or before != reg.download(reg.API + "version"):
            raise ValueError("Incomplete or changed registry")
        reg.save(meta, before, True)
    version = json.loads(meta.read_text())
    for d, ids in rows.items():
        listing = reg.manifests(ids, path)
        orig = pd.read_csv(reg.therapy(d) / "protocol_hashes.csv.gz").set_index("trial")
        changed = listing[listing.last_update.ne(listing.trial.map(orig.last_update))]
        if len(changed):
            raise ValueError(
                "Check later registry version for " + ", ".join(changed.trial)
            )
        if not all(entry(nct, which) for nct in ids):
            raise ValueError("Missing module")
        listing["registry_release"] = version["apiVersion"]
        listing["data_timestamp"] = version["dataTimestamp"]
        reg.save(directory(d) / (which + "_hashes.csv"), listing, write)
        print(which, d, len(listing), version["dataTimestamp"], flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("which", choices=["context", "results"])
    a.add_argument("--download", action="store_true")
    a.add_argument("--write", action="store_true")
    p = a.parse_args()
    snapshot(p.which, p.download, p.write)
