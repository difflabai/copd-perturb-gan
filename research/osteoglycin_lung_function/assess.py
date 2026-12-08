"""Evaluate frozen forecasts against spirometry, gas transfer and regional structure."""

import argparse
import hashlib
import itertools
from pathlib import Path

import numpy as np
import pandas as pd
from inputs import HERE, extract, save_csv
from scipy.stats import rankdata, spearmanr

PHENOTYPES = {
    "%predicted fev1 (post-bd)": "fev1_post",
    "%predicted fev1 (pre-bd)": "fev1_pre",
    "%predicted dlco": "dlco",
    "%emphysema (f-950)": "ct",
}
EXPOSURE = ["1-Current", "2-Ever (>100)"]


def partial_ranks(x, y, adjust):
    design = np.column_stack([np.ones(len(x)), adjust])
    xy = np.column_stack([rankdata(x), rankdata(y)])
    resid = xy - design @ np.linalg.lstsq(design, xy, rcond=None)[0]
    return np.corrcoef(resid.T)[0, 1]


def external(cache):
    seen = set()
    pieces = []
    for p in ("GPL14550", "GPL6480"):
        samples = extract(p, cache)
        samples["donor"] = samples.title.str.extract(r"^(LT[0-9]{6})", expand=False)
        assert samples.donor.notna().all()
        overlap = set(samples.donor) & seen
        seen.update(samples.donor)
        data = (
            samples.loc[
                ~samples.donor.isin(overlap)
                & samples["disease state"].eq("Chronic Obstructive Lung Disease")
                & samples["smoker?"].isin(EXPOSURE)
            ]
            .copy()
            .rename(columns=PHENOTYPES)
        )
        print(
            p,
            "cross-platform donor labels removed",
            len(overlap),
            "eligible specimens",
            len(data),
        )
        numeric = ["ogn", "age", *PHENOTYPES.values()]
        for k in numeric:
            data[k] = pd.to_numeric(data[k], errors="coerce")
        for k in ["sex", "smoker?", "gold stage"]:
            assert data.groupby("donor")[k].nunique().max() <= 1
        donor = data.groupby("donor").agg(
            {
                **dict.fromkeys(numeric, "mean"),
                **dict.fromkeys(["sex", "smoker?", "gold stage", "platform"], "first"),
                "gsm": lambda x: "|".join(sorted(x)),
            }
        )
        ordering = sorted(
            donor.index, key=lambda d: hashlib.sha256(d.encode()).hexdigest()
        )
        donor["calibration"] = donor.index.isin(ordering[::3])
        thresholds = donor.loc[donor.calibration, "ogn"].quantile([0.25, 0.5, 0.75])
        donor["quartile"] = np.digitize(donor.ogn, thresholds)
        pieces.append(donor.reset_index())
    return pd.concat(pieces, ignore_index=True)


def predictions(donors):
    locked = pd.read_csv(HERE / "forecasts.csv").set_index("quartile")
    rows = []
    for platform, group in donors.groupby("platform"):
        for endpoint in ("fev1_post", "fev1_pre"):
            data = group.dropna(subset=[endpoint])
            cal = data.loc[data.calibration]
            target = data.loc[~data.calibration]
            assert len(cal) > 3 and len(target) > 3
            for method in locked:
                cal_pred = cal.quartile.map(locked[method])
                raw = target.quartile.map(locked[method])
                offset = (cal[endpoint] - cal_pred).mean()
                for kind, pred in (("raw", raw), ("calibrated", raw + offset)):
                    rows.extend(
                        (platform, d, endpoint, y, kind, method, v)
                        for d, y, v in zip(target.donor, target[endpoint], pred)
                    )
            slope, intercept = np.polyfit(cal.quartile, cal[endpoint], 1)
            for method, pred in (
                ("calibration_mean", np.repeat(cal[endpoint].mean(), len(target))),
                ("calibration_line", intercept + slope * target.quartile),
            ):
                rows.extend(
                    (platform, d, endpoint, y, "calibrated", method, v)
                    for d, y, v in zip(target.donor, target[endpoint], pred)
                )
    return pd.DataFrame(
        rows,
        columns=[
            "platform",
            "donor",
            "endpoint",
            "observed",
            "setting",
            "method",
            "predicted",
        ],
    )


def scores(pred):
    scores = pred.assign(error=(pred.predicted - pred.observed).abs())
    by = ["endpoint", "setting", "method", "platform"]
    both = pd.concat([scores, scores.assign(platform="pooled")])
    return (
        both.groupby(by).agg(n=("donor", "size"), mae=("error", "mean")).reset_index()
    )


def paired_interval(pred):
    post = pred.loc[
        (pred.endpoint == "fev1_post") & (pred.setting == "calibrated")
    ].copy()
    post["error"] = (post.observed - post.predicted).abs()
    # The challenger is a second model specification, not a data-based baseline.
    baseline = (
        post[~post.method.isin(["primary", "challenger"])]
        .groupby("method")
        .error.mean()
        .idxmin()
    )
    pairs = post.pivot(index=["platform", "donor"], columns="method", values="error")
    diff = pairs.primary - pairs[baseline]
    rng = np.random.default_rng(87912)
    boot = np.zeros(10000)
    for _, g in diff.groupby(level="platform"):
        boot += rng.choice(g.values, size=(len(boot), len(g)), replace=True).sum(axis=1)
    lo, hi = np.quantile(boot / len(diff), [0.025, 0.975])
    return pd.DataFrame(
        [
            {
                "comparator": baseline,
                "n": len(diff),
                "mae_difference": diff.mean(),
                "lower": lo,
                "upper": hi,
            }
        ]
    )


def associations(donors):
    rows = []
    for platform, group in donors.loc[~donors.calibration].groupby("platform"):
        for k in PHENOTYPES.values():
            t = group.dropna(subset=[k, "ogn"])
            rho = spearmanr(t.ogn, t[k]).statistic
            adjust = t.dropna(subset=["age", "sex"])
            male = adjust.sex.str.lower().map({"1-male": 1, "2-female": 0})
            assert male.notna().all()
            adj = partial_ranks(
                adjust.ogn, adjust[k], np.column_stack([rankdata(adjust.age), male])
            )
            rows.append((platform, k, len(t), rho, len(adjust), adj))
    return pd.DataFrame(
        rows,
        columns=[
            "platform",
            "outcome",
            "n",
            "spearman",
            "n_adjusted",
            "age_sex_partial_rho",
        ],
    )


def regional(cache):
    d = extract("GPL5175", cache).rename(
        columns={"patient": "donor", "copd status": "copd", "pack years": "packyears"}
    )
    for k in ("lm", "slice", "copd"):
        d[k] = pd.to_numeric(d[k], errors="raise")
    assert not d.duplicated(["donor", "slice"]).any()
    rows = []
    for key, g in d.groupby(["donor", "copd"]):
        t = g.dropna(subset=["ogn", "lm", "slice"])
        rows.append(
            (
                *key,
                len(t),
                spearmanr(t.ogn, t.lm).statistic,
                partial_ranks(t.ogn, t.lm, rankdata(t.slice)),
            )
        )
    out = pd.DataFrame(
        rows, columns=["donor", "copd", "regions", "rho", "slice_partial_rho"]
    )
    rho = out.loc[out.copd == 1, "rho"].to_numpy()
    signs = np.array(list(itertools.product([-1, 1], repeat=len(rho))))
    draws = (signs * rho).mean(axis=1)
    print(
        "Mean regional COPD rho",
        rho.mean(),
        "directional sign flips",
        np.sum(draws <= rho.mean() + 1e-12),
        "/",
        len(draws),
    )
    return d[["gsm", "donor", "copd", "slice", "lm", "ogn", "packyears", "notes"]], out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    donors = external(a.cache)
    pred = predictions(donors)
    regions, slopes = regional(a.cache)
    for data, name in [
        (donors, "clinical.csv"),
        (pred, "predictions.csv"),
        (scores(pred), "errors.csv"),
        (paired_interval(pred), "paired_error.csv"),
        (associations(donors), "associations.csv"),
        (regions, "regions.csv"),
        (slopes, "within_lung.csv"),
    ]:
        save_csv(data, name, a.write)


if __name__ == "__main__":
    main()
