"""Count all choices of a first plate. Recompute remaining vectors before projection."""

import argparse
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from audit import ORDERS, stop
from common import HERE, PINS, load, publish, same, scope


def build(d, cache):
    root = scope(d)
    sys.path.insert(0, str(root / "individual_wells"))
    import project

    well = load(root / "quality/wells.csv.gz")
    contrast = load(root / "repurpose/contrasts.csv.gz")
    plate, z = project.treatment(
        well,
        project.matrix(cache, "instances", well.sample_id, contrast.gene),
        well.qc_pass.eq(1),
    )
    plate = plate.join(project.views(z, contrast))
    flat = load(root / "individual_wells/plates.csv.gz")
    ref = flat[flat.key.isin(well.key)].set_index(project.PLATE).sort_index()
    v = plate.set_index(project.PLATE)
    if not v.index.equals(ref.index):
        raise ValueError("Unexpected measurements")
    same(v[project.VIEWS], ref[project.VIEWS])
    n = plate.groupby(project.LEVEL).rna_plate.transform("size").to_numpy()
    groups = plate.groupby(project.LEVEL).ngroup().to_numpy()
    if not pd.Series(groups).is_monotonic_increasing:
        raise ValueError("Unsorted levels")
    total = np.add.reduceat(
        z, np.flatnonzero(np.r_[True, groups[1:] != groups[:-1]]), axis=0
    )
    mask = n >= 2
    rest = (total[groups[mask]] - z[mask]) / (n[mask, None] - 1)
    tab = (
        plate[mask].reset_index(drop=True).join(project.views(rest, contrast, "rest_"))
    )
    tab["rank"] = tab.rna_plate.map(project.rank)
    return tab.sort_values([*project.LEVEL, "rank", "rna_plate"]).reset_index(drop=True)


def conditional(first):
    # Given a particular first plate, choose a second uniformly without replacement.
    return (sum(first) - np.asarray(first, dtype=float)) / (len(first) - 1)


def alternative(a, b):
    """Integrate out the choice of the other two plates. Each pair is equiprobable."""
    low, high = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    ll, hh = conditional(low), conditional(high)
    second = ll[:, None] * hh[None, :]
    earlier = low[:, None] & high[None, :]
    return {
        "first_pair": float(earlier.mean()),
        "two_each": float((second * earlier).mean()),
        "miss_low_second_pair": float((second * ~low[:, None]).mean()),
        "miss_either_second_pair": float((second * ~earlier).mean()),
        "if_miss_low": float(second[~low].mean()) if (~low).any() else np.nan,
        "if_miss_either": float(second[~earlier].mean())
        if (~earlier).any()
        else np.nan,
    }


def details(t, v, w, cut):
    for side, z in [("low", v), ("high", w)]:
        if len(z) != getattr(t, side + "_plates"):
            raise ValueError("Missing plates")
        actual = z.iloc[0]
        for name, attr in [
            ("direct", "first"),
            ("separate", "first_pg"),
            ("rest_direct", "later_direct"),
            ("rest_separate", "later_separate"),
        ]:
            same(actual[name], getattr(t, side + "_" + attr))
    lo, hi = len(v), len(w)
    counts = [1, 1, lo - 1, hi - 1]
    pa, pb = v.rna_plate.to_numpy(), w.rna_plate.to_numpy()
    a, b = [z.direct.gt(cut.direct).to_numpy() for z in (v, w)]
    c, e = [z.rest_direct.gt(cut.direct).to_numpy() for z in (v, w)]
    fa, fb = [z.separate.gt(cut.separate).to_numpy() for z in (v, w)]
    ga, gb = [z.rest_separate.gt(cut.separate).to_numpy() for z in (v, w)]
    rows = []
    for i, j in product(range(lo), range(hi)):
        x = [a[i], b[j], c[i], e[j]]
        pg = [fa[i], fb[j], ga[i], gb[j]]
        n, cost, ok = stop(x, pg, counts, ORDERS["lower"], "direct")
        _, either, kept = stop(x, pg, counts, ORDERS["lower"], "either")
        if ok != all(x) or kept != (all(x) or all(pg)):
            raise ValueError("Wrong stop")
        rows.append(
            [
                n,
                cost,
                ok,
                either,
                all(pg),
                (not x[0]) and x[2],
                (not x[1]) and x[3],
                not all(x[:2]) and all(x[2:]),
                pa[i] == pb[j],
            ]
        )
    u = np.asarray(rows, dtype=float)
    shared = u[:, -1] > 0
    rate = alternative(a, b)
    if (
        abs(
            rate["two_each"]
            - np.mean(a)
            * np.mean(b)
            * (max(0, a.sum() - 1) / (lo - 1))
            * (max(0, b.sum() - 1) / (hi - 1))
        )
        > 1e-14
    ):
        raise ValueError("Order counts")
    if bool(u[0, 2]) != t.pass_direct or bool(u[0, 4]) != t.pass_generated:
        raise ValueError("Wrong first")
    return dict(
        full=lo + hi,
        ways=len(u),
        fixed=u[0, 1],
        minimum=u[:, 1].min(),
        maximum=u[:, 1].max(),
        mean_groups=u[:, 0].mean(),
        mean=u[:, 1].mean(),
        hit=u[:, 2].mean(),
        either_cost=u[:, 3].mean(),
        generated=u[:, 4].mean(),
        miss_low_later=u[:, 5].mean(),
        miss_high_later=u[:, 6].mean(),
        miss_either_later_pair=u[:, 7].mean(),
        shared=int(shared.sum()),
        shared_cost=u[shared, 1].mean() if shared.any() else np.nan,
        shared_hit=u[shared, 2].mean() if shared.any() else np.nan,
        fixed_pass=t.pass_direct,
        fixed_first_pair=a[0] and b[0],
        **rate,
    )


def run(d, cache, check):
    root = scope(d)
    out = load(root / "paired_levels/outcomes.csv")
    cut = load(root / "individual_wells/cutoffs.csv").set_index("view").cutoff
    if cache:
        v = build(d, cache)
        wanted = {(t.key, u) for t in out.itertuples() for u in [t.low, t.high]}
        v = v[v.set_index(["key", "pert_dose"]).index.isin(wanted)]
        cols = [
            "key",
            "pert_dose",
            "rna_plate",
            "rank",
            "direct",
            "separate",
            "rest_direct",
            "rest_separate",
        ]
        publish(d + "/first_options.csv", v[cols], check)
    else:
        v = load(HERE / d / "first_options.csv")
    groups = dict(list(v.groupby(["key", "pert_dose"])))
    rows = []
    for t in out.itertuples():
        rows.append(
            dict(
                disease=d,
                panel=t.panel,
                key=t.key,
                name=t.name,
                family=t.family,
                low=t.low,
                high=t.high,
                **details(t, groups[t.key, t.low], groups[t.key, t.high], cut),
            )
        )
    y = pd.DataFrame(rows)
    publish(d + "/order.csv", y, check)
    print(
        d,
        y.groupby("panel")[
            [
                "ways",
                "fixed",
                "mean",
                "maximum",
                "hit",
                "miss_either_second_pair",
                "two_each",
            ]
        ]
        .sum()
        .round(4)
        .to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=PINS)
    p.add_argument("--cache", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.disease, args.cache, args.check)
