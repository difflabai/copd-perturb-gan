"""Recover plotted coordinates from the trial's peer-reviewed vector appendix."""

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
URL = "https://ars.els-cdn.com/content/image/1-s2.0-S2213260016300479-mmc1.pdf"
DIGEST = "668b6afd26e9bc24f3951eb15c474e850fd5514e6c73ee83eedb1602a19a4e72"


def table(frame, name, write):
    data = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(data)
    elif path.read_text() != data:
        raise ValueError(f"Replay differs for {name}")


def numbers(s):
    return np.array(
        [float(n) for n in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)]
    )


def extract(path, write):
    if not path.exists():
        with urlopen(URL, timeout=30) as response:
            data = response.read()
        assert hashlib.sha256(data).hexdigest() == DIGEST
        path.write_bytes(data)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST
    with tempfile.TemporaryDirectory() as temp:
        for page in [3, 4]:
            svg = Path(temp) / "page.svg"
            subprocess.run(
                [
                    "pdftocairo",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    "-svg",
                    str(path),
                    str(svg),
                ],
                check=True,
            )
            rows = []
            for p in ET.parse(svg).iter("{http://www.w3.org/2000/svg}path"):
                fill = p.get("fill", "")
                if fill.startswith("rgb(23.9"):
                    arm = "ivacaftor"
                elif fill.startswith("rgb(83.5"):
                    arm = "placebo"
                else:
                    continue
                coords = numbers(p.attrib["d"]).reshape(-1, 2)
                if "transform" in p.attrib:
                    a, b, c, d, x, y = numbers(p.attrib["transform"])
                    coords = coords @ np.array([[a, b], [c, d]]) + [x, y]
                x, y = (coords.min(axis=0) + coords.max(axis=0)) / 2
                # Calibration in SVG points from labeled ticks. Y increases downward.
                zero_y, unit_y = (
                    (385.230, (541.017 - 229.443) / 20)
                    if page == 4
                    else (407.368, (594.447 - 220.287) / 20)
                )
                symptom = (zero_y - y) / unit_y
                assert abs(symptom - round(symptom)) < 0.12
                sweat = round((x - 481.988) / ((575.460 - 108.099) / 50), 1)
                rows.append((arm, sweat, round(symptom)))
            df = (
                pd.DataFrame(rows, columns=["arm", "sweat_change", "bcss_change"])
                .sort_values(["arm", "sweat_change", "bcss_change"])
                .reset_index(drop=True)
            )
            if page == 3:
                assert df.groupby("arm").size().tolist() == [7, 4]
                table(
                    df[["arm", "bcss_change"]].sort_values(["arm", "bcss_change"]),
                    "symptom_panel.csv",
                    write,
                )
                continue
            assert df.groupby("arm").size().tolist() == [6, 3]
            df.insert(0, "record", np.arange(1, len(df) + 1))
            table(df, "paired_panel.csv", write)
            for r in df.itertuples():
                table(df[df.record != r.record], f"train_{r.record}.csv", write)
                table(
                    df.loc[df.record == r.record, ["record", "arm", "sweat_change"]],
                    f"input_{r.record}.csv",
                    write,
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.pdf, a.write)
