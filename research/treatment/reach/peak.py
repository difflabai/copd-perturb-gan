"""Link the complete assay rosters to human parent exposures without reading assay results."""

import argparse
import gzip
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOTS = {
    name: Path(os.environ[var]) / "research/treatment"
    for name, var in [("copd", "LUNG"), ("osteo", "BONE"), ("alz", "NEURON")]
}
PLASMA = ROOTS["alz"] / "plasma"
sys.path.insert(0, str(PLASMA))

# isort: off
from evaluate import outcomes
from forecast import molecule


def save(p, data, write):
    b = data.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode()
    if write:
        p.write_bytes(gzip.compress(b, mtime=0) if p.suffix == ".gz" else b)
    elif (
        gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()
    ) != b:
        raise ValueError("Replay failed " + str(p))


def cohort():
    f = pd.read_csv(HERE.parent / "feedback/membership.csv", keep_default_na=False)
    f = f[["study", "id", "name", "parent", "use"]].rename(
        columns={"id": "key", "use": "previous_test"}
    )
    f["panel"] = "cell"
    frames = [f]
    for d, root in ROOTS.items():
        t = pd.read_csv(root / "mechanisms/panel.csv", keep_default_na=False)
        frames.append(
            t[["key", "name", "parent", "test"]]
            .rename(columns={"test": "previous_test"})
            .assign(study=d, panel="rna")
        )
    x = pd.concat(frames, ignore_index=True)
    x["full"] = x.parent.map(lambda s: molecule(s)[2])
    x["connection"] = x.full.str[:14]
    if (
        x.full.eq("").any()
        or x.duplicated(["study", "panel", "key"]).any()
        or len(x) != 2710
    ):
        raise ValueError("Invalid parent panel")
    return x.drop(columns=["parent"])


def match(q, t):
    cols = [
        "key",
        "name",
        "row",
        "full",
        "total_uM",
        "free_uM",
        "fu",
        "relation",
        "copied",
        "peak_source",
        "ppb_source",
        "usable",
        "duplicate",
        "agrees",
    ]
    ref = t[cols].rename(
        columns={
            "name": "reference",
            "key": "connection",
            "full": "reference_structure",
        }
    )
    joined = q.merge(ref, on="connection", how="left", sort=False)
    joined["same"] = joined.full.eq(joined.reference_structure)
    joined["flag"] = joined.name.str.lower().isin(
        ["leflunomide", "nabumetone"]
    ) | joined.reference.str.lower().isin(["leflunomide", "nabumetone"])
    joined["eligible"] = (
        joined.same & joined.usable.eq(True) & joined.duplicate.eq(False) & ~joined.flag
    )
    joined["status"] = np.select(
        [
            joined.row.isna(),
            joined.duplicate.eq(True),
            ~joined.same,
            joined.flag,
            ~joined.eligible,
        ],
        [
            "no reference",
            "ambiguous connectivity",
            "different full structure",
            "metabolite review",
            "missing or unsuitable peak",
        ],
        default="matched",
    )
    if not joined.eligible.eq(joined.status.eq("matched")).all():
        raise ValueError("Peak decision mismatch")
    return joined


def one_per_entry(joined):
    index = ["panel", "study", "key"]
    link = (
        joined.sort_values(
            index + ["same", "row"], ascending=[True, True, True, False, True]
        )
        .drop_duplicates(index)
        .copy()
    )
    for name, scale in (("unbound", 1.0), ("third", 1 / 3), ("triple", 3.0)):
        link[name] = np.minimum(link.total_uM, link.free_uM * scale).where(
            link.eligible
        )
    link["total"] = link.total_uM.where(link.eligible)
    cols = index + [
        "name",
        "previous_test",
        "full",
        "same",
        "status",
        "unbound",
        "third",
        "triple",
        "total",
    ]
    return link[cols].reset_index(drop=True)


def run(root, write):
    t, counts = outcomes(root)
    pd.testing.assert_frame_equal(counts, pd.read_csv(PLASMA / "clinical.csv"))
    roster = cohort()
    links = match(roster, t)
    out = one_per_entry(links)
    if len(out) != len(roster):
        raise ValueError("Missing entry")
    summary = (
        out.assign(matched=out.unbound.notna())
        .groupby(["panel", "study", "previous_test"])
        .agg(
            parents=("full", "size"),
            full_key=("same", "sum"),
            usable=("matched", "sum"),
        )
        .reset_index()
    )
    print(summary.to_string(index=False))
    save(HERE / "reference.csv.gz", links[links.row.notna()], write)
    save(HERE / "exposures.csv.gz", out, write)
    save(HERE / "matches.csv", summary, write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    run(args.root, args.write)
