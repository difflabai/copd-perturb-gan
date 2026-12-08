"""Check imported coefficients, distances and the primary conditional readout independently."""

import argparse
from pathlib import Path
import re
import subprocess

import numpy as np
import pandas as pd

from baseline import targets
from source import HERE, UK_BASELINE, csv_file, fetch, values


def pdf_text(path, url, sha):
    fetch(path, url, sha)
    return subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)


def anchor_checks(cache):
    uk = pdf_text(
        cache / "cross_sup.pdf",
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5339569.1/thoraxjnl-2016-208865supp.pdf",
        "fb5abf47fbdaa98edade5fddcd9f0b731b33339f8663c3caa0dcb45d4f7487ed",
    )
    line = next(
        l for l in uk.splitlines() if l.strip().startswith("6MWD (m)") and "335.3" in l
    )
    means = [float(v) for v in re.findall(r"(\d+\.\d+)\s+\(", line)]
    np.testing.assert_allclose(UK_BASELINE, (17 * means[1] + 12 * means[0]) / 29)
    dutch = pdf_text(
        cache / "dutch.pdf",
        "https://cris.maastrichtuniversity.nl/ws/portalfiles/portal/75921560/Schols_2019_CT_derived_muscle_remodelling_after_bronchoscopic.pdf",
        "3833aa8c6aabb4e204a04dbdb292d970fbe7e0c150aceff077c052bf65a6f2a4",
    )
    line = next(l for l in dutch.splitlines() if "6MWD baseline" in l).replace("−", "-")
    assert re.search(r"-0\.3\s+-0\.49 to -0\.17", line)


def verify():
    frame = pd.read_csv(HERE / "forecasts.csv")
    groups = pd.read_csv(HERE / "baselines.csv")
    assert len(list((HERE / "weights").glob("*.npz"))) == 16
    result = []
    for group in groups.itertuples():
        shape = "mean" if group.group == "impact" else "entropy"
        queries, weight = targets(group, shape)
        subset = frame.query(
            "group==@group.group and shape==@shape and method=='gan_conditional' and "
            "source=='elective' and seed=='both' and step==3000 and mass==0.05 and variant=='primary'"
        )
        assert len(subset) == 1
        seed_estimates = []
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"elective-primary-{seed}.npz") as archive:
                pairs = (
                    archive["draws_3000"].astype(float) * archive["sd"]
                    + archive["mean"]
                )
            estimate = []
            for q in queries:
                # Independent full sort, with lower predictor first if equidistant.
                idx = np.lexsort(
                    (np.arange(len(pairs)), pairs[:, 0], abs(pairs[:, 0] - q))
                )[:205]
                y = pairs[idx, 1]
                estimate.append([np.mean(y), np.mean(y >= 26)])
            seed_estimates.append(weight @ estimate)
            xlo, xhi = np.quantile(pairs[:, 0], [0.025, 0.975])
            raw = values("elective")
            result.append(
                dict(
                    group=group.group,
                    seed=seed,
                    baseline_p025=xlo,
                    baseline_p975=xhi,
                    fraction_inside_generated=weight
                    @ ((queries >= xlo) & (queries <= xhi)),
                    fraction_inside_observed=weight
                    @ ((queries >= raw[:, 0].min()) & (queries <= raw[:, 0].max())),
                    generated_change_sd_m=pairs[:, 1].std(),
                    observed_change_sd_m=raw[:, 1].std(),
                )
            )
        np.testing.assert_allclose(
            np.mean(seed_estimates, axis=0),
            subset[["mean_change_m", "probability"]].to_numpy()[0],
            rtol=1e-8,
            atol=1e-9,
        )
    return pd.DataFrame(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    anchor_checks(a.cache)
    csv_file(verify(), "support.csv", a.write)
