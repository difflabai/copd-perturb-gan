"""Sensitivity analysis after seeing the primary ACBT results. See FOLLOWUP.md."""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from estimates import binary, fit
from trials import cli, load, save

BASE = ["walk", "cat"]
EXTRA = ["fev1", "ratio", "bmi"]


def threshold(t, cat=2):
    return ((t.walk_post - t.walk >= 25) & (t.cat - t.cat_post >= cat)).to_numpy(float)


def count(t):
    out = []
    rules = {
        "all": t.cat.notna(),
        "floor_removed": t.cat >= 2,
        "ratio_under70": t.ratio < 70,
        "female": t.female == 1,
        "male": t.female == 0,
    }
    for name, keep in rules.items():
        sub = t[keep]
        for c in [1, 2, 3] if name == "all" else [2]:
            succ = threshold(sub, c)
            counts = []
            expected = []
            for val in [1, 0]:
                m = sub.extra == val
                u = sub[m]
                counts.extend([int(succ[m].sum()), len(u)])
                expected.append(
                    (u.walk_post - u.walk >= 25).sum()
                    * (u.cat - u.cat_post >= c).mean()
                )
            out.append(
                dict(
                    group=name,
                    cat_reduction=c,
                    **binary(*counts),
                    expected_if_independent_extra=expected[0],
                    expected_if_independent_control=expected[1],
                )
            )
    return out


def adjust(t):
    rows = []
    for cols in [BASE, BASE + EXTRA + ["female"]]:
        # Matrix of pretreatment covariates. fit centers at the population mean.
        x = t[cols].to_numpy(float)
        y = threshold(t)
        a = t.extra.to_numpy()
        result = fit(x, y, a)
        omit = []
        for j in range(len(t)):
            m = np.arange(len(t)) != j
            omit.append(fit(x[m], y[m], a[m])["diff"])
        rows.append(
            dict(
                adjusted_for="+".join(cols),
                **result,
                omit_min=min(omit),
                omit_max=max(omit),
            )
        )
    return rows


def forecasts(t, hold):
    i = (t.female == hold).to_numpy()
    a = t.extra.to_numpy()
    y = threshold(t)
    arm = (2 * a - 1)[:, None]
    predictions = {}
    predictions["rate"] = np.full(i.sum(), (0.5 + y[~i].sum()) / (1 + sum(~i)))
    predictions["arm_rate"] = np.zeros(i.sum())
    for g in (0, 1):
        train = (a == g) & ~i
        predictions["arm_rate"][a[i] == g] = (0.5 + y[train].sum()) / (1 + sum(train))
    for k in ["two_no_arm", "two_arm", "all_arm", "interaction"]:
        names = BASE if k.startswith("two_") else BASE + EXTRA
        x = t[names].to_numpy(float)
        z = StandardScaler().fit(x[~i]).transform(x)
        if k == "interaction":
            z = np.column_stack((z, z * arm))
        if k != "two_no_arm":
            z = np.column_stack((arm, z))
        rule = LogisticRegression(C=0.2, solver="lbfgs", max_iter=1000, tol=1e-10)
        predictions[k] = rule.fit(z[~i], y[~i]).predict_proba(z[i])[:, 1]
    return predictions


def test(t):
    rows = []
    for hold in [1, 0]:
        y = threshold(t[t.female == hold])
        f = forecasts(t, hold)
        brier = np.mean((f["arm_rate"] - y) ** 2)
        for model, p in f.items():
            err = np.mean((p - y) ** 2)
            rows.append(
                {
                    "held": "women" if hold else "men",
                    "n": len(p),
                    "model": model,
                    "observed": y.mean(),
                    "forecast": p.mean(),
                    "calibration": p.mean() - y.mean(),
                    "brier": err,
                    "gain_vs_arm": 1 - err / brier,
                }
            )
    return rows


def labels(t):
    # Adverse missingness already imposed. Change additional outcome labels
    # among observed participants in both possible adverse directions.
    hit = threshold(t)
    a = t.extra == 1
    u = int(hit[a].sum())
    v = int(hit[~a].sum()) + (29 - sum(~a))
    rows = []
    for k in range(5):
        for flips in range(k + 1):
            rows.append(
                dict(
                    additional_flips=k,
                    extra_to_miss=flips,
                    control_to_hit=k - flips,
                    **binary(u - flips, 29, v + k - flips, 29),
                )
            )
    return rows


def main():
    args = cli(__doc__)
    t = load(args.folder, "acbt")
    save("sensitivity", count(t), args.write)
    save("adjusted", adjust(t), args.write)
    save("transfer", test(t), args.write)
    save("fragility", labels(t), args.write)


if __name__ == "__main__":
    main()
