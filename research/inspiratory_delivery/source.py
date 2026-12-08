"""Extract measured boxplot summaries from Figure 2B, severe COPD subgroup."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
URL = "https://journal.copdfoundation.org/Portals/0/JCOPDF/Files/Volume6-Issue4/JCOPDF-2019-0137-Crater.pdf"
SHA = "ef7dd6f76d1e25e8c1ddbf5d2061c2e28d93421e8bd7a8af002fb8a5c10a8ee9"
ARMS = ("tiotropium", "revefenacin")
COUNTS = {"tiotropium": [11, 17, 14, 14, 14], "revefenacin": [18, 9, 14, 11, 18]}
CENTERS = [(1719, 1785), (1894, 1957), (2064, 2130), (2237, 2302), (2409, 2475)]


def table(frame, name, write):
    path = HERE / name
    data = frame.to_csv(index=False, float_format="%.11g", lineterminator="\n").encode()
    if write:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"Cannot reproduce {name}")


def source_file(cache, name, url, digest):
    def validate(data):
        if name.endswith(".json"):
            data = json.dumps(
                json.loads(data),
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Changed source: {name}")

    cache.mkdir(exist_ok=True, parents=True)
    path = cache / name
    if not path.exists():
        with urlopen(url, timeout=45) as response:
            data = response.read()
        validate(data)
        path.write_bytes(data)
    else:
        validate(path.read_bytes())
    return path


def check_duration(cache):
    pdf = source_file(
        cache,
        "fda.pdf",
        "https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf",
        "ca848b3a73f245dbb7e351b67da653bb2ca64e1072273a80a708b60d61a182ec",
    )
    page = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "29", "-l", "29", str(pdf), "-"], text=True
    )
    lines = [" ".join(line.split()) for line in page.splitlines()]
    assert "Day 29 112.0 82.1 117.6" in lines and "Day 92 95.4 83.6 97.4" in lines


def runs(xs):
    return [g for g in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1) if len(g)]


def extract(cache):
    pdf = source_file(cache, "flow.pdf", URL, SHA)
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "image"
        subprocess.run(
            ["pdfimages", "-f", "7", "-l", "7", "-png", str(pdf), str(prefix)],
            check=True,
        )
        with Image.open(f"{prefix}-001.png") as im:
            assert im.size == (2550, 1860)
            pixels = np.asarray(im).astype(np.int16)
    ticks = runs(np.flatnonzero(pixels[600:1180, 1666].max(1) < 80) + 600)
    y = np.array([g.mean() for g in ticks])
    labels = np.arange(1000, -401, -200)
    slope, intercept = np.polyfit(y, labels, 1)
    assert len(y) == 8 and max(abs(y * slope + intercept - labels)) < 1
    blue = (
        (pixels[:, :, 2] - pixels[:, :, 0] > 65)
        & (pixels[:, :, 0] < 180)
        & (pixels[:, :, 2] > 110)
    )
    out = []
    for bin_id, centers in enumerate(CENTERS):
        for arm, center in zip(ARMS, centers, strict=True):
            counts = blue[630:1185, center - 23 : center + 24].sum(1)
            bars = runs(np.flatnonzero(counts >= 16) + 630)
            unknown = (bin_id, arm) in [(0, "tiotropium"), (1, "revefenacin")]
            probs = [1, 0.75, 0.25, 0] if unknown else [1, 0.75, 0.5, 0.25, 0]
            for p, bar in zip(probs, bars, strict=True):
                # In bin 1 the upper edge and the median touch. Use the upper edge center.
                cy = (
                    bar[:5].mean()
                    if (bin_id, arm, p) == (1, "revefenacin", 0.75)
                    else bar.mean()
                )
                out.append(
                    {
                        "bin": bin_id,
                        "arm": arm,
                        "n": COUNTS[arm][bin_id],
                        "q": p,
                        "pixel_y": cy,
                        "change_ml": cy * slope + intercept,
                    }
                )
    df = pd.DataFrame(out).sort_values(["arm", "bin", "q"])
    assert (
        len(df) == 48
        and df.groupby(["arm", "bin"])
        .change_ml.apply(lambda v: v.is_monotonic_increasing)
        .all()
    )
    return df


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    check_duration(a.cache)
    table(extract(a.cache), "source_knots.csv", a.write)
