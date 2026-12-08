"""Audit the plot, draw selection, endpoint scale and achieved assay savings."""

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from panel import DONORS, DRUGS, HERE, source, table
from PIL import Image
from scipy.ndimage import find_objects, label


def raster(pdf):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "page"
        subprocess.run(
            [
                "pdftoppm",
                "-r",
                "216",
                "-f",
                "7",
                "-l",
                "7",
                "-singlefile",
                "-png",
                str(pdf),
                str(dest),
            ],
            check=True,
        )
        a = np.asarray(Image.open(dest.with_suffix(".png")), dtype=int)
    assert a.shape == (2373, 1786, 3)
    r, g, b = a.transpose(2, 0, 1)
    marks = []
    for channel in [
        (b - r > 100) & (b - g > 70),
        (r - b > 100) & (r - g > 30) & (g - b > 50),
    ]:
        ys, xs = np.ogrid[: r.shape[0], : r.shape[1]]
        channel &= (1280 < xs) & (xs < 1380) & (295 < ys) & (ys < 542)
        groups = find_objects(label(channel)[0])
        centers = [
            (s[0].start + s[0].stop - 1) / 2 for s in groups if channel[s].sum() > 22
        ]
        assert len(centers) == 5
        marks.append(sorted(centers, reverse=True))
    ticks = [
        (s[0].start + s[0].stop - 1) / 2 + 285
        for s in find_objects(label(a[285:542, 1229].max(1) < 125)[0])
    ]
    assert len(ticks) == 6
    # Visually traced in ascending order of ivacaftor. The lowest blue
    # donor crosses the lines for the second- and third-lowest blue donors.
    ordered = np.column_stack([marks[0], np.array(marks[1])[[2, 0, 1, 3, 4]]])
    values = (ticks[-1] - ordered) * 10 / (ticks[-1] - ticks[0])
    saved = pd.read_csv(HERE / "mucus_pairs.csv")[["ivacaftor", "SK-POT1"]].to_numpy()
    err = np.abs(values - saved).max()
    assert err < 0.05, err
    print(
        f"Independent raster and five traced pairs: maximum difference {err:.3f} µm/s"
    )


def draws(write):
    pred = pd.read_csv(HERE / "predictions.csv")
    selections = pd.read_csv(HERE / "selections.csv")
    cm = pd.read_csv(HERE / "first_measurements.csv").set_index("donor")
    mm = pd.read_csv(HERE / "mucus_first.csv").set_index("donor")
    checks = []
    for d in [*DONORS, *mm.index]:
        current = d in DONORS
        if current:
            tr, _ = source(d)
            inp = cm.loc[d, ["vehicle", "ivacaftor"]].to_numpy()
            names = DRUGS[1:]
        else:
            tr = pd.read_csv(HERE / f"mucus_train_{d}.csv")[
                ["ivacaftor", "SK-POT1"]
            ].to_numpy()
            inp = mm.loc[d, ["ivacaftor"]].to_numpy()
            names = ("SK-POT1",)
        for method in ["primary"] if current else ["primary", "gain_primary"]:
            pool = []
            for seed in [22, 251]:
                with np.load(HERE / "weights" / f"{d}-{method}-{seed}.npz") as f:
                    real = f["draws_3000"].astype(float) * f["sd"] + f["mean"]
                k = len(inp)
                dist = np.linalg.norm(
                    (real[:, :k] - inp) / np.std(tr[:, :k], axis=0), axis=1
                )
                # Select the lowest quartile without sorting every distance.
                ix = np.argpartition(dist, 1023)[:1024]
                chosen = real[ix, k:].copy()
                if method.startswith("gain_"):
                    chosen += inp[-1]
                pool.append(chosen)
                for j, quantity in enumerate(
                    ["vehicle", "ivacaftor"] if current else ["ivacaftor"]
                ):
                    checks.append(
                        (
                            d,
                            method,
                            seed,
                            quantity,
                            inp[j],
                            tr[:, j].min(),
                            tr[:, j].max(),
                            real[:, j].min(),
                            real[:, j].max(),
                            real[ix, j].mean(),
                        )
                    )
            x = np.vstack(pool)
            for j, name in enumerate(names):
                goal = pred[
                    (pred.donor == d)
                    & (pred.method == method)
                    & (pred.view == ("both" if current else "first"))
                    & (pred.seed == "ensemble")
                    & (pred.updates == 3000)
                    & (pred.drug == name)
                ].iloc[0]
                gain = x[:, j] - max(0, inp[-1])
                np.testing.assert_allclose(
                    [goal.predicted_effect, goal.expected_positive_gain, goal.p_gain_1],
                    [x[:, j].mean(), np.clip(gain, 0, None).mean(), (gain >= 1).mean()],
                    rtol=1e-8,
                    atol=1e-9,
                )
            decision = (
                selections[
                    (selections.donor == d)
                    & (selections.method == method)
                    & (selections.view == ("both" if current else "first"))
                    & (selections.seed == "ensemble")
                    & (selections.updates == 3000)
                    & (selections.policy == "conditional")
                    & (selections.threshold == 1)
                ]
                .iloc[0]
                .choice
            )
            gains = np.maximum(0, x - max(0, inp[-1])).mean(axis=0)
            assert decision == (names[gains.argmax()] if gains.max() >= 1 else "stop")
    table(
        pd.DataFrame(
            checks,
            columns=[
                "donor",
                "method",
                "seed",
                "feature",
                "observed",
                "train_min",
                "train_max",
                "generated_min",
                "generated_max",
                "matched_mean",
            ],
        ),
        "support.csv",
        write,
    )
    print(
        "Independent final-ensemble forecasts, event probabilities and second-assay selections verified"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--raster-only", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    raster(args.pdf)
    if not args.raster_only:
        draws(args.write)
