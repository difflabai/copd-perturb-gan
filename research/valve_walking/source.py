"""Recover UK valve rows, binary assessments and displayed 90-day walk changes."""

import argparse
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
UK_URL = "https://njl-admin.nihr.ac.uk/document/download/2003114"
UK_SHA = "336342e0d96fbe9e68d018a55e8826ba249bcb4ccab4660ea1d831f55694e3da"
NUM = r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?"


def checked(path, url, sha):
    if not path.exists():
        with urlopen(url, timeout=50) as r:
            b = r.read()
        assert hashlib.sha256(b).hexdigest() == sha
        path.write_bytes(b)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha


def table(frame, name, write):
    txt = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(txt)
    elif path.read_text() != txt:
        raise ValueError(f"Replay differs for {name}")


def page(path, i):
    return subprocess.check_output(
        ["pdftotext", "-raw", "-f", str(i), "-l", str(i), str(path), "-"], text=True
    ).replace("–", "-")


def rows(pdf, pages):
    text = "\n".join(page(pdf, n) for n in pages)
    text = re.sub(
        r"^(\d+)\s*([bc])\s*\n(?=[LR][UL]L )", r"\1\2 ", text, flags=re.MULTILINE
    )
    return re.findall(
        r"^(\d+)([bc]?) ([LR][UL]L) (No|Yes|NA) (.+)$", text, re.MULTILINE
    )


def curves(pdf):
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / "fig.svg"
        subprocess.run(
            ["pdftocairo", "-f", "38", "-l", "38", "-svg", str(pdf), str(svg)],
            check=True,
        )
        ps = ET.parse(svg).findall(".//{*}path")
    dots = []
    ticks = []
    for p in ps:
        if not p.get("d"):
            continue
        a = np.array(list(map(float, re.findall(NUM, p.get("d"))))).reshape(-1, 2)
        if p.get("transform"):
            t = list(map(float, re.findall(NUM, p.get("transform"))))
            a = a @ np.array([[t[0], t[1]], [t[2], t[3]]]) + t[4:]
        lo, hi = a.min(0), a.max(0)
        x, y = (lo + hi) / 2
        color = p.get("fill", "")
        if 120 < x < 300 and 525 < y < 690:
            if (
                len(a) == 2
                and 134 < lo[0] < 134.2
                and 136.5 < hi[0] < 136.7
                and abs(hi[1] - lo[1]) < 0.03
            ):
                ticks.append(y)
            if (
                (color.startswith(("rgb(39.21", "rgb(0.78")))
                and 1 < (hi - lo).min()
                and (hi - lo).max() < 6
            ):
                dots.append(
                    (
                        "sham" if x > 210 else "valve",
                        "positive" if color.startswith("rgb(0.78") else "other",
                        x,
                        y,
                    )
                )
    out = pd.DataFrame(dots, columns=["arm", "figure_cv", "x", "y"])
    assert out.groupby("arm").size().tolist() == [25, 25] and len(ticks) >= 5
    low, high = max(ticks), min(ticks)
    out["walk_m"] = (low - out.y) * 500 / (low - high) - 300
    out["walk_rounded_m"] = out.walk_m.round().astype(int)
    return out.sort_values(["arm", "y", "x"])


def extract(pdf, write):
    checked(pdf, UK_URL, UK_SHA)
    a = []
    for patient, flag, lobe, cv, data in rows(pdf, [42]):
        values = [np.nan if v == "-" else float(v) for v in data.split()]
        assert len(values) == 6
        a.append((int(patient), lobe, cv, flag == "c", flag == "b", *values))
    frame = pd.DataFrame(
        a,
        columns=[
            "patient",
            "lobe",
            "cv",
            "died",
            "pneumothorax_footnote",
            "atelectasis",
            "fev1_pct",
            "rv_l",
            "walk_m",
            "sgrq_change",
            "endurance_s",
        ],
    )
    assert (
        len(frame) == frame.patient.nunique() == 25 and frame.walk_m.notna().sum() == 23
    )
    table(frame, "patients.csv", write)
    b = []
    for patient, flag, lobe, cv, data in rows(pdf, [43, 44]):
        tokens = data.split()
        assert len(tokens) == 8
        flags = [{"Yes": 1, "No": 0, "-": np.nan}[v] for v in tokens[3:]]
        b.append((int(patient), *flags))
    binary = pd.DataFrame(
        b,
        columns=[
            "patient",
            "fev1_gain",
            "rv_gain",
            "walk_gain",
            "sgrq_gain",
            "endurance_gain",
        ],
    )
    assert set(binary.patient) == set(frame.patient)
    table(binary, "published_flags.csv", write)
    table(curves(pdf), "figure_walk.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.pdf, a.write)
