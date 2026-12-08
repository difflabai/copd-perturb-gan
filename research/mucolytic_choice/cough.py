"""Explore day-15 cough resolution and compare patients starting at the same score."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from evaluate import adjusted_difference, risk_diff
from scipy.stats import t
from source import patients, save


def sensitivity(cache, write):
    d = patients(cache, "scoring")
    d["cough0"] = (d.day0 + d.night0) / 2
    d["clear"] = d.complete & d.day15.eq(0) & d.night15.eq(0)
    d["no_day"] = d.complete & d.day15.eq(0)
    d["no_night"] = d.complete & d.night15.eq(0)
    rows = []
    for label, frame in [
        ("randomized", d),
        ("development", d.loc[d.id.le("P26")]),
        ("held", d.loc[d.id.gt("P26")]),
        ("ever_smoked", d.loc[d.smoking.ne("Never smoke")]),
    ]:
        for name in ["clear", "no_day", "no_night"]:
            a, n = (
                frame.loc[frame.arm.eq(arm), name].to_numpy(int)
                for arm in ["AMB", "NAC"]
            )
            rd, lo, hi = risk_diff(a, n)
            rows.append(
                {
                    "cohort": label,
                    "endpoint": name,
                    "AMB_yes": a.sum(),
                    "AMB_total": len(a),
                    "NAC_yes": n.sum(),
                    "NAC_total": len(n),
                    "AMB_minus_NAC": rd,
                    "lo": lo,
                    "hi": hi,
                }
            )
    save(pd.DataFrame(rows), "resolution.csv", write)
    meds = d.medications.fillna("").str.upper()
    assert meds.ne("").all()
    d["triple"] = (
        meds.str.contains("LABA") & meds.str.contains("LAMA") & meds.str.contains("ICS")
    )
    d["antibiotic"] = meds.str.contains("ANTIBIOTIC")
    exposure = []
    for arm, group in d.groupby("arm"):
        taken = 42 - pd.to_numeric(group.remaining, errors="coerce")
        exposure.append(
            {
                "arm": arm,
                "assigned": len(group),
                "documented_adherent": group.adherence.eq("Adherent").sum(),
                "assessed": taken.count(),
                "median_tablets_taken": taken.median(),
                "min_tablets_taken": taken.min(),
                "max_tablets_taken": taken.max(),
                "all_42_tablets": taken.eq(42).sum(),
                "triple_inhaler_classes": group.triple.sum(),
                "antibiotic": group.antibiotic.sum(),
                "oral_corticosteroid": group.medications.str.contains(
                    "oral corticosteroid", case=False
                ).sum(),
            }
        )
    save(pd.DataFrame(exposure), "exposure.csv", write)
    sensitivity_rows = []
    for name, frame in [
        ("all", d),
        ("triple", d.loc[d.triple]),
        ("other", d.loc[~d.triple]),
    ]:
        g = frame.loc[frame.complete].copy()
        design = [np.ones(len(g)), g.arm.eq("AMB"), g.cough0]
        if name == "all":
            design.extend([g.triple, g.antibiotic])
        estimate, lo, hi = adjusted_difference(g.cough_gain.to_numpy(), design)
        a, n = (frame.loc[frame.arm.eq(arm)] for arm in ["AMB", "NAC"])
        sensitivity_rows.append(
            {
                "cohort": name,
                "AMB_n": len(a),
                "NAC_n": len(n),
                "AMB_clear": int(a.clear.sum()),
                "NAC_clear": int(n.clear.sum()),
                "complete": len(g),
                "adjusted_AMB_minus_NAC_cough_gain": estimate,
                "lo": lo,
                "hi": hi,
            }
        )
    save(pd.DataFrame(sensitivity_rows), "concurrent_therapy.csv", write)
    groups = []
    for score, g in d.loc[d.complete].groupby("cough0"):
        a, n = (g.loc[g.arm.eq(arm), "cough_gain"] for arm in ["AMB", "NAC"])
        groups.append(
            {
                "cough0": score,
                "AMB_n": len(a),
                "NAC_n": len(n),
                "AMB_gain": a.mean(),
                "NAC_gain": n.mean(),
                "AMB_variance": a.var(),
                "NAC_variance": n.var(),
            }
        )
    strata = pd.DataFrame(groups)
    save(strata, "cough_strata.csv", write)
    s = strata.loc[(strata.AMB_n >= 2) & (strata.NAC_n >= 2)].copy()
    weights = (s.AMB_n + s.NAC_n) / (s.AMB_n + s.NAC_n).sum()
    effect = weights @ (s.AMB_gain - s.NAC_gain)
    va = weights**2 * s.AMB_variance / s.AMB_n
    vn = weights**2 * s.NAC_variance / s.NAC_n
    var = va.sum() + vn.sum()
    df = var**2 / ((va**2 / (s.AMB_n - 1)).sum() + (vn**2 / (s.NAC_n - 1)).sum())
    margin = t.ppf(0.975, df) * np.sqrt(var)
    save(
        pd.DataFrame(
            [
                {
                    "completers": int((s.AMB_n + s.NAC_n).sum()),
                    "strata": len(s),
                    "AMB_minus_NAC_cough_gain": effect,
                    "lo": effect - margin,
                    "hi": effect + margin,
                }
            ]
        ),
        "same_baseline.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    sensitivity(a.cache, a.write)
