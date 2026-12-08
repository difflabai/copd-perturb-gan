"""Generate forecasts using the three source panels only."""

import argparse
import hashlib

import numpy as np
import pandas as pd

from source import CUTS, HEALTHY, HERE, SOURCES, csv_file, values


def distributions(src):
    raw = values(src)
    y = raw[:, 0]
    yield ("empirical", "source", "observed", 0), y
    yield ("median", "source", "observed", 0), np.array([np.median(y)])
    if src != "basal":
        yield ("no_change", "reference", "fixed", 0), np.zeros(1)
    for setting in ("primary", "challenger"):
        draws = {}
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"{src}-{setting}-{seed}.npz") as a:
                assert a["arm"].item() == src
                assert (
                    a["input_sha256"].item()
                    == hashlib.sha256(
                        np.asarray(raw, dtype="<f8").tobytes()
                    ).hexdigest()
                )
                np.testing.assert_allclose(a["mean"], raw.mean(0))
                np.testing.assert_allclose(a["sd"], raw.std(0))
                for step in (750, 1500, 3000):
                    v = (
                        a[f"draws_{step}"][:, 0].astype(float) * a["sd"][0]
                        + a["mean"][0]
                    )
                    draws[step, seed] = v
                    yield ("particlegan", setting, str(seed), step), v
        for step in (750, 1500, 3000):
            yield (
                ("particlegan", setting, "both", step),
                np.concatenate([draws[step, s] for s in (22, 251)]),
            )


def predictions():
    results = []
    for src in SOURCES:
        for (method, setting, seed, step), v in distributions(src):
            vals = {
                "source": src,
                "method": method,
                "setting": setting,
                "seed": seed,
                "step": step,
                "mean": v.mean(),
                "median": np.median(v),
                "sd": v.std(),
                "min": v.min(),
                "max": v.max(),
            }
            for cut in CUTS:
                vals[f"p_low_{int(cut * 100)}"] = (
                    (v <= cut * HEALTHY).mean() if src == "basal" else np.nan
                )
            results.append(vals)
    return pd.DataFrame(results)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    csv_file(predictions(), "forecasts.csv", p.parse_args().write)
