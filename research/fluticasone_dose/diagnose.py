"""Count allocated dose and outcome categories in the generated draws."""

import argparse
import json
import sys

import numpy as np
import pandas as pd
from trial import DOSES, ENDPOINTS, HERE, save

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import SPEC_FILE


def summarize(write):
    rows = []
    spec = json.loads(SPEC_FILE.read_bytes())
    for endpoint in ENDPOINTS:
        for variant in spec["variants"]:
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"{endpoint}-{variant}-{seed}.npz"
                ) as a:
                    for step in (750, 1500, 3000):
                        raw = a[f"draws_{step}"].astype(float) * a["sd"] + a["mean"]
                        category = np.clip(np.rint(raw[:, 0]), 0, 3)
                        for k, dose in enumerate(DOSES):
                            v = raw[category == k, 1]
                            rows.append(
                                (
                                    endpoint,
                                    variant,
                                    seed,
                                    step,
                                    dose,
                                    len(v),
                                    np.sum(v >= 0.5),
                                )
                            )
    save(
        "generated_counts.csv",
        pd.DataFrame(
            rows,
            columns=["endpoint", "variant", "seed", "step", "dose", "draws", "events"],
        ),
        write,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    summarize(parser.parse_args().write)
