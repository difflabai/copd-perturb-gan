"""Score chair choices on within-person observations and compare improvement thresholds."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from chairs import HERE, Y, baseline, paired, save

DRAWS = 4000


def weights(d):
    rng = np.random.default_rng(4026)
    w = np.zeros((DRAWS, len(d)))
    for idx in d.groupby(["group_stratum", "rand_result"]).indices.values():
        n = len(idx)
        w[:, idx] = rng.multinomial(n, np.full(n, 1 / n), DRAWS)
    return w


def summary(series, w):
    x = np.asarray(series, dtype=float)
    good = np.isfinite(x)
    b = w[:, good]
    den = b.sum(1)
    bootstrap = (b @ x[good])[den > 0] / den[den > 0]
    return (int(good.sum()), x[good].mean(), *np.quantile(bootstrap, [0.025, 0.975]))


def choices(d, write):
    f = pd.read_csv(HERE / "forecasts.csv")
    g = d[d.held].sort_values("record_id").reset_index(drop=True)
    w = weights(g)
    select = {
        "standard": np.zeros(len(g), bool),
        "adjusted": np.ones(len(g), bool),
        "higher": g.ind_chairheight.gt(46).to_numpy(),
    }
    errors = []
    for method, est in f.groupby("method"):
        q = est.set_index("record_id").loc[g.record_id]
        select[method] = q.choose_adjusted.astype(bool).to_numpy()
        for y in Y:
            actual = g[y].to_numpy()
            pred = q[y].to_numpy()
            errors.append(
                (method, y, *summary(abs(pred - actual), w), np.nanmean(pred - actual))
            )
    result = []
    primary = select["primary_3000"].astype(int)
    for k, s in select.items():
        delta = primary - s.astype(int)
        for y in Y:
            actual = g[y].to_numpy()
            chosen = np.where(s, g["adjusted_" + y], g["standard_" + y])
            diff = delta * actual
            result.append(
                (
                    k,
                    y,
                    int(s.sum()),
                    int(sum(primary != s)),
                    np.nanmean(chosen),
                    *summary(diff, w),
                    np.sum(diff >= 3) if y == "reps" else None,
                    np.sum(diff <= -3) if y == "reps" else None,
                )
            )
    save(
        pd.DataFrame(
            errors, columns=["method", "outcome", "n", "mae", "low", "high", "bias"]
        ),
        "errors",
        write,
    )
    save(
        pd.DataFrame(
            result,
            columns=[
                "reference",
                "outcome",
                "adjusted_choices",
                "choices_differ",
                "achieved_mean",
                "n",
                "primary_minus_reference",
                "low",
                "high",
                "gain_3",
                "loss_3",
            ],
        ),
        "choices",
        write,
    )


def trial(d, write):
    d = d.reset_index(drop=True)
    intervals = []
    groups = {
        "all": d,
        "positive pack-years": d[d.packyears.gt(0)],
        "lower": d[d.group_stratum == 1],
        "near standard": d[d.group_stratum == 2],
        "higher": d[d.group_stratum == 3],
        "standard first": d[d.rand_result == 0],
        "adjusted first": d[d.rand_result == 1],
        "equal recorded heights": d[d.height.eq(0)],
        "equal recorded oxygen": d[d.oxygen_flow.eq(0)],
        "verified chair assignment": d[
            d.standard_height.eq(46) & np.isclose(d.adjusted_height, d.ind_chairheight)
        ],
    }
    classifications = []
    for name, g in groups.items():
        if g.empty:
            continue
        w = weights(g)
        for y in [*Y, "nadir"]:
            intervals.append(
                (
                    name,
                    y,
                    *summary(g[y], w),
                    g["standard_" + y].mean(),
                    g["adjusted_" + y].mean(),
                )
            )
        for margin in [2, 3, 4]:
            valid = g.dropna(subset=["adjusted_reps", "standard_reps", "rep_corr_0"])
            adj = (valid.adjusted_reps - valid.rep_corr_0) >= margin
            std = (valid.standard_reps - valid.rep_corr_0) >= margin
            classifications.append(
                (
                    name,
                    margin,
                    len(valid),
                    int((~std & ~adj).sum()),
                    int((std & ~adj).sum()),
                    int((~std & adj).sum()),
                    int((std & adj).sum()),
                    int((valid.reps >= margin).sum()),
                    int((valid.reps <= -margin).sum()),
                )
            )
    save(
        pd.DataFrame(
            intervals,
            columns=[
                "group",
                "outcome",
                "n",
                "difference",
                "low",
                "high",
                "standard_mean",
                "adjusted_mean",
            ],
        ),
        "trial",
        write,
    )
    save(
        pd.DataFrame(
            classifications,
            columns=[
                "group",
                "margin",
                "n",
                "neither_gain",
                "standard_only_gain",
                "adjusted_only_gain",
                "both_gain",
                "adjusted_better_by_margin",
                "standard_better_by_margin",
            ],
        ),
        "classification",
        write,
    )
    effects = []
    w = weights(d)
    for y in [*Y, "nadir"]:
        estimates = []
        for seq in [0, 1]:
            take = d.rand_result.eq(seq) & d[y].notna()
            weights_seq = w[:, take]
            estimates.append(
                (
                    d.loc[take, y].mean(),
                    weights_seq @ d.loc[take, y].to_numpy() / weights_seq.sum(1),
                )
            )
        for label, sign in [
            ("adjusted minus standard", 1),
            ("period 2 minus period 1", -1),
        ]:
            effect = (estimates[0][0] + sign * estimates[1][0]) / 2
            boot = (estimates[0][1] + sign * estimates[1][1]) / 2
            effects.append((label, y, effect, *np.quantile(boot, [0.025, 0.975])))
    save(
        pd.DataFrame(
            effects, columns=["contrast", "outcome", "estimate", "low", "high"]
        ),
        "sequence",
        write,
    )
    checks = []
    for label, ok, den in [
        (
            "assigned standard equals 46 cm",
            d.standard_height.eq(46),
            d.standard_height.notna(),
        ),
        (
            "assigned adjusted matches baseline target",
            np.isclose(d.adjusted_height, d.ind_chairheight),
            d.adjusted_height.notna(),
        ),
        ("identical measured seat heights", d.height.eq(0), d.height.notna()),
        (
            "same flow in all three tests",
            d.oxygen_flow.eq(0) & d.o2_l_0.eq(d.adjusted_oxygen_flow),
            d.o2_l_0.notna() & d.oxygen_flow.notna(),
        ),
        ("positive pack-year exposure", d.packyears.gt(0), d.packyears.notna()),
        (
            "standard nadir at or below 88",
            d.standard_nadir.le(88),
            d.standard_nadir.notna(),
        ),
        (
            "adjusted nadir at or below 88",
            d.adjusted_nadir.le(88),
            d.adjusted_nadir.notna(),
        ),
        (
            "88 threshold in exactly one test",
            d.standard_nadir.le(88) ^ d.adjusted_nadir.le(88),
            d.nadir.notna(),
        ),
        (
            "better repetitions with lower or equal end dyspnoea on adjusted",
            d.reps.gt(0) & d.dyspnoea.le(0),
            d.reps.notna() & d.dyspnoea.notna(),
        ),
        (
            "better repetitions with higher end dyspnoea on adjusted",
            d.reps.gt(0) & d.dyspnoea.gt(0),
            d.reps.notna() & d.dyspnoea.notna(),
        ),
    ]:
        checks.append((label, int(sum(ok & den)), int(sum(den))))
    save(pd.DataFrame(checks, columns=["check", "count", "eligible"]), "checks", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    d = paired(a.cache, baseline(a.cache))
    choices(d, a.write)
    trial(d, a.write)
