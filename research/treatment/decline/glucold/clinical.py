"""Analyze public GLUCOLD visit outcomes without exporting individual records."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

HERE = Path(__file__).resolve().parent
SHA = "a8714b628fdc742b2db524bccb8da357e0e0c9f4e2935080f5fd2eeaf9a5f167"
SEED = 12504
BASE = ["baseline", "age", "male", "current", "packyear"]
EXTRA = [
    "smkyrtot",
    "mrcdysp",
    "sgtotsc",
    "ccqtotal",
    "revpercpred",
    "lg2pc20",
    "rvtlc",
    "tlcopred",
    "ige",
    "pbleo",
    "spcelcnt",
    "pspteo",
    "psptmac",
    "psptneu",
    "psptlym",
]
TIMES = ["to30", "to6", "late"]


def save(name, frame, write):
    path = HERE / (name + ".csv")
    if write:
        frame.to_csv(path, index=False, float_format="%.10g")
    else:
        pd.testing.assert_frame_equal(
            frame.reset_index(drop=True),
            pd.read_csv(path, keep_default_na=False, na_values=[""]),
            check_dtype=False,
            rtol=1e-6,
            atol=1e-8,
        )


def data(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the original S1 spreadsheet")
    a = pd.read_excel(path, na_values=[".", " "], engine="xlrd")
    assert a.shape == (150, 24) and a.patid.nunique() == 50
    assert not a.duplicated(["patid", "visit"]).any()
    assert a.groupby("patid").treatment.nunique().eq(1).all()
    assert a.groupby("patid").size().eq(3).all()
    assert a.visit.map({1: 0, 3: 0.5, 11: 2.5}).eq(a.fu_yr).all()
    assert a.loc[a.visit != 1, EXTRA + ["smokestatus", "packyear"]].isna().all().all()
    d = a[a.visit == 1].copy().set_index("patid")
    lung = a.pivot(index="patid", columns="visit", values="fev1naml")
    d["arm"] = d.treatment.map({"placebo": 0, "f 30m": 1})
    d["male"] = d.gender.map({"man": 1, "vrouw": 0})
    d["current"] = d.smokestatus.map({"ja": 1, "nee": 0})
    assert d[["arm", "male", "current"]].notna().all().all() and d.arm.sum() == 26
    d["baseline"] = lung[1]
    d["to30"] = lung[11] - lung[1]
    d["to6"] = lung[3] - lung[1]
    d["late"] = (lung[11] - lung[3]) / 2
    assert d.to30.notna().sum() == 42 and d.to6.notna().sum() == 47
    # Remove participant codes before modeling. Keep the source ordering for the fixed splits.
    return d[["arm", *BASE, *EXTRA, *TIMES]].astype(float).reset_index(drop=True)


def design(x, y):
    """Fit medians and scaling exclusively on rows of the first argument."""
    ok = np.isfinite(x).any(axis=0)
    x, y = x[:, ok], y[:, ok]
    med = np.nanmedian(x, axis=0)
    train = np.where(np.isfinite(x), x, med)
    other = np.where(np.isfinite(y), y, med)
    sd = train.std(axis=0)
    use = sd > 1.0e-10
    mu = train.mean(axis=0)
    return (train[:, use] - mu[use]) / sd[use], (other[:, use] - mu[use]) / sd[use]


def hc3(x, y, j=1):
    """Ordinary least squares, HC3 variance and t intervals for the indicated contrast."""
    assert len(y) > x.shape[1] and np.linalg.matrix_rank(x) == x.shape[1]
    inv = np.linalg.pinv(x)
    fit = inv @ y
    h = (x * inv.T).sum(axis=1)
    assert h.max() < 1 - 1.0e-9
    se = np.linalg.norm(inv[j] * (y - x @ fit) / (1 - h))
    df = len(y) - x.shape[1]
    delta = t.ppf(0.975, df) * se
    return {
        "estimate": fit[j],
        "se": se,
        "lo": fit[j] - delta,
        "hi": fit[j] + delta,
        "p": 2 * t.sf(abs(fit[j] / se), df),
    }


def arm_difference(y, treat):
    return y[treat == 1].mean() - y[treat == 0].mean()


def permute(y, treat, rng, n=49999):
    active = int(treat.sum())
    obs = abs(arm_difference(y, treat))
    ge = 0
    for start in range(0, n, 2500):
        ids = np.argpartition(
            rng.random((min(n - start, 2500), len(y))), active - 1, axis=1
        )[:, :active]
        z = y[ids].sum(axis=1)
        diff = z / active - (y.sum() - z) / (len(y) - active)
        ge += int(np.sum(np.abs(diff) >= obs - 1.0e-9))
    return (ge + 1) / (n + 1)


def fit_endpoint(d, end):
    y = d[end].values
    a = d.arm.values
    base = d[BASE].values
    z, _ = design(base, base)
    intercept = np.ones(len(y))
    small = np.c_[intercept, a]
    full = np.c_[small, z]
    cutoff = np.nanmedian(d.packyear)
    packs = d.packyear.fillna(cutoff).to_numpy()
    per10 = (packs - cutoff) / 10
    below = (packs < cutoff).astype(float)
    return {
        "crude": hc3(small, y),
        "adjusted": hc3(full, y),
        "per10_interaction": hc3(np.c_[full, a * per10], y, -1),
        "lower_vs_higher": hc3(np.c_[full, below, below * a], y, -1),
    }


def estimates(clin):
    flow = []
    effects = []
    strata = []
    rng = np.random.default_rng(SEED)
    for endpoint in TIMES:
        d = clin.dropna(subset=[endpoint]).copy()
        for arm, part in d.groupby("arm"):
            n = (clin.arm == arm).sum()
            flow.append(
                {
                    "period": endpoint,
                    "arm": "fluticasone" if arm else "placebo",
                    "eligible": n,
                    "observed": len(part),
                    "missing": n - len(part),
                    "current": part.current.sum(),
                    "baseline_fev": part.baseline.mean(),
                    "mean_change": part[endpoint].mean(),
                    "sd": part[endpoint].std(),
                }
            )
        p = permute(d[endpoint].values, d.arm.values, rng)
        leave = [fit_endpoint(d.drop(i), endpoint) for i in d.index]
        for method, r in fit_endpoint(d, endpoint).items():
            omission = [l[method]["estimate"] for l in leave]
            effects.append(
                {
                    "period": endpoint,
                    "method": method,
                    "n": len(d),
                    **r,
                    "permutation": p if method == "crude" else np.nan,
                    "min_omit": min(omission),
                    "max_omit": max(omission),
                }
            )
        lowest = d.packyear < d.packyear.median()
        for rule, labels in [("low_pack", lowest), ("current", d.current.eq(1))]:
            for flag in [True, False]:
                g = d.loc[labels == flag]
                strata.append(
                    {
                        "period": endpoint,
                        "criterion": rule,
                        "cutoff": d.packyear.median() if rule == "low_pack" else np.nan,
                        "yes": flag,
                        "active": g.arm.sum(),
                        "placebo": len(g) - g.arm.sum(),
                        **hc3(np.c_[np.ones(len(g)), g.arm], g[endpoint].values),
                    }
                )
    return {
        "visits": pd.DataFrame(flow),
        "effects": pd.DataFrame(effects),
        "strata": pd.DataFrame(strata),
    }


def missing(clin):
    d = clin.dropna(subset=["to30"])
    a = d.arm.values
    y = d.to30.values
    gap = arm_difference(y, a)
    frac = clin.to30.isna().groupby(clin.arm).mean()
    moves = [-500, -250, -100, 0, 100, 250, 500]
    rows = []
    for offset in moves:
        x = clin.to30.copy()
        pred = x.groupby(clin.arm).transform("mean") + offset * (2 * clin.arm - 1)
        diff = arm_difference(x.fillna(pred).values, clin.arm.values)
        np.testing.assert_allclose(diff, gap + offset * frac.sum(), atol=1e-9)
        rows.append(
            {
                "active_shift": offset,
                "placebo_shift": -offset,
                "contrast": diff,
                "break_even_active_shift": -gap / frac.sum(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--write", action="store_true")
    arg = parser.parse_args()
    d = data(arg.file)
    for name, table in {**estimates(d), "missing": missing(d)}.items():
        save(name, table, arg.write)
        if name == "effects":
            print(table.round(4).to_string(index=False))
