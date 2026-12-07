"""Read the authors' vector bars and compare two separately rendered versions."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pymupdf
from sources import save

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10133584.1/"
FILES = {
    "article": (
        "PMC10133584.1.pdf",
        "4d4861daa61d8aad002e7c0bcc5f0c9b9b5d270d04b7e7a16415b4a0ee98eaa6",
    ),
    "supplement": (
        "ERJ-02063-2022.Supplement.pdf",
        "1d441ca62aa353efa52157c8b8b1145376d35811a43c7f03a2b79b24f52cfcea",
    ),
}
# Page (zero-based), panel x bounds, zero intercept and vertical PDF units per score point.
# Coordinates are calibrated against the labeled axes. CAT panel order reverses in the supplement.
PANELS = {
    "article": {
        "cat": {
            "valves": (8, 76, 300, 268.55, 2.14),
            "surgery": (8, 339, 555, 262.66, 2.36),
        },
        "dyspnoea": {
            "valves": (7, 76, 300, 383.23, 17.8),
            "surgery": (7, 339, 555, 387.04, 26.8),
        },
    },
    "supplement": {
        "cat": {
            "valves": (15, 320, 535, 508.92, 2.771),
            "surgery": (15, 75, 305, 500.76, 3.06),
        },
        "dyspnoea": {
            "valves": (13, 90, 305, 510, 17.85),
            "surgery": (13, 330, 535, 514.44, 26.76),
        },
    },
}


def decode(doc, panel, tol):
    page, left, right, zero, step = panel
    bars = []
    for shape in doc[page].get_drawings():
        fill = shape["fill"]
        if not fill or min(fill) > 0.5:
            continue
        for item in shape["items"]:
            if item[0] != "re":
                continue
            r = item[1]
            if not (left < r.x0 < right and 0 < r.width < 4 and r.height > 0.4):
                continue
            if min(abs(r.y0 - zero), abs(r.y1 - zero)) > 0.5:
                continue
            y = r.y1 if abs(r.y0 - zero) < abs(r.y1 - zero) else r.y0
            raw = (zero - y) / step
            delta = round(raw)
            if abs(raw - delta) > tol or delta == 0:
                raise ValueError(f"Ambiguous integer bar {raw}")
            bars.append((r.x0, delta, fill[0] > 0.6 and fill[1] < 0.4))
    bars.sort()
    x = np.array([v[0] for v in bars])
    # Use adjacent bars to recover the regular grid, including zero-height interior bars.
    pitch = (x[-1] - x[0]) / round((x[-1] - x[0]) / np.median(np.diff(x)))
    loc = np.rint((x - x[0]) / pitch).astype(int)
    if np.max(abs((x - x[0]) / pitch - loc)) > 0.23 or not np.all(np.diff(loc) > 0):
        raise ValueError("Irregular spacing")
    delta = np.zeros(loc[-1] + 1, dtype=int)
    delta[loc] = [v for _, v, _ in bars]
    if np.any(np.diff(delta) < 0):
        raise ValueError("Waterfall order mismatch")
    return {"changes": delta.tolist(), "marked": sorted(v for _, v, red in bars if red)}


def reconstruct(folder=None):
    versions = {}
    for version, (name, expected) in FILES.items():
        blob = (
            (folder / name).read_bytes()
            if folder
            else urlopen(URL + name, timeout=40).read()
        )
        if hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError(f"Figure version changed at {name}")
        with pymupdf.open(stream=blob, filetype="pdf") as doc:
            versions[version] = {
                endpoint: {
                    arm: decode(doc, panel, 0.4 if version == "article" else 0.06)
                    for arm, panel in arms.items()
                }
                for endpoint, arms in PANELS[version].items()
            }
    if versions["article"] != versions["supplement"]:
        raise ValueError("Article and supplement disagree")
    return versions["supplement"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save("celeb_bars.json", reconstruct(a.folder), a.write)
