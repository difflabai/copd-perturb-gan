"""Check the published trial supplement at native resolution and audit pilot digitization."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pymupdf
from PIL import Image
from pilot import GUIDES, recover
from scipy.ndimage import binary_closing, find_objects, label

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "pilot": (
        "PMC5448530.1/PMC5448530.1.pdf",
        "78d5bdceaac0af2f5634ab716f15c71cd60e34cfdf9ddfce439e050839577e81",
    ),
    "supp": (
        "PMC11154754.1/ERJ-00172-2024.Supplement.pdf",
        "813fc32019d1aea76b5ee87177d5afe0f1e809e8524f446430e48764911716e0",
    ),
}


def verify(key, cache):
    path, digest = SOURCES[key]
    if cache:
        raw = (
            cache / (path.split("/")[-1] if key == "pilot" else "supp.pdf")
        ).read_bytes()
    else:
        with urlopen(
            "https://pmc-oa-opendata.s3.amazonaws.com/" + path, timeout=30
        ) as r:
            raw = r.read()
    assert hashlib.sha256(raw).hexdigest() == digest
    with pymupdf.open(stream=raw, filetype="pdf") as doc:
        page = doc[1 if key == "pilot" else 21]
        assert (
            "6MWT at baseline" if key == "pilot" else "S8. X-Y plot"
        ) in page.get_text()
        obj = doc.extract_image(page.get_images()[0][0])
    img = Image.open(io.BytesIO(obj["image"]))
    if key == "pilot":
        g = [(a * 414 / 565, b * 414 / 565) for a, b in GUIDES]
        vals = recover(np.asarray(img.convert("L")), 181, 380, 17, 371, g)
        return vals.tolist()
    rgb = np.asarray(img.convert("RGB")).astype(int)
    assert rgb.shape == (444, 624, 3)
    red, green, blue = rgb.transpose(2, 0, 1)
    classes = {
        "died": (red > 145) & (red - green > 90) & (red - blue > 90),
        "potential": (green > 80) & (green - red > 45) & (green - blue > 45),
    }
    points = {}
    for name, mask in classes.items():
        mask[:25] = False
        mask[365:] = False
        mask[:, :58] = False
        mask[:, 562:] = False
        groups, _ = label(binary_closing(mask, structure=np.ones((3, 3), bool)))
        coords = []
        for i, slice_ in enumerate(find_objects(groups), 1):
            y, x = np.where(groups[slice_] == i)
            if len(x) < 6:
                continue
            x0 = x.mean() + slice_[1].start
            y0 = y.mean() + slice_[0].start
            coords.append(
                [
                    round(float((x0 - 63) / 4.99), 1),
                    round(float(20 + (357 - y0) / 6.52), 1),
                ]
            )
        points[name] = sorted(coords)
    assert len(points["died"]) == 4 and len(points["potential"]) == 5
    return points


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = {key: verify(key, args.cache) for key in SOURCES}
    data = json.dumps(result, sort_keys=True, indent=2) + "\n"
    dest = ROOT / "figure_checks.json"
    if args.write:
        dest.write_text(data)
    else:
        assert dest.read_text() == data
    print(
        "Verified the PDF pilot lines and the separately visible S8 responder and death positions."
    )
