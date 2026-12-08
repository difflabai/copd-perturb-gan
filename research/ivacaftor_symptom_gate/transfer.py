"""Compare pilot arm-level forecasts with the independent twelve-week randomized trial."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from scipy.stats import t
from source import HERE, table

DIGESTS = {
    "NCT02135432": "961a44292f3702c0b5fe89cdc2ca735d5e4540395f500db21d3958e922af127d",
    "NCT03085485": "df4c3595cde951df7644e7a4de7a57ca6d4dcc73e49fd0ea39c127f622f7ba07",
}


def project(write):
    rows = [
        ("reference", "zero_change", 0, arm, 0.0) for arm in ["ivacaftor", "placebo"]
    ]
    margins = pd.read_csv(HERE / "symptom_panel.csv")
    rows.extend(
        ("reference", "symptom_panel_mean", 0, arm, g.bcss_change.mean())
        for arm, g in margins.groupby("arm")
    )
    for layout in ["published", "swap"]:
        root = HERE if layout == "published" else HERE / "swap"
        paired = pd.read_csv(root / "paired_panel.csv")
        for arm, g in paired.groupby("arm"):
            rows.append((layout, "paired_mean", 0, arm, g.bcss_change.mean()))
            for setting in ["primary", "challenger"]:
                for step in [750, 1500, 3000]:
                    means = []
                    for record in g.record:
                        for seed in [22, 251]:
                            with np.load(
                                root / "weights" / f"{record}-{setting}-{seed}.npz"
                            ) as saved:
                                assert str(saved["arm"]) == arm
                                y = (
                                    saved[f"draws_{step}"][:, 1].astype(float)
                                    * saved["sd"][1]
                                    + saved["mean"][1]
                                )
                                means.append(y.mean())
                    rows.append((layout, setting, step, arm, np.mean(means)))
    table(
        pd.DataFrame(
            rows, columns=["layout", "method", "updates", "arm", "forecast_bcss_change"]
        ),
        "external_forecasts.csv",
        write,
    )


def registered(directory, write):
    rows = []
    for nct, sha in DIGESTS.items():
        path = directory / f"{nct}.json"
        if not path.exists():
            with urlopen(
                f"https://clinicaltrials.gov/api/v2/studies/{nct}", timeout=30
            ) as r:
                content = r.read()
            assert hashlib.sha256(content).hexdigest() == sha
            path.write_bytes(content)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
        trial = json.loads(path.read_bytes())
        for x in trial["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]:
            title = x["title"]
            end = next(
                (
                    s
                    for needle, s in [
                        ("Sweat Analysis", "sweat_change"),
                        ("Sweat Chloride", "sweat_change"),
                        ("Nasal Potential", "nasal_change"),
                        ("MCC)", "mcc"),
                        ("(BCSS)", "bcss_change"),
                    ]
                    if needle in title
                ),
                None,
            )
            if end is None:
                continue
            names = {
                g["id"]: ("placebo" if "placebo" in g["title"].lower() else "ivacaftor")
                for g in x["groups"]
            }
            counts = {g["groupId"]: int(g["value"]) for g in x["denoms"][0]["counts"]}
            for cl in x["classes"]:
                for c in cl["categories"]:
                    for m in c["measurements"]:
                        group = m["groupId"]
                        rows.append(
                            (
                                nct,
                                end,
                                names[group],
                                x["timeFrame"],
                                cl.get("title", ""),
                                counts[group],
                                float(m["value"]),
                                float(m["spread"]),
                                x["dispersionType"],
                                x["unitOfMeasure"],
                            )
                        )
    out = pd.DataFrame(
        rows,
        columns=[
            "trial",
            "endpoint",
            "arm",
            "timeframe",
            "visit",
            "n",
            "mean",
            "spread",
            "spread_type",
            "unit",
        ],
    )
    table(out, "registered.csv", write)
    target = out[
        (out.trial == "NCT03085485") & (out.endpoint == "bcss_change")
    ].set_index("arm")
    delta = target.loc["ivacaftor", "mean"] - target.loc["placebo", "mean"]
    assert target.spread_type.eq("Standard Deviation").all()
    variance = target.spread**2 / target.n
    dof = variance.sum() ** 2 / sum(variance**2 / (target.n - 1))
    margin = t.ppf(0.975, dof) * np.sqrt(variance.sum())
    result = []
    for key, g in pd.read_csv(HERE / "external_forecasts.csv").groupby(
        ["layout", "method", "updates"]
    ):
        preds = g.set_index("arm").forecast_bcss_change
        diff = preds.ivacaftor - preds.placebo
        result.append(
            (
                *key,
                preds.ivacaftor,
                preds.placebo,
                diff,
                delta,
                delta - margin,
                delta + margin,
                diff - delta,
                (preds - target["mean"]).abs().mean(),
            )
        )
    table(
        pd.DataFrame(
            result,
            columns=[
                "layout",
                "method",
                "updates",
                "forecast_ivacaftor",
                "forecast_placebo",
                "forecast_difference",
                "registered_difference",
                "welch_low",
                "welch_high",
                "contrast_error",
                "arm_mean_absolute_error",
            ],
        ),
        "external_scores.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registry-dir", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.registry_dir is None:
        project(a.write)
    else:
        registered(a.registry_dir, a.write)
