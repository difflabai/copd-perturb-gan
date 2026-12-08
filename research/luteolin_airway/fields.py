"""Read the published micrographs at native resolution and extract local texture."""

import hashlib
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from PIL import Image
from scipy.ndimage import laplace, uniform_filter

HERE = Path(__file__).resolve().parent
BASE = "https://mdpi-res.com/d_attachment/ijms/ijms-25-11999/article_deploy/html/images/ijms-25-11999-g"
HASHES = {
    1: "3a7703a5997475d37f86af23d0a0e2964fa7c708017950e40d6541132169f6ae",
    2: "38d59df72a865dfbd1f3eaf659f847e08abf7b2d13aaddda1e488a1674452ad5",
    3: "6a9109281ed089c339cabae142cf48e7d77fcd2109dd638f276c8708ff2fc734",
    4: "642f1353b9793dadb36f2d305c5ce292772e26c2abbe617ba0960555019a3602",
    5: "f7c8b60dcc606e988471bdb9f7f450f87cacd0f49eb33221d93decc812073e7b",
}
# The publisher also serves lossless re-encodings of the original figures.
# Match decoded RGB pixels before accepting a download or an existing cache.
RGB_HASHES = {
    1: "53745f1aa4b8cde6c866db09d0c7202ff7fe85070bd5206d6793fadf6efd1a1f",
    2: "b986d0fee0f9e8f890b4b78940b866a3ffc7beab35a3a29309e5768070576fe1",
    3: "7caafef0d9ab09759b8449ff8f64f9d4bc2f2ef8ec32fbed79779731bce50007",
    4: "e0e0d3db66dd0b6824cc236718af8386168eb4771e07a38266a2d809166dc6aa",
    5: "9cd545134538c2afd75324b5390c8e7385eeb4219c0ec91bc185b31bd2048bdf",
}
HOURS = (0, 3, 6, 24)
CONDITIONS = ("vehicle", "luteolin")
STARTS = {"vehicle": (218, 896, 1573, 2255), "luteolin": (219, 896, 1573, 2253)}
STEP = 4


def source(cache, number):
    path = cache / f"fig{number}.png"
    if path.exists():
        body = path.read_bytes()
    else:
        cache.mkdir(parents=True, exist_ok=True)
        response = requests.get(BASE + f"{number:03}.png?download=1", timeout=40)
        response.raise_for_status()
        body = response.content
    with Image.open(BytesIO(body)) as image:
        rgb = np.asarray(image.convert("RGB"))
    if hashlib.sha256(rgb.tobytes()).hexdigest() != RGB_HASHES[number]:
        raise ValueError(f"Unexpected pixels in figure {number}")
    if not path.exists():
        path.write_bytes(body)
    return rgb


def field(image, condition, hour):
    # Identical 648 x 288 ROI, 8 px from the sides and 20 px below the top.
    # The lower 67 px or more, including the printed scale bars, are excluded.
    x = STARTS[condition][HOURS.index(hour)] + 8
    y = (972 if condition == "vehicle" else 1365) + 20
    return image[y : y + 288, x : x + 648]


def features(rgb):
    gray = rgb.astype(float) @ np.array([0.299, 0.587, 0.114])
    # Log brightness attenuates gradients caused by uneven illumination.
    gray = np.log1p(gray)
    rough = np.abs(laplace(gray))
    out = []
    for window in (7, 15):
        mean = uniform_filter(gray, window)
        variance = np.maximum(0, uniform_filter(gray**2, window) - mean**2)
        out.extend(
            (
                np.log1p(100 * np.sqrt(variance)),
                np.log1p(100 * uniform_filter(rough, window)),
            )
        )
    return np.stack(out, axis=-1)


def training(image):
    base, closed = [features(field(image, "vehicle", h))[8::16, 8::16] for h in (0, 24)]
    centers = np.arange(8, 648, 16)
    gap = base[:, (centers > 0.4 * 648) & (centers < 0.6 * 648)].reshape(-1, 4)
    side = base[:, (centers < 0.1 * 648) | (centers > 0.9 * 648)].reshape(-1, 4)
    full = closed.reshape(-1, 4)
    half = min(len(gap) // 2, len(side), len(full))
    rng = np.random.default_rng(425)

    def take(a, n):
        return a[np.sort(rng.choice(len(a), n, replace=False))]

    data = {
        "open": take(gap, 2 * half),
        "covered": np.concatenate([take(side, half), take(full, half)]),
    }
    assert all(
        np.isfinite(x).all() and (x.std(axis=0) > 0).all() for x in data.values()
    )
    return data


def digest(name, raw):
    return hashlib.sha256(
        HASHES[2].encode() + name.encode() + raw.astype("<f8").tobytes()
    ).hexdigest()


def table(name, frame, write):
    s = pd.DataFrame(frame).to_csv(
        index=False, float_format="%.12g", lineterminator="\n"
    )
    path = HERE / name
    if write:
        path.write_text(s)
    elif s != path.read_text():
        raise AssertionError(name)
