"""Cross-check table extraction, missing-response bounds and distribution scores."""

from itertools import product

import numpy as np
import pandas as pd

from forecast import distributions
from source import HERE


def check_gates():
    donors = pd.read_csv(HERE / "donor_outcomes.csv")
    for r in pd.read_csv(HERE / "gates.csv").itertuples():
        gain = donors[r.endpoint]
        known = gain >= r.min_gain
        selected = donors.baseline_current <= r.cut_uA
        shares = []
        for pattern in product([False, True], repeat=gain.isna().sum()):
            flags = known.copy()
            flags.loc[gain.isna()] = pattern
            if flags.any():
                shares.append((flags & selected).sum() / flags.sum())
        np.testing.assert_allclose(
            [r.min_share, r.max_share], [min(shares), max(shares)], atol=1e-10
        )


def check_readings():
    # Coarse visual readings from the source axes, used as a digitization cross-check.
    external = pd.read_csv(HERE / "external_donors.csv")
    for group, approximate in [
        ("COPD", [6.5, 8.0, 10.5, 26.5, 28.5, 30.5, 56.5]),
        ("nonsmoker", [11.5, 14.0, 21.0, 25.5, 26.5, 29.5, 31.5, 39.0]),
    ]:
        np.testing.assert_allclose(
            np.sort(external.loc[external.group == group, "magnitude"]),
            approximate,
            atol=0.5,
        )
    ends = pd.read_csv(HERE / "transport_endpoints.csv")
    for arm, approximate in [
        ("vehicle", [0.25, 0.39, 1.19]),
        ("ivacaftor", [2.42, 3.16, 3.35]),
    ]:
        np.testing.assert_allclose(
            np.sort(ends.loc[ends.arm == arm, "um_per_s"]), approximate, atol=0.03
        )
    groups = external.groupby("group").magnitude
    target = groups.get_group("COPD").to_numpy()
    controls = groups.get_group("nonsmoker").to_numpy()
    results = pd.read_csv(HERE / "external_baseline_scores.csv").query(
        "healthy_fraction==0.5"
    )
    values = dict(distributions("basal"))
    for row in results.itertuples():
        if row.method == "local_controls":
            v = controls
        else:
            v = values[(row.method, row.setting, row.seed, row.step)]
            if row.calibration == "healthy_ratio":
                v = v * controls.mean() / 16.55
        knots = np.unique(np.concatenate([v, target]))

        predicted_cdf = np.searchsorted(np.sort(v), knots[:-1], side="right") / len(v)
        observed_cdf = np.searchsorted(np.sort(target), knots[:-1], side="right") / len(
            target
        )
        area = np.dot(np.diff(knots), np.abs(predicted_cdf - observed_cdf))
        np.testing.assert_allclose(area, row.wasserstein, atol=1e-8)


if __name__ == "__main__":
    check_gates()
    check_readings()
    print(
        "All response assignments, figure readings and distribution distances verified."
    )
