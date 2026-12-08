"""Freeze leave-one-person-out predictions using the paired panel's training records."""

import argparse
import hashlib

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from source import HERE, table

STEPS = (750, 1500, 3000)


def forecasts(write, swap=False):
    root = HERE / "swap" if swap else HERE
    prefix = "swap/" if swap else ""
    rows = []
    for record in range(1, 10):
        path = root / f"train_{record}.csv"
        tr = pd.read_csv(path)
        r = pd.read_csv(root / f"input_{record}.csv").iloc[0]
        assert r.record == record and record not in set(tr.record)
        arm = tr[tr.arm == r.arm]
        response = (tr.bcss_change <= -1).astype(float)
        center, scale = tr.sweat_change.mean(), tr.sweat_change.std(ddof=0)
        design = np.column_stack(
            [(tr.sweat_change - center) / scale, (tr.arm == "ivacaftor").astype(float)]
        )
        targets = np.column_stack([response, tr.bcss_change])
        ridge = Ridge(alpha=1).fit(design, targets)
        for offset in [-0.1, 0, 0.1]:
            x = r.sweat_change + offset
            p, m = ridge.predict([[(x - center) / scale, float(r.arm == "ivacaftor")]])[
                0
            ]
            rows.extend(
                [
                    (
                        record,
                        r.arm,
                        offset,
                        "ridge",
                        0,
                        0,
                        np.clip(p, 0, 1),
                        m,
                        np.clip(p, 0, 1),
                    ),
                    (
                        record,
                        r.arm,
                        offset,
                        "arm_frequency",
                        0,
                        0,
                        (arm.bcss_change <= -1).mean(),
                        arm.bcss_change.mean(),
                        (arm.bcss_change <= -1).mean(),
                    ),
                ]
            )
        for setting in ["primary", "challenger"]:
            for seed in [22, 251]:
                with np.load(root / "weights" / f"{record}-{setting}-{seed}.npz") as s:
                    assert (
                        str(s["source_sha256"])
                        == hashlib.sha256(path.read_bytes()).hexdigest()
                        and str(s["arm"]) == r.arm
                    )
                    for step in STEPS:
                        d = s[f"draws_{step}"].astype(float) * s["sd"] + s["mean"]
                        for offset in [-0.1, 0, 0.1]:
                            order = np.argsort(
                                abs(d[:, 0] - r.sweat_change - offset), kind="stable"
                            )
                            y = d[order[: len(d) // 4], 1]
                            rows.append(
                                (
                                    record,
                                    r.arm,
                                    offset,
                                    setting,
                                    seed,
                                    step,
                                    (y <= -1).mean(),
                                    y.mean(),
                                    (y < -0.5).mean(),
                                )
                            )
    names = [
        "record",
        "arm",
        "sweat_offset",
        "method",
        "seed",
        "updates",
        "probability",
        "mean_bcss_change",
        "rounded_probability",
    ]
    f = pd.DataFrame(rows, columns=names)
    table(f, prefix + "seed_forecasts.csv", write)
    mean = f.groupby(
        ["record", "arm", "sweat_offset", "method", "updates"], as_index=False
    )[names[-3:]].mean()
    table(mean, prefix + "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--swap", action="store_true")
    args = p.parse_args()
    forecasts(args.write, args.swap)
