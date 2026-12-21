"""Which trial results could be outside the published 2024 review?"""

import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import air_reports as air
    from air_reports import HERE, MAIN, OUT, data, describe, prep, publish, read, stamp
require_local(air, data, prep)
FIRST = "2024-01-25"


def batch(cache, trials, fetch):
    get = data.original.get
    cache.mkdir(exist_ok=True, parents=True)
    version = read(air.P / "sources.csv").registry.unique().tolist()
    if len(version) != 1:
        raise ValueError("Wrong snapshot")
    if fetch and get("version")["dataTimestamp"] != version[0]:
        raise ValueError("Registry version changed")
    for i in range(0, len(trials), 8):
        ids = trials[i : i + 8]
        path = cache / (str(i) + ".json.gz")
        if fetch and not path.exists():
            params = {
                "filter.ids": ",".join(ids),
                "fields": "NCTId,LastUpdatePostDate,ResultsFirstPostDate,ResultsFirstSubmitDate",
                "pageSize": 10,
                "format": "json",
            }
            b = json.dumps(
                get("studies?" + urlencode(params)),
                sort_keys=True,
                separators=(",", ":"),
            ).encode()
            path.write_bytes(gzip.compress(b, mtime=0))
            time.sleep(1)
        raw = gzip.decompress(path.read_bytes())
        rows = json.loads(raw)["studies"]
        if sorted(map(data.nct, rows)) != ids:
            raise ValueError("Missing protocol")
        for record in sorted(rows, key=data.nct):
            s = record["protocolSection"]["statusModule"]
            yield {
                "trial": data.nct(record),
                "submitted": s["resultsFirstSubmitDate"],
                "posted": s["resultsFirstPostDateStruct"]["date"],
                "updated": s["lastUpdatePostDateStruct"]["date"],
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
    if fetch and get("version")["dataTimestamp"] != version[0]:
        raise ValueError("Registry version changed")


def timing(x):
    submitted = x.submitted.gt(FIRST)
    posted = x.posted.gt(FIRST)
    small = x.enrolled.le(400)
    if (submitted & ~posted).any() or (x.submitted > x.posted).any():
        raise ValueError("Impossible chronology")
    return x.assign(
        small=small,
        later_posting=posted,
        later_submission=submitted,
        outside=small | posted,
    )


def run(cache, fetch, check):
    p = OUT / "series.csv"
    if (
        stamp(p)
        != json.loads((OUT / "check.json").read_bytes())[str(p.relative_to(HERE))]
    ):
        raise ValueError("Check counts first")
    a = read(p)
    v = a[a.term.eq(MAIN)].copy()
    prot = pd.concat(
        [k.frozen()[0][["trial", "updated", "enrolled"]] for k in (prep.earlier, prep)]
    )
    t = (
        pd.DataFrame(batch(cache, sorted(v.trial), fetch))
        if cache
        else read(OUT / "dates.csv")[
            ["trial", "submitted", "posted", "updated", "sha256"]
        ]
    )
    t = t.merge(prot, on=["trial", "updated"], validate="one_to_one")
    if len(t) != 48:
        raise ValueError("Mismatched protocols")
    v = timing(v.merge(t, on="trial", validate="one_to_one"))
    dates = v[
        [
            "trial",
            "drug",
            "stage",
            "enrolled",
            "submitted",
            "posted",
            "updated",
            "small",
            "later_posting",
            "later_submission",
            "outside",
            "status",
            "sha256",
        ]
    ]
    rows = []
    for key in ["small", "later_posting", "later_submission", "outside"]:
        for yes in (True, False):
            rows.append(dict(subset=key, yes=yes, **describe(v[v[key] == yes])))
    result = pd.DataFrame(rows)
    publish(OUT / "dates.csv", dates, check)
    publish(OUT / "timing.csv", result, check)
    files = [
        OUT / "check.json",
        OUT / "dates.csv",
        OUT / "timing.csv",
        HERE / "air_reports.py",
        HERE / "air_dates.py",
    ]
    publish(
        OUT / "publication.json",
        {str(f.relative_to(HERE)): stamp(f) for f in files},
        check,
    )
    print(
        result[
            [
                "subset",
                "yes",
                "listed",
                "complete",
                "a",
                "n",
                "b",
                "m",
                "estimate",
                "low",
                "high",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", nargs="?", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    if not opts.cache and (not opts.check or opts.fetch):
        parser.error("Pass date cache")
    run(**vars(opts))
