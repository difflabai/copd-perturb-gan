"""Score frozen distributions and published cross-study airway measurements."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from lxml import etree
from scipy.stats import wasserstein_distance

from forecast import distributions
from public import document
from source import CUTS, HEALTHY, HERE, csv_file


def baseline():
    cells = pd.read_csv(HERE / "external_donors.csv")
    target = cells.loc[cells.group == "COPD", "magnitude"].to_numpy()
    controls = cells.loc[cells.group == "nonsmoker", "magnitude"].to_numpy()
    scale = controls.mean() / HEALTHY
    estimates = []
    for key, v in distributions("basal"):
        estimates.extend(
            [
                (key, "source_units", v, HEALTHY),
                (key, "healthy_ratio", v * scale, controls.mean()),
            ]
        )
    # Same comparator distribution at each assay's absolute decision boundary.
    for name, anchor in [("source_cutoff", HEALTHY), ("local_cutoff", controls.mean())]:
        estimates.append(
            (("local_controls", "reference", "observed", 0), name, controls, anchor)
        )
    rows = []
    for (method, setting, seed, step), calibration, v, anchor in estimates:
        for cut in CUTS:
            cutoff = anchor * cut
            rows.append(
                {
                    "method": method,
                    "setting": setting,
                    "seed": seed,
                    "step": step,
                    "calibration": calibration,
                    "healthy_fraction": cut,
                    "cutoff": cutoff,
                    "predicted_mean": v.mean(),
                    "target_mean": target.mean(),
                    "mean_error": v.mean() - target.mean(),
                    "wasserstein": wasserstein_distance(v, target),
                    "low_forecast": np.mean(v <= cutoff),
                    "low_donors": np.sum(target <= cutoff),
                    "total_donors": len(target),
                }
            )
    return pd.DataFrame(rows)


def function(cache):
    paper = etree.parse(str(document(cache, "sloane")))
    paragraphs = [" ".join("".join(p.itertext()).split()) for p in paper.xpath("//p")]
    explant = next(
        p for p in paragraphs if "whether the individual was an active smoker" in p
    )
    means = re.search(
        r"active smoker \(([\d.]+)±([\d.]+) µA/cm2\) or non-smoker \(([\d.]+)±([\d.]+) µA/cm2\)",
        explant,
    )
    smoker, _, nonsmoker, _ = map(float, means.groups())
    assert (smoker, nonsmoker) == (6.8, 9.9)
    points = pd.read_csv(HERE / "transport_endpoints.csv").groupby("arm").um_per_s
    treated, vehicle = points.get_group("ivacaftor"), points.get_group("vehicle")
    effect = treated.mean() - vehicle.mean()
    low, high = treated.min() - vehicle.max(), treated.max() - vehicle.min()
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    rows = []
    for row in forecasts[forecasts.source != "basal"].itertuples():
        current = row.source == "drug_current"
        targets = (
            [("smoker_explant", smoker), ("nonsmoker_explant", nonsmoker)]
            if current
            else [("24h_visible_clusters", effect)]
        )
        for target, observed in targets:
            rows.append(
                {
                    "source": row.source,
                    "method": row.method,
                    "setting": row.setting,
                    "seed": row.seed,
                    "step": row.step,
                    "target": target,
                    "prediction": row.mean,
                    "observed": observed,
                    "error": row.mean - observed,
                    "abs_error": abs(row.mean - observed),
                    "reweighting_low": np.nan if current else low,
                    "reweighting_high": np.nan if current else high,
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(baseline(), "external_baseline_scores.csv", a.write)
    csv_file(function(a.cache), "external_function_scores.csv", a.write)
