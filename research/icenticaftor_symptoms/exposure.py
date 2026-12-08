"""Relate measured total COPD plasma exposure to the donor assay concentration."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

from registry import SOURCE, measures, observations, results, table

URL = "https://www.novctrd.com/ctrdweb/trialresult/trialresults/pdf?trialResultId=18083"
SHA = "d0910133474be1d6bbe0e16e7836d1f470495ef607622b9ee9e51249293ae70d"
MW = 361.24  # Free base, human icenticaftor ADME study, Drug Metab Dispos (2024).


def fractions(cache):
    path = cache / "binding.pdf"
    data = path.read_bytes() if path.exists() else urlopen(URL, timeout=45).read()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Binding report changed")
    if not path.exists():
        path.write_bytes(data)
    page = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "26", "-l", "26", str(path), "-"], text=True
    )
    line = next(line for line in page.splitlines() if line.strip())
    # First three columns are the healthy matched controls for each impairment group.
    values = [float(x) for x in re.findall(r"(0\.\d+)\s+\(", line)]
    assert len(values) == 6 and all(0 < v < 1 for v in values)
    return min(values[:3]), max(values[:3])


def exposure(cache, write):
    o = measures(results(SOURCE, cache))
    low, high = fractions(cache)
    rows = []
    for i, kind in [(7, "trough"), (8, "Cmax_sparse_or_serial"), (9, "Cmax_serial")]:
        assert o[i]["unitOfMeasure"] == "ng/mL"
        for c in o[i]["classes"]:
            arm = observations(o[i], c).loc[300]
            total = arm.value / MW
            rows.append(
                {
                    "sample": kind,
                    "visit": c["title"],
                    "n": int(arm.n),
                    "mean_ng_ml": arm.value,
                    "sd_ng_ml": arm.spread,
                    "total_uM": total,
                    "estimated_free_low_uM": total * low,
                    "estimated_free_high_uM": total * high,
                    "nominal_assay_uM": 5,
                }
            )
    table(pd.DataFrame(rows), "exposure.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    exposure(a.cache, a.write)
