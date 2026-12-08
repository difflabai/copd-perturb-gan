"""Restore each generator and compare new noise with the frozen forecasts."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from forecast import SPEC_FILE, allocate, archive, generated, inputs
from spirometry import HERE, table

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from redraw import draws


def replay(cache, write):
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    _, _, _, h, x, bases = inputs(cache)
    frozen = pd.read_csv(HERE / "forecasts.csv").set_index("SEQN")
    rows = []
    for v in spec["variants"]:
        samples = []
        for s in spec["seeds"]:
            with np.load(archive(v, s)) as a:
                samples.append(
                    [generated(a, g, x, bases) for g in draws(a, spec, v, s)]
                )
        original, fresh = np.mean(samples, axis=0)
        expected = frozen[frozen.method.eq(v + "_3000")].loc[h.index]
        np.testing.assert_allclose(
            original,
            expected[["prob_cross", "fev1_gain_ml", "fvc_gain_ml", "invalid_mass"]],
            rtol=2e-10,
            atol=1e-10,
        )
        k = len(h) // 3
        w, nw = [allocate(m[:, 0], k) for m in (original, fresh)]
        np.testing.assert_allclose(w, expected.priority_all_90, atol=1e-11)
        rows.append(
            {
                "setting": v,
                "people": len(h),
                "mean_absolute_probability_shift": abs(
                    original[:, 0] - fresh[:, 0]
                ).mean(),
                "mean_absolute_fev1_shift_ml": abs(original[:, 1] - fresh[:, 1]).mean(),
                "mean_absolute_fvc_shift_ml": abs(original[:, 2] - fresh[:, 2]).mean(),
                "places_reassigned": abs(w - nw).sum() / 2,
            }
        )
    table(pd.DataFrame(rows), "fresh_draws.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    replay(a.cache, a.write)
