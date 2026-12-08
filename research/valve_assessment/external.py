"""Extract the reserved German registry and IMPACT results, including consistency checks."""

import argparse
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from baseline import cells, registry
from source import csv_file, fetch

IMPACT_URL = "https://pure.rug.nl/ws/portalfiles/portal/177502558/Endobronchial_Valve_Zephyr_Treatment_in_homogeneous_Emphysema_One_year_results_from_the_IMPACT_randomized_clinical_trial.pdf"
IMPACT_SHA = "cead63ab028959da05da2ca7177e5b245fa472ab44b0ee1fe95a8b51b5e6c312"


def wilson(n, k):
    z = norm.ppf(0.975)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return center - half, center + half


def observed(cache):
    r = registry(cache)

    def row(table, label):
        hits = [
            c
            for tr in r.xpath("//table-wrap[@id=$tid]//tr", tid=table)
            if (c := cells(tr))[0] == label
        ]
        if len(hits) != 1:
            raise ValueError((table, label, hits))
        return hits[0][1:]

    def number(s):
        return int(s.split()[0])

    records = []
    safety = []
    paired = []
    for j, group in enumerate(("very_low", "higher")):
        n = int(row("TB4", "Subjects, n")[j])
        k = number(row("TB4", "6MWT m, MCID ≥+26 m")[j])
        pneumo = number(row("TB5", "Pneumothorax")[j])
        lo, hi = wilson(n, k)
        xb, sb = map(float, row("TB2", "6MWT m")[3 * j].split("±"))
        yf, sf = map(float, row("TB2", "6MWT m")[3 * j + 1].split("±"))
        change, sd = map(float, row("TB3", "Δ6MWT m")[2 * j].split("±"))
        gap = yf - xb - change
        # Each displayed mean is rounded to 0.1 m. All three deviations add at most 0.15 m.
        compatible = abs(gap) <= 0.15 + 1e-9
        slope = (sf**2 - sb**2 - sd**2) / (2 * sb**2) if compatible else np.nan
        paired.append(
            dict(
                group=group,
                baseline_m=xb,
                followup_m=yf,
                endpoint_difference_m=yf - xb,
                printed_change_m=change,
                gap_m=gap,
                paired_means_compatible=compatible,
                observed_within_slope=slope,
            )
        )
        records.append(
            dict(
                group=group,
                n=n,
                documented_gains=k,
                mean_change_m=change,
                change_sd_m=sd,
                probability=k / n,
                wilson_lo=lo,
                wilson_hi=hi,
            )
        )
        safety.append(
            dict(
                group=group,
                n=n,
                gains=k,
                pneumothorax=pneumo,
                deaths=number(row("TB5", "Death")[j]),
                exacerbations=number(row("TB5", "AECOPD")[j]),
                sgrq_improved=number(row("TB4", "SGRQ score, MCID ≤−7 points")[j]),
                gain_without_pneumothorax_lower=max(0, k - pneumo),
                gain_without_pneumothorax_upper=min(k, n - pneumo),
            )
        )
    path = cache / "impact.pdf"
    fetch(path, IMPACT_URL, IMPACT_SHA)
    text = subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], text=True
    ).replace("−", "-")
    m = re.search(
        r"^\s*6MWD, m\s+([-\d.]+)±([\d.]+) \((\d+)\)\s+([-\d.]+)±([\d.]+) \((\d+)\)",
        text,
        re.M,
    )
    rates = re.search(r"6MWD responders, MCID ≥ \+26 m\s+([\d.]+)%\s+([\d.]+)%", text)
    if not m or not rates:
        raise ValueError("IMPACT Table 1 could not be read")
    for j, group in enumerate(("impact", "impact_control")):
        delta, sd, n = float(m[3 * j + 1]), float(m[3 * j + 2]), int(m[3 * j + 3])
        published = float(rates[j + 1])
        (k,) = [k for k in range(n + 1) if round(100 * k / n, 1) == published]
        lo, hi = wilson(n, k)
        records.append(
            dict(
                group=group,
                n=n,
                documented_gains=k,
                mean_change_m=delta,
                change_sd_m=sd,
                probability=published / 100,
                wilson_lo=lo,
                wilson_hi=hi,
            )
        )
    return pd.DataFrame(records), pd.DataFrame(safety), pd.DataFrame(paired)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for df, name in zip(
        observed(a.cache), ["external.csv", "safety.csv", "paired_audit.csv"]
    ):
        csv_file(df, name, a.write)
