"""Compute independent LINCS directions and rank each candidate without treated basal RNA."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAMES = [z["name"] for z in json.loads((HERE / "panel.json").read_text())]


def export(name, data, write):
    path = HERE / name
    if write:
        opts = {"method": "gzip", "mtime": 0} if path.suffix == ".gz" else None
        data.to_csv(path, index=False, float_format="%.10g", compression=opts)
    else:
        pd.testing.assert_frame_equal(
            data.reset_index(drop=True),
            pd.read_csv(path),
            rtol=1e-7,
            atol=1e-9,
            check_dtype=False,
        )


def normal(s):
    return re.sub("[^0-9a-z]", "", s.lower())


def fetch(folder, direction):
    sources = json.loads((ROOT / "data/sources.json").read_text())
    p = folder / ("L1000_" + direction + ".gmt")
    (item,) = (r for r in sources if r["file"] == p.name)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"]
    refs = {normal(n): n for n in NAMES}
    terms = {}
    with p.open() as fp:
        for r in fp:
            if not r.strip():
                continue
            term, _, *genes = r.rstrip("\r\n").split("\t")
            if term.count("-") < 2:
                continue
            who, desc = term.split("-", 1)
            label, dose = desc.rsplit("-", 1)
            if normal(label) not in refs or dose not in ("10", "10.0"):
                continue
            _batch, line, _hours = who.split()
            assert term not in terms
            terms[term] = (refs[normal(label)], line, {g.upper() for g in genes if g})
    return terms


def unit(x):
    length = np.linalg.norm(x, axis=-1, keepdims=True)
    assert np.all(np.isfinite(x)) and np.all(length > 0)
    return x / length


def derive(folder, genes):
    up, down = (fetch(folder, d) for d in ("up", "down"))
    assert set(up) == set(down) and len(up) == 65
    parts = []
    info = []
    for term, (name, line, inc) in sorted(up.items()):
        n, l, dec = down[term]
        assert n == name and l == line
        v = genes.isin(inc).astype(float) - genes.isin(dec).astype(float)
        assert np.count_nonzero(v) > 0
        parts.append(unit(v))
        info.append(
            {
                "term": term,
                "name": n,
                "line": l,
                "shared_up": (v > 0).sum(),
                "shared_down": (v < 0).sum(),
            }
        )
    info_df = pd.DataFrame(info)
    rows = pd.DataFrame(parts, columns=genes)
    vec = rows.groupby([info_df.name, info_df.line]).mean()
    lung = vec.index.get_level_values(1).isin(["A549", "HCC515"])
    results = {}
    for k, v in [("all", vec), ("lung", vec[lung])]:
        results[k] = v.groupby(level=0).mean().T.add_prefix(k + "_")
    combined = pd.concat(results.values(), axis=1)
    assert set(results["all"]) == {"all_" + n for n in NAMES if n != "apigenin"}
    return info_df, combined.rename_axis(index="gene", columns=None).reset_index()


def independent(profile):
    base = HERE.parent / "current_v17"
    sys.path.insert(0, str(base))
    try:
        from contrast import alternative
    finally:
        sys.path.pop(0)
    d = alternative(HERE)[[profile + "-22", profile + "-251"]]
    a = alternative(base).filter(regex="-(22|251)$")
    assert d.shape[1] == 2 and a.shape[1] == 6
    return {"basal_separate": d.mean(axis=1), "at2_separate": a.mean(axis=1)}


def directions(profile, extra=False):
    d = pd.read_csv(HERE / "directions.csv", index_col="gene")
    a = pd.read_csv(HERE.parent / "current_v17/directions.csv", index_col="gene")
    older = pd.read_csv(HERE.parent / "directions.csv", index_col=0)
    raw = pd.read_csv(ROOT / "results/disease_signatures.csv.gz", index_col="gene")
    subset = d.filter(regex="^" + profile + "-")
    return {
        "basal_direct": subset[profile + "-raw"],
        "basal_empirical": subset[profile + "-empirical"],
        "basal_v17": subset.filter(regex="-(22|251)$").mean(1),
        "at2_direct": raw.primary,
        "at2_adams": raw.adams,
        "at2_empirical": a.filter(regex="-empirical$").mean(1),
        "at2_v17": a.filter(regex="-(22|251)$").mean(1),
        "at2_saved": older.mean(1),
        **(independent(profile) if extra else {}),
    }


def rank_forecast(frame, extra=False):
    rows = []
    for i in range(4):
        p = "pair" + str(i)
        x = frame[[p + "_" + n for n in NAMES]]
        for direction, v in directions(p, extra=extra).items():
            ix = x.index.intersection(v.dropna().index)
            scores = unit(x.loc[ix].values.T) @ unit(-v.loc[ix].values)
            for name, score in zip(NAMES, scores, strict=True):
                rows.append(
                    {
                        "profile": p,
                        "rule": direction,
                        "name": name,
                        "common": len(ix),
                        "cosine": score,
                    }
                )
    raw = pd.DataFrame(rows)
    tab = (
        raw.groupby(["rule", "name"], as_index=False)
        .cosine.agg(["mean", "min", "max"])
        .reset_index()
    )
    tab["rank"] = tab.groupby("rule")["mean"].rank(ascending=False, method="average")
    return tab.sort_values(["rule", "rank", "name"])


def alternatives(prefix, x, write):
    table = rank_forecast(x, extra=True)
    new = table.rule.str.endswith("_separate")
    assert new.sum() == 16
    export(prefix + "priorities.csv", table[~new], False)
    export(prefix + "independent_priorities.csv", table[new], write)
    return table[new]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--long", action="store_true")
    p.add_argument("--separate", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    prefix = "extended/" if args.long else ""
    x = pd.read_csv(HERE / (prefix + "predicted.csv.gz"), index_col="gene")
    info, mat = derive(args.folder, x.index)
    export("lincs.csv", info, args.write and not args.long)
    export("lincs.csv.gz", mat, args.write and not args.long)
    if args.separate:
        table = alternatives(prefix, x, args.write)
    else:
        table = rank_forecast(x)
        export(prefix + "priorities.csv", table, args.write)
    print(info.groupby("name").line.agg(["size", "nunique"]))
    print(mat.columns)
    print(table.query('name=="quercetin" or rank == 1').round(4).to_string(index=False))
