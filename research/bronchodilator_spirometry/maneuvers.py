"""Check a change of spirometric classification against the individual blow records."""

import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

from spirometry import cohort, download, source, table


def maneuvers(cache, wave):
    p = download(cache, f"SPXRAW_{wave}.zip", wave)
    with (
        zipfile.ZipFile(p) as z,
        tempfile.NamedTemporaryFile(suffix=".sas7bdat", dir=cache) as temp,
    ):
        with z.open(f"spxraw_{wave.lower()}.sas7bdat") as file:
            shutil.copyfileobj(file, temp)
        temp.flush()
        f, _ = pyreadstat.read_sas7bdat(
            temp.name,
            usecols=["SEQN", "SPATTYPE", "SPAMANU", "SPAPLAT", "SPAACC", "SPXPTS"],
        )
    assert not f.duplicated(["SEQN", "SPATTYPE", "SPAMANU"]).any()
    assert set(f.SPATTYPE) == {"Pre", "Bron"} and set(f.SPAACC) == {"Y", "N"}
    f = f[f.SPAACC.eq("Y")].copy()
    f["plateau"] = f.SPAPLAT.eq("Y")
    f["trace_seconds"] = f.SPXPTS * 0.01
    return (
        f.groupby(["SEQN", "SPATTYPE"])
        .agg(
            accepted=("SPAMANU", "size"),
            plateau=("plateau", "any"),
            median_trace_s=("trace_seconds", "median"),
        )
        .unstack()
    )


def audit(cache, wave):
    d = cohort(cache, wave, follow=True)
    d = d[d.ab].join(
        source(cache, "SPX", wave, ["SPXNFET", "SPXBFET", "SPXNFEV6", "SPXBFEV6"])
    )
    m = maneuvers(cache, wave)
    m.columns = [a + "_" + b for a, b in m]
    d = d.join(m)
    assert d[["accepted_Pre", "accepted_Bron"]].notna().all().all()
    d["needs_smaller_fvc"] = d.crossed.astype(bool) & (10 * d.SPXBFEV1 < 7 * d.SPXNFVC)
    assert d.loc[d.needs_smaller_fvc, "fvc_change"].lt(0).all()
    d["group"] = np.select(
        [d.needs_smaller_fvc, d.crossed.astype(bool)],
        ["crossed_requires_smaller_fvc", "crossed_without_requiring_smaller_fvc"],
        default="remained_below",
    )
    d["fet_change_s"] = d.SPXBFET - d.SPXNFET
    d["fev6_change_ml"] = d.SPXBFEV6 - d.SPXNFEV6
    d["trace_change_s"] = d.median_trace_s_Bron - d.median_trace_s_Pre
    rows = []
    for label, g in d.groupby("group"):
        rows.append(
            {
                "group": label,
                "people": len(g),
                "fev1_no_increase": g.fev1_change.le(0).sum(),
                "fvc_fell": g.fvc_change.lt(0).sum(),
                "fvc_fell_150ml": g.fvc_change.le(-150).sum(),
                "median_fev1_change_ml": g.fev1_change.median(),
                "median_fvc_change_ml": g.fvc_change.median(),
                "paired_fev6": g.fev6_change_ml.count(),
                "median_fev6_change_ml": g.fev6_change_ml.median(),
                "paired_fet": g.fet_change_s.count(),
                "median_fet_change_s": g.fet_change_s.median(),
                "fet_shorter_1s": g.fet_change_s.le(-1).sum(),
                "accepted_pre_blows": g.accepted_Pre.sum(),
                "accepted_post_blows": g.accepted_Bron.sum(),
                "any_pre_plateau": g.plateau_Pre.sum(),
                "any_post_plateau": g.plateau_Bron.sum(),
                "plateau_both": (g.plateau_Pre & g.plateau_Bron).sum(),
                "median_trace_duration_change_s": g.trace_change_s.median(),
                "median_trace_shorter_1s": g.trace_change_s.le(-1).sum(),
            }
        )
    cols = [
        "group",
        "fev1_change",
        "fvc_change",
        "fev6_change_ml",
        "fet_change_s",
        "trace_change_s",
        "accepted_Pre",
        "accepted_Bron",
        "plateau_Pre",
        "plateau_Bron",
    ]
    return pd.DataFrame(rows), d[cols].reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    results = []
    for wave in ("G", "E", "F"):
        groups, people = audit(a.cache, wave)
        results.append(groups.assign(wave=wave))
        if wave == "G":
            table(groups, "maneuver_groups.csv", a.write)
            table(people, "maneuver_checks.csv", a.write)
    table(pd.concat(results), "maneuver_replication.csv", a.write)
