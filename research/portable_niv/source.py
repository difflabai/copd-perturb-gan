"""Read the separate filled trajectory shapes in the original vector figure."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
import pikepdf

HERE = Path(__file__).resolve().parent
FILENAME = "PMC6352193.1.pdf"
SHA256 = "7fdf40e0bbc3d87a0c5823358edc3ce8bd54d1a8d88659b7a981c1a7b53f1047"
URL = f"https://pmc-oa-opendata.s3.amazonaws.com/PMC6352193.1/{FILENAME}"


def article(cache):
    path = cache / FILENAME
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(URL, timeout=45) as response:
            payload = response.read()
        assert hashlib.sha256(payload).hexdigest() == SHA256
        path.write_bytes(payload)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA256
    return path


def extract(path, page, form, x_left, width, axis_bottom, axis_height, limits, count):
    # The left and right ends have round caps. Opposite edges of each thin
    # trajectory give its center. Several individual paths coincide exactly.
    with pikepdf.open(path) as pdf:
        commands = pikepdf.parse_content_stream(pdf.pages[page].Resources.XObject[form])
    ops = [str(command.operator) for command in commands]
    pattern = ["cm", "m", "l", "c", "c", "l", "c", "c", "f"]
    rows = []
    for i, op in enumerate(ops):
        if op != "cm" or ops[i : i + len(pattern)] != pattern:
            continue
        a, b, c, d, x, y = map(float, commands[i].operands)
        dx, dy = map(float, commands[i + 2].operands)
        offset_x, offset_y = map(float, commands[i + 5].operands)
        if abs(x - x_left) > 1 or abs(dx - width) > 1:
            continue
        if not (0.7 < np.hypot(offset_x, offset_y) < 1.3):
            continue
        assert (a, b, c, d) == (1, 0, 0, 1)
        right_opposite_y = float(commands[i + 4].operands[-1])
        positions = np.array([y + offset_y / 2, y + (dy + right_opposite_y) / 2])
        minutes = limits[0] + (positions - axis_bottom) / axis_height * (
            limits[1] - limits[0]
        )
        rounded = np.rint(minutes).astype(int)
        assert np.max(np.abs(minutes - rounded)) < 0.12, minutes
        rows.append((len(rows) + 1, i, *minutes, *rounded, rounded[1] - rounded[0]))
    assert len(rows) == count, (len(rows), count)
    return pd.DataFrame(
        rows,
        columns=["path_id", "command", "raw_plb", "raw_pniv", "plb", "pniv", "gain"],
    )


def training(cache):
    return extract(
        article(cache), 5, "/Im7", 267.96, 89.88, 134.0, 105.18, (10, 60), 13
    )


def train_values(frame):
    array = frame[["plb", "gain"]].to_numpy(dtype=float)
    digest = hashlib.sha256(array.astype("<f8").tobytes(order="C")).hexdigest()
    return array, digest


def table(frame, name, write):
    path = HERE / name
    payload = frame.to_csv(index=False, float_format="%.10f", lineterminator="\n")
    if write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload, path
