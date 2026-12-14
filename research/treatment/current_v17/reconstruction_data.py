"""Recreate the fitted coordinates and all eligible gene measurements."""

import sys

import numpy as np

from v17 import HERE

BASE = HERE.parent / "basal"
sys.path.insert(0, str(BASE))
from cohort import spaces, untreated


def setups(folder):
    _, genes, _ = untreated(folder)
    x = genes.T
    for s in spaces(folder):
        assert np.array_equal(s.donor, np.arange(len(x)))
        mask = np.isin(s.donor, s.train)
        xx = x.loc[:, s.genes].values
        z = (xx - xx[mask].mean(0)) @ s.dual
        yield s, x, z, mask, np.arange(len(x))
