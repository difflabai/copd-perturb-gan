"""Rebuild the frozen modeling inputs and separate outcome table from the source measurements."""

import hashlib
import math
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent


def prepare():
    frame = pd.read_csv(ROOT / "bar_coordinates.csv")
    frame["point"] = frame.compound
    for axis, output in [("airway", "proxy"), ("alveolar", "target")]:
        units_per_pixel = (frame[f"{axis}_max"] - frame[f"{axis}_min"]) / (
            frame.axis_bottom - frame.axis_top
        )
        frame[output] = (
            100 * units_per_pixel * (frame[f"{axis}_smoke"] - frame[f"{axis}_treated"])
        )
    frame["eligible"] = frame.alveolar_smoke > frame.alveolar_healthy
    ordered = sorted(
        frame.compound,
        key=lambda name: hashlib.sha256(
            ("difflab-functional/1/" + name).encode()
        ).digest(),
    )
    reserved = set(ordered[: math.ceil(len(ordered) / 3)])
    if reserved != set(frame.loc[frame.role == "reserved", "compound"]):
        raise ValueError("split differs from the frozen intervention list")
    if (
        not frame.point.is_unique
        or frame[["compound", "proxy", "target"]].isna().any().any()
    ):
        raise ValueError("incomplete or duplicated paired measurement")
    columns = ["compound", "point", "proxy", "target"]
    train = frame[frame.role == "development"]
    held = frame[frame.role == "reserved"]
    if set(train.compound) & set(held.compound):
        raise ValueError("a compound crosses the split")
    for filename, table in [
        ("development", train[columns]),
        ("reserved_inputs", held[columns[:3]]),
        ("reserved_outcomes", held[["compound", "point", "target", "eligible"]]),
    ]:
        table.to_csv(ROOT / (filename + ".csv"), index=False, float_format="%.8g")


if __name__ == "__main__":
    prepare()
