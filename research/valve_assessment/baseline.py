"""Read pretreatment distances and construct distributions consistent with German group summaries."""

import argparse
import re
import subprocess

import numpy as np
import pandas as pd
from lxml import etree
from scipy.optimize import root
from scipy.special import softmax

from source import GERMAN_SHA, HERE, csv_file, fetch
from pathlib import Path

GERMAN_URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11726540.1/PMC11726540.1.xml"
ORIGINAL_URL = "https://ipulm.com/wp-content/uploads/2019/11/IMPACT.pdf"
ORIGINAL_SHA = "4b4dae8b6de3b310a04c9a7caec4b9ea5e776bafad64941d14102f387c73d7ed"


def cells(row):
    return [" ".join("".join(c.itertext()).split()) for c in row]


def registry(cache):
    return etree.fromstring(fetch(cache / "german.xml", GERMAN_URL, GERMAN_SHA))


def groups(cache):
    tree = registry(cache)
    (walk,) = [
        c
        for r in tree.xpath('//table-wrap[@id="TB2"]//tbody/tr')
        if (c := cells(r))[0] == "6MWT m"
    ]
    small, large = ([float(x) for x in walk[j].split("±")] for j in (1, 4))
    p = cache / "impact-original.pdf"
    fetch(p, ORIGINAL_URL, ORIGINAL_SHA)
    text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"], text=True)
    # In this PDF the plus/minus glyph in the baseline characteristics table extracts as 6.
    m = re.search(r"^\s+6MWD, m\s+(\d+) 6 (\d+)\s+(\d+) 6 (\d+)\s+NS\s*$", text, re.M)
    if not m:
        raise ValueError("IMPACT baseline table missing")
    return pd.DataFrame(
        [
            ("very_low", *small, 0, 140),
            ("higher", *large, 141, 450),
            ("impact", int(m[1]), int(m[2]), 150, np.nan),
        ],
        columns=["group", "mean_m", "sd_m", "min_m", "max_m"],
    )


def targets(group, shape):
    mu, sd = group.mean_m, group.sd_m
    if group.group == "impact" or shape == "mean":
        return np.array([mu]), np.ones(1)
    a, b = group.min_m, group.max_m
    if shape == "endpoints":
        w = sd**2 / ((mu - a) * (b - a))
        v = sd**2 / ((b - mu) * (b - a))
        x = np.array([a, mu, b])
        weights = np.array([w, 1 - w - v, v])
    else:
        assert shape == "entropy"
        x = np.arange(a, b + 1)
        z = (x - mu) / sd
        features = np.vstack((z, z * z))

        def moments(theta):
            return features @ softmax(theta @ features) - [0, 1]

        solution = root(moments, [0, -0.5], tol=1e-11)
        if not solution.success:
            raise ValueError(solution.message)
        weights = softmax(solution.x @ features)
    assert np.min(weights) >= 0 and np.isclose(weights.sum(), 1)
    np.testing.assert_allclose(
        [weights @ x, weights @ (x - mu) ** 2], [mu, sd**2], rtol=1e-8
    )
    return x, weights


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(groups(a.cache), "baselines.csv", a.write)
