"""Restore each generator and compare original and fresh predictions."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from feno_data import FEATURES, HERE, OUTCOMES, people, table
from predict_feno import PROFILE, SPEC_FILE, archive, generated

sys.path.append(str(HERE.parent / "exertional_oxygen"))
from redraw import draws


def replay(cache, write):
    torch.set_num_threads(1)
    d = people(cache)
    f = pd.read_csv(HERE / "forecasts.csv", float_precision="round_trip")
    ex = pd.read_csv(
        HERE / "su_profile_forecasts.csv", float_precision="round_trip"
    ).set_index("method")
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    for variant in spec["variants"]:
        profile = []
        for fold in range(4):
            held = d[d.fold == fold]
            q = np.vstack([held[FEATURES].to_numpy(), PROFILE])
            by_seed = []
            for seed in spec["seeds"]:
                with np.load(archive(fold, variant, seed)) as a:
                    by_seed.append(
                        [generated(a, g, q) for g in draws(a, spec, variant, seed)]
                    )
            old, new = np.mean(by_seed, axis=0)
            method = f"{variant}_3000"
            expected = (
                f[f.method == method]
                .set_index("case")
                .loc[held.index, OUTCOMES + ["prob_joint"]]
            )
            np.testing.assert_allclose(old[:-1], expected, atol=1e-12)
            profile.append(old[-1])
            for i, id_ in enumerate(held.index):
                rows.append(
                    {
                        "case": id_,
                        "variant": variant,
                        "original_probability": old[i, 2],
                        "fresh_probability": new[i, 2],
                        "original_cat": old[i, 1],
                        "fresh_cat": new[i, 1],
                    }
                )
        np.testing.assert_allclose(np.mean(profile, axis=0), ex.loc[method], atol=1e-12)
    table(pd.DataFrame(rows), "redraw.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    replay(a.cache, a.write)
