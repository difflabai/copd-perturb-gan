"""Read the two linked walking-response diagrams in the original trial figure."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12700254.1/rccm.202501-0170OCf3.jpg"
DIGEST = "d1880682d22e8461c7d88aebf561bf9f1f1048fece3f335746dfd31973a1bf34"
ARMS = ("full", "light")
STATES = ("improved", "stable", "decreased", "missing")
# Ribbon cross-sections (origin category, destination category, x, interior y).
# Category indices follow the nodes from top to bottom at both visits.
PROBES = {
    "full": [
        (0, 0, 1054, 183),
        (0, 1, 1544, 462),
        (1, 0, 1610, 280),
        (1, 1, 1258, 764),
        (1, 2, 1600, 1121),
        (1, 3, 1590, 1420),
        (2, 1, 1086, 1162),
        (2, 2, 1372, 1272),
        (2, 3, 1448, 1432),
        (3, 1, 1038, 1417),
        (3, 2, 1106, 1441),
        (3, 3, 1050, 1528),
    ],
    "light": [
        (0, 0, 3372, 252),
        (0, 1, 3592, 477),
        (0, 2, 3254, 547),
        (1, 0, 3362, 588),
        (1, 1, 3344, 792),
        (1, 2, 3284, 1025),
        (1, 3, 3854, 1473),
        (2, 1, 3264, 1224),
        (2, 2, 3362, 1377),
        (2, 3, 3578, 1511),
        (3, 2, 3458, 1501),
        (3, 3, 3500, 1567),
    ],
}
NODES = {"full": (870, 1770, 76), "light": (3110, 4010, 73)}


def archive(path, data, write):
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Replay differs from {path.name}")


def bands(mask, x):
    column = mask[110:1610, x]
    starts_ends = np.diff(np.r_[False, column, False].astype(int))
    return list(
        zip(np.where(starts_ends == 1)[0] + 110, np.where(starts_ends == -1)[0] + 110)
    )


def node_widths(mask, x):
    # Small JPEG/text fragments can occur at the edges of labels.
    widths = [b - a for a, b in bands(mask, x) if b - a > 50]
    if len(widths) != 4:
        raise ValueError("Expected four nodes per visit")
    return np.array(widths)


def recover(rgb, arm, threshold):
    start, end, population = NODES[arm]
    mask = rgb.min(axis=2) < threshold
    widths = node_widths(mask, start)
    unit = widths.sum() / population
    earlier = np.rint(widths / unit).astype(int)
    later = np.rint(node_widths(mask, end) / unit).astype(int)
    counts = np.zeros((4, 4), dtype=int)
    for i, j, x, y in PROBES[arm]:
        [(a, b)] = [(a, b) for a, b in bands(mask, x) if a <= y < b]
        # Allow about three pixels for the two antialiased outlines.
        width = (b - a - 3) / unit
        count = round(width)
        if abs(count - width) > 0.4 or count < 1:
            raise ValueError(f"Ambiguous ribbon at ({x}, {y})")
        counts[i, j] = count
    # Recover visible, overlapping ribbons from their destination or origin total.
    if arm == "full":
        for i, j in [(3, 0), (0, 2), (0, 3)]:
            counts[i, j] = later[j] - counts[:, j].sum()
    else:
        counts[0, 3] = earlier[0] - counts[0].sum()
    unlinked = earlier - counts.sum(axis=1)
    if (
        earlier.sum() != population
        or counts.min() < 0
        or not np.array_equal(counts.sum(axis=0), later)
        or unlinked.tolist() != ([0, 0, 0, 0] if arm == "full" else [0, 1, 0, 0])
        or later[[0, 2]].tolist() != ([12, 18] if arm == "full" else [14, 21])
    ):
        raise ValueError("Ribbon totals differ from figure nodes or published outcomes")
    return {
        "six_months": earlier.tolist(),
        "twelve_months": later.tolist(),
        "links": counts.tolist(),
        "unlinked": unlinked.tolist(),
    }


def extract(path):
    raw = path.read_bytes() if path else urlopen(URL, timeout=30).read()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected publisher image")
    rgb = np.array(Image.open(io.BytesIO(raw)).convert("RGB"))
    result = {}
    for arm in ARMS:
        result[arm] = recover(rgb, arm, 170)
        for threshold in [145, 190]:
            if recover(rgb, arm, threshold) != result[arm]:
                raise ValueError("Extraction depends on pixel threshold")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    tables = extract(args.figure)
    archive(ROOT / "transitions.json", tables, args.write)
    for held in ARMS:
        training = next(a for a in ARMS if a != held)
        pairs = np.array(tables[training]["links"])[:3, :3]
        archive(
            ROOT / "training" / f"{held}.json",
            {
                "held": held,
                "training": training,
                "states": STATES[:3],
                "total": pairs.sum(axis=1).tolist(),
                "declines": pairs[:, 2].tolist(),
            },
            args.write,
        )
