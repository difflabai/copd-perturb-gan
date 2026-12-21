"""Verify model commitments before loading matched active and add-on trials."""

import argparse
import json
from pathlib import Path

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import comparators_rank as r
    from comparators_panel import D, P, publish, read, stamp
with local_imports():
    import everyday_collect as base
require_local(r, base)

COMMIT = "4821450d9633549bb1400a7122add7089a243004"
DIGEST = "45a3d68814017621cc3e1a15548b69553075987d9fcef87e8835f1ac96e4b4b9"


def gather(cache, download=False, check=False):
    if cache.resolve().is_relative_to(P.parents[3]):
        raise ValueError("Use a separate cache")
    if download and check:
        raise ValueError("Download or verify")
    r.frozen()
    if stamp(P / "lock.json") != DIGEST:
        raise ValueError("Unknown ranking")
    t = read(P / "protocols.csv")
    if not t.trial.is_unique or len(t) != r.prep.COUNT[D][1]:
        raise ValueError("Incomplete register")
    if download:
        base.fetch.collect(set(t.trial), cache, [("outcomes", base.FIELDS)])
    v = json.loads((cache / "version.json").read_text())
    rows = []
    for m in t.itertuples():
        u = base.study(cache, m.trial)
        day = u["protocolSection"]["statusModule"]["lastUpdatePostDateStruct"]["date"]
        if day != m.updated:
            raise ValueError(f"Changed record {m.trial} {day} vs {m.updated}")
        sec = u["resultsSection"]
        rows.append(
            {
                "trial": m.trial,
                "updated": day,
                "data_timestamp": v["dataTimestamp"],
                "registry_release": v["apiVersion"],
                "protocol_sha256": m.protocol_sha256,
                "outcomes_sha256": stamp(cache / "outcomes" / (m.trial + ".json")),
                "results": len(
                    sec.get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
                ),
                "events": len(
                    sec.get("adverseEventsModule", {}).get("eventGroups", [])
                ),
                "registration": COMMIT,
                "lock_sha256": DIGEST,
            }
        )
    publish(P / "reports.csv", pd.DataFrame(rows), check)
    print(D, len(rows), v["dataTimestamp"], flush=True)
    return t


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--download", action="store_true")
    gather(**vars(p.parse_args()))
