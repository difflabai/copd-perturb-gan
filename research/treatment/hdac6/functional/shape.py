"""Check a fixed proportional translation from tubulin engagement to bead speed."""

import argparse
from itertools import product

import numpy as np
import pandas as pd

from points import HERE, save


def ratio(z):
    v, a, b = z
    assert b > v
    return (a - v) / (b - v)


def limits(points, err, omit):
    choices = list(product(range(len(points[0])), repeat=3)) if omit else [(None,) * 3]
    plain = []
    stress = []
    for drop in choices:
        centers = np.array(
            [
                np.delete(x, i).mean() if i is not None else np.mean(x)
                for x, i in zip(points, drop, strict=True)
            ]
        )
        plain.append(ratio(centers))
        for sign in product([-1, 1], repeat=3):
            stress.append(ratio(centers + err * np.array(sign)))
    return min(plain), max(plain), min(stress), max(stress)


def curve(dose, half, h=1.0):
    r = (dose / half) ** h
    return r / (1 + r)


def evaluate(pts, err, half):
    rows = []
    end = max(pts)
    initial = pts[0].mean()
    change = pts[end].mean() - initial
    for dose in sorted(pts):
        if dose in [0, end]:
            continue
        assert dose > half
        x = [pts[v] for v in [0.0, dose, end]]
        obs = ratio([v.mean() for v in x])
        _, _, low, high = limits(x, err, False)
        left, right, lo, hi = limits(x, err, True)
        h = curve(dose, half) / curve(end, half)
        linear = dose / end
        log = np.log1p(dose) / np.log1p(end)
        rows.append(
            {
                "acy_um": dose,
                "tubulin_um": half,
                "multiple": dose / half,
                "observed_mean": pts[dose].mean(),
                "fraction": obs,
                "low": low,
                "high": high,
                "omit_low": left,
                "omit_high": right,
                "adverse_omit_low": lo,
                "adverse_omit_high": hi,
                "below_half": high < 0.5,
                "omit_below_half": hi < 0.5,
                "unit_hill": h,
                "linear": linear,
                "log1p": log,
                "hill_prediction": initial + h * change,
                "linear_prediction": initial + linear * change,
                "log1p_prediction": initial + log * change,
            }
        )
    return pd.DataFrame(rows)


def main(write):
    p = pd.read_csv(HERE / "pixels.csv").query("figure=='6B'")
    cfg = pd.read_csv(HERE / "calibration.csv").query("figure=='6B'").iloc[0]
    assay = pd.read_csv(HERE.parent / "paired_assays.csv")
    pk = assay[(assay.label == "ACY-1083") & (assay.outcome == "BEAS_tubulin")]
    assert pk.relation.item() == "=" and pk.type.item() == "EC50"
    half = pk.nm.item() / 1000
    data = {
        r.acy_um: np.array([r.y1, r.y2, r.y3]) * cfg.slope + cfg.intercept
        for r in p.itertuples()
    }
    err = abs(cfg.slope) * (p.error_px.max() + cfg.max_residual_px)
    table = evaluate(data, err, half)
    save("shape", table, write)
    print(table.T.round(4).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    main(parser.parse_args().write)
