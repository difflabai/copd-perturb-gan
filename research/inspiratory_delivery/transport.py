"""Post hoc, vary flow composition and relax assumptions about the <55 L/min cutoff."""

import argparse

import numpy as np
import pandas as pd
from fit import values
from forecast import weights
from source import ARMS, HERE, table


def response_bounds(arm, error):
    raw, _ = values(arm)
    bounds = []
    for i in range(4):
        q, y = raw[raw[:, 0] == i, 1:].T
        mass = np.diff(q)
        bounds.append([mass @ (y[:-1] - error >= 80), mass @ (y[1:] + error >= 80)])
    return np.array(bounds)


def transport(write):
    df = pd.read_csv(HERE / "bin_forecasts.csv")
    mixes = []
    for method in ("piecewise", "primary_3000"):
        d = df[(df.method == method) & (df.bin < 4)]
        for measure in ("mean_ml", "response"):
            a = d.pivot(index="bin", columns="arm", values=measure)
            dif = a.revefenacin - a.tiotropium
            mixes.append(
                {
                    "method": method,
                    "metric": measure,
                    "min_same_bin_contrast": dif.min(),
                    "max_same_bin_contrast": dif.max(),
                    "source_mix": weights(0.75)[:4] @ dif,
                }
            )
    table(pd.DataFrame(mixes), "flow_mix.csv", write)
    # For the partial fourth bin, allow any fraction f to be selected.
    # At most 1-f of the bin's successes can be in the excluded part.
    out = []
    for error in (0, 8):
        for fraction in (0, 0.25, 0.5, 0.75, 1):
            lohi = []
            for arm in ARMS:
                bounds = response_bounds(arm, error)
                if fraction > 0:
                    lower, upper = bounds[-1]
                    bounds[-1] = [
                        max(0, (lower + fraction - 1) / fraction),
                        min(1, upper / fraction),
                    ]
                lohi.append(weights(fraction)[:4] @ bounds)
            tio, rev = lohi
            out.append(
                {
                    "knot_error_ml": error,
                    "last_bin_fraction": fraction,
                    "low_response_difference": rev[0] - tio[1],
                    "high_response_difference": rev[1] - tio[0],
                }
            )
    table(pd.DataFrame(out), "cutoff_bounds.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    transport(p.parse_args().write)
