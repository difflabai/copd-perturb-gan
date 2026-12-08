"""Check marginal figure counts and test every possible single exchange of arm labels."""

import argparse
import hashlib
from collections import Counter
from itertools import product
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import find_objects, label
from source import HERE, table

URL = "https://ars.els-cdn.com/content/image/1-s2.0-S2213260016300479-gr1_lrg.jpg"
SHA = "d282cdf1703190264e87d8997fce72270de4f4cac68b2ceff6b95dd23de97204"


def extract(path, write):
    if not path.exists():
        with urlopen(URL, timeout=30) as r:
            data = r.read()
        assert hashlib.sha256(data).hexdigest() == SHA
        path.write_bytes(data)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    img = np.asarray(Image.open(path).convert("RGB"), dtype=int)
    assert img.shape == (2979, 2127, 3)
    # Tick centers at -40 through +10 in the upper panel, in original raster pixels.
    ticks = [
        (obj[0].start + obj[0].stop - 1) / 2
        for obj in find_objects(label(img[:860, 290].max(axis=1) < 130)[0])
        if obj
    ]
    assert len(ticks) == 6
    slope, intercept = np.polyfit(ticks, [-40, -30, -20, -10, 0, 10], 1)
    points = []
    # Symbols are offset horizontally within treatment; these lines pass through their centers.
    for arm, centers in [
        ("placebo", [723, 763, 803]),
        ("ivacaftor", [1631, 1671, 1711, 1750]),
    ]:
        for x in centers:
            r, g, b = img[:830, x].T
            for obj in find_objects(label((g - r > 40) & (b - r > 40) & (g > 90))[0]):
                if obj and obj[0].stop - obj[0].start > 12:
                    y = (obj[0].start + obj[0].stop - 1) / 2
                    points.append((arm, x, y, round(slope * y + intercept, 1)))
    sweat = pd.DataFrame(
        points, columns=["arm", "marker_x", "marker_y", "sweat_change"]
    )
    table(sweat, "sweat_panel.csv", write)
    observed = pd.read_csv(HERE / "paired_panel.csv")
    symptoms = pd.read_csv(HERE / "symptom_panel.csv")
    checks = []
    fits = []
    pairs = [(0, 0)] + list(
        product(
            observed.loc[observed.arm == "ivacaftor", "record"],
            observed.loc[observed.arm == "placebo", "record"],
        )
    )
    for i, j in pairs:
        d = observed.copy()
        if i:
            d.loc[d.record == i, "arm"] = "placebo"
            d.loc[d.record == j, "arm"] = "ivacaftor"
        err = 0.0
        unmatched = 0
        for arm, g in d.groupby("arm"):
            err = max(
                err,
                max(
                    abs(
                        np.sort(g.sweat_change)
                        - np.sort(sweat.loc[sweat.arm == arm, "sweat_change"])
                    )
                ),
            )
            unmatched += sum(
                (
                    Counter(g.bcss_change)
                    - Counter(symptoms.loc[symptoms.arm == arm, "bcss_change"])
                ).values()
            )
        checks.append((i, j, err, unmatched))
        if err <= 0.35 and unmatched == 0:
            fits.append(d)
    table(
        pd.DataFrame(
            checks,
            columns=[
                "active_record_exchanged",
                "placebo_record_exchanged",
                "max_sweat_mismatch",
                "unmatched_symptom_symbols",
            ],
        ),
        "margin_checks.csv",
        write,
    )
    assert len(fits) == 1
    compatible = fits[0]
    if write:
        (HERE / "swap").mkdir(exist_ok=True)
    table(compatible, "swap/paired_panel.csv", write)
    for r in compatible.itertuples():
        table(
            compatible[compatible.record != r.record],
            f"swap/train_{r.record}.csv",
            write,
        )
        table(
            compatible.loc[
                compatible.record == r.record, ["record", "arm", "sweat_change"]
            ],
            f"swap/input_{r.record}.csv",
            write,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.image, a.write)
