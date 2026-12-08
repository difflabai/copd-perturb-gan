"""Extract donor means and reported errors from the original supplemental tables."""

import argparse
import hashlib
import re
import subprocess
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

HERE = Path(__file__).resolve().parent
DRUGS = ("ivacaftor", "GLPG1837", "icenticaftor")
URL = "https://mdpi-res.com/d_attachment/ijms/ijms-27-08803/article_deploy/ijms-27-08803-s001.zip"
ZIP_HASH = "4591c7064d73b555a97d5252937bd1b1ee3c4665615b858c3a7fda699966b8a3"
PDF_HASH = "9e6587b405d07a832e4cd96aa2d78e435a481f595dd99be9d0cb50807b1a8a79"


def table(data, name, write):
    content = data.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"{name} differs from the replay")


def prepare(archive, write):
    if not archive.exists():
        with urlopen(URL, timeout=50) as r:
            blob = r.read()
        if hashlib.sha256(blob).hexdigest() != ZIP_HASH:
            raise ValueError("Unexpected supplement version")
        archive.write_bytes(blob)
    blob = archive.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == ZIP_HASH
    with ZipFile(BytesIO(blob)) as z:
        pdf = z.read("ijms-4418708-supplementary.pdf")
    assert hashlib.sha256(pdf).hexdigest() == PDF_HASH
    raw = subprocess.run(
        ["pdftotext", "-raw", "-", "-"], input=pdf, capture_output=True, check=True
    ).stdout.decode()
    s2 = raw.split("Table S2:", 1)[1].split("*D: Donor", 1)[0]
    assert s2.index("VX-770") < s2.index("G1837") < s2.index("Icenticaftor")
    rows = []
    for donor, values in re.findall(r"^(D\d) (\d[^\n]+)", s2, re.MULTILINE):
        pairs = re.findall(r"(\d+\.\d+) ± (\d+\.\d+)", values)
        assert len(pairs) == 4
        vehicle, vehicle_error = map(float, pairs[0])
        for drug, (current, error) in zip(DRUGS, pairs[1:]):
            rows.append(
                (donor, drug, vehicle, vehicle_error, float(current), float(error))
            )
    frame = pd.DataFrame(
        rows,
        columns=["donor", "drug", "vehicle", "vehicle_sem", "current", "current_sem"],
    )
    assert len(frame) == 12 and frame.groupby("drug").donor.nunique().eq(4).all()
    table(frame, "measured.csv", write)
    s3 = raw.split("Table S3:", 1)[1].split("Supplementary Figure S1", 1)[0]
    people = re.findall(r"(D\d) \w+ (\d+) ([\d.]+) ± ([\d.]+) (Female|Male)", s3)
    donors = pd.DataFrame(
        people,
        columns=["donor", "pack_years", "baseline_current", "baseline_sem", "sex"],
    )
    assert len(donors) == 7 and donors.donor.is_unique
    donors["drug_tested"] = donors.donor.isin(frame.donor)
    table(donors, "donors.csv", write)
    for donor, g in frame.groupby("donor"):
        tr = frame[frame.donor != donor][["donor", "drug", "vehicle", "current"]]
        table(tr, f"train_{donor}.csv", write)
        table(g[["donor", "vehicle"]].drop_duplicates(), f"input_{donor}.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    prepare(a.archive, a.write)
