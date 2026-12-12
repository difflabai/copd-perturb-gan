"""How frequently do two doses point in the desired direction in four smoking-matched strata?"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from decision import PAIR, TARGETS
from airway_input import HERE, save

sys.path.insert(0, str(HERE.parent / "cessation"))
from patient import acquired, groups, unit
# isort: on

STUDIES = {"excluded", "small_current", "small_former"}
PC = "PC3 residual"


def directions(data, profiles):
    """Give each of four strata one vote. Do not pool people from different studies."""
    by = {}
    for study, exposure, pos, neg in groups(data):
        if study not in STUDIES:
            continue
        common = profiles["target"].columns.intersection(pos.columns)
        if len(common) < 500 or not pos.index.intersection(neg.index).empty:
            raise ValueError("Stratum eligibility")
        axis = unit((pos[common].mean() - neg[common].mean()).values[None, :])[0]
        for k in ("target", "lower"):
            t = profiles[k][common]
            q = unit(t.values)
            by[study, exposure, k, "direct"] = pd.Series(q @ axis, index=t.index)
            pc = profiles["other"][common]
            ix = t.index.intersection(pc.index)
            pro, background = unit(t.loc[ix].values), unit(pc.loc[ix].values)
            corrected = unit(
                pro - (pro * background).sum(1, keepdims=True) * background
            )
            by[study, exposure, k, PC] = pd.Series(corrected @ axis, index=ix)
    out = pd.DataFrame(by)
    out.columns.names = ["study", "exposure", "level", "projection"]
    if len(by) != 16:
        raise ValueError("Require four predeclared strata")
    return out


def report(by, tests):
    panels = []
    for rule in ("direct", PC):
        t = by.xs(rule, level="projection", axis=1).dropna()
        if (
            t.shape[1] != 8
            or (rule == "direct" and len(t) != 155)
            or not set(PAIR) <= set(t.index)
        ):
            raise ValueError("Incomplete comparison")
        z = tests.loc[t.index, ["name", "family", "growth", "supported"]].copy()
        z["projection"] = rule
        z["HSP90"] = t.index.isin(TARGETS)
        z["n_positive"] = t.gt(0).sum(axis=1)
        z["all_eight"] = z.n_positive.eq(8)
        z["mean"] = t.mean(axis=1)
        z["minimum"] = t.min(axis=1)
        for k in ["mean", "minimum"]:
            z[k + "_rank"] = z[k].rank(ascending=False, method="min").astype(int)
        for k in t:
            z["_".join(k)] = t[k]
        panels.append(z.reset_index(names="key").sort_values("minimum_rank"))
    return pd.concat(panels, ignore_index=True)


def main(data, write):
    tests, profiles, _, _, _ = acquired()
    by = directions(data, profiles)
    known = pd.read_csv(
        HERE.parent / "cessation" / "donors.csv", float_precision="round_trip"
    )
    check = known[known.study.isin(STUDIES)]
    if len(check) < 80:
        raise ValueError("Insufficient positive controls")
    for r in check.itertuples():
        np.testing.assert_allclose(
            by.loc[r.key, (r.study, r.exposure, r.level, r.projection)],
            r.cosine,
            rtol=1e-8,
            atol=1e-11,
        )
    tab = report(by, tests)
    save(HERE / "background.csv", tab, write)
    for name, q in tab.groupby("projection", sort=False):
        yes = q[q.all_eight]
        print(
            name,
            len(q),
            len(yes),
            yes.family.nunique(),
            yes.growth.value_counts().to_dict(),
        )
        print(
            q.loc[
                q.HSP90 | q.minimum_rank.le(5),
                [
                    "name",
                    "n_positive",
                    "mean",
                    "minimum",
                    "mean_rank",
                    "minimum_rank",
                    "growth",
                ],
            ]
            .round(3)
            .to_string(index=False)
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.data, a.write)
