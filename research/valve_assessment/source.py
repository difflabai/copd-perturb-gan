"""Source walking pairs from Park et al. and the two distinct UK valve groups."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
UK = HERE.parent / "valve_walking"
SOURCES = ("elective", "all_seven", "one_month", "uk")
KOREA_SHA = "d5a755ff4c796385146e78c7906530933bd97a323644b0c36c898833cb7975ed"
GERMAN_SHA = "1c5b462e4a5af0057a16025a0a3c5edaa7206f16196d4cc39042d6a26effbb8c"
UK_BASELINE = (17 * 342.3 + 12 * 335.3) / 29  # Zoumot et al., supplement Table S1


def fetch(path, url, sha):
    if path.exists():
        data = path.read_bytes()
    else:
        request = Request(
            url, headers={"User-Agent": "DiffLab-Research/1.0", "Accept": "*/*"}
        )
        with urlopen(request, timeout=45) as stream:
            data = stream.read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Unexpected contents of {path.name}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def csv_file(frame, name, write):
    contents = frame.to_csv(
        index=False, float_format="%.10g", lineterminator="\n"
    ).encode()
    path = HERE / name
    if write:
        path.write_bytes(contents)
    elif path.read_bytes() != contents:
        raise ValueError(f"{name} differs from recomputation")


def korea(cache):
    path = cache / "korean.pdf"
    fetch(
        path,
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC4214942.1/PMC4214942.1.pdf",
        KOREA_SHA,
    )
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    lines = re.findall(r"^6MWD \(m\)[ \t]+(.+)$", text, re.M)
    assert len(lines) == 2
    before, after = [np.array([int(v) for v in line.split()[:7]]) for line in lines]
    assert [np.median(before), np.median(after)] == [195, 252]
    return pd.DataFrame(
        dict(
            person=range(1, 8),
            baseline_m=before,
            followup_m=after,
            change_m=after - before,
            elective=[False] + [True] * 6,
            month=[1, 1, 3, 1, 1, 1, 1],
        )
    )


def values(source):
    if source == "uk":
        original = pd.read_csv(UK / "patients.csv").query("cv == 'No'").walk_m.dropna()
        crossover = pd.read_csv(UK / "crossover_walk.csv").walk_m
        assert len(original) == 17 and len(crossover) == 12
        return np.concatenate((original, crossover))[:, None]
    group = pd.read_csv(HERE / "korea.csv")
    if source != "all_seven":
        group = group[group.elective]
    if source == "one_month":
        group = group[group.month == 1]
    assert len(group) == {"elective": 6, "one_month": 5, "all_seven": 7}[source]
    return group[["baseline_m", "change_m"]].to_numpy(float)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(korea(a.cache), "korea.csv", a.write)
