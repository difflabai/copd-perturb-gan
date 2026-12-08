"""Read the original current markers and 24-hour transport endpoints from the deposited figures."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

from public import document
from source import csv_file


def runs(column, start=0):
    mask, n = ndimage.label(column)
    return [np.flatnonzero(mask == i).mean() + start for i in range(1, n + 1)]


def donor_current(cache):
    with (
        ZipFile(document(cache, "silswal_figures")) as z,
        Image.open(BytesIO(z.read("word/media/image3.tiff"))) as im,
    ):
        dark = np.asarray(im.convert("L")) < 90
    assert dark.shape == (942, 1167)
    ticks = runs(dark[205:731, 172], 205)
    assert len(ticks) == 4 and np.allclose(np.diff(ticks), 165)
    factor = 60 / (ticks[-1] - ticks[0])
    core = ndimage.binary_erosion(dark[220:740, 210:490], np.ones((7, 7)))
    objects, n = ndimage.label(core)
    # Calibrate downward triangles from the isolated highest magnitude marker.
    ty, tx = np.nonzero(dark[233:275, 400:432])
    anchor = 233 + (ty.min() + ty.max()) / 2
    assert len(tx) > 80
    objects_found = []
    for i in range(1, n + 1):
        y, x = np.nonzero(objects == i)
        if 15 < len(x) < 140 and np.ptp(x) < 30 and np.ptp(y) < 35:
            objects_found.append((210 + x.mean(), 220 + y.mean(), len(x)))
    shift = anchor - min(y for _, y, _ in objects_found)
    assert 2 < shift < 6
    rows = []
    for x, y, size in objects_found:
        circle = size > 80
        center = y if circle else y + shift
        rows.append(
            {
                "group": "COPD" if x > 345 else "nonsmoker",
                "marker": "circle" if circle else "triangle",
                "x": x,
                "y": center,
                "magnitude": (ticks[-1] - center) * factor,
            }
        )
    frame = pd.DataFrame(rows).sort_values(["group", "magnitude"])
    assert frame.groupby("group").size().to_dict() == {"COPD": 7, "nonsmoker": 8}
    # The group's printed mean is the top of the outlined bar.
    for x, name in [(274, "nonsmoker"), (416, "COPD")]:
        strip = dark[258:710, x - 38 : x + 38]
        yy = np.flatnonzero(strip.sum(1) > 60) + 258
        assert len(yy) == 5
        assert (
            abs(
                (ticks[-1] - yy.mean()) * factor
                - frame.loc[frame.group == name, "magnitude"].mean()
            )
            < 0.65
        )
    return frame


def transport(cache):
    with Image.open(document(cache, "sloane_fig")) as im:
        dark = np.asarray(im.convert("L")) < 128
    assert dark.shape == (2175, 2359)
    ticks = runs(dark[1630:1997, 243], 1630)
    assert len(ticks) == 5 and np.allclose(np.diff(ticks), 85.5, atol=1)
    rows = []
    for x, arm in [(537, "vehicle"), (911, "ivacaftor")]:
        # The outer edge separates marker clusters that touch in the middle column.
        ends = runs(dark[1670:1980, x], 1670)
        assert len(ends) == 3
        for y in ends:
            rows.append(
                {
                    "arm": arm,
                    "hours": 24,
                    "x": x,
                    "y": y,
                    "um_per_s": (ticks[-1] - y) * 4 / (ticks[-1] - ticks[0]),
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(donor_current(a.cache), "external_donors.csv", a.write)
    csv_file(transport(a.cache), "transport_endpoints.csv", a.write)
