"""Summarize observations per donor and under matched molecular sampling depth."""

import argparse

import numpy as np
import pandas as pd
from cell_counts import GENES, HERE, PAIRS, save
from scipy.stats import hypergeom

SETS = {"atlas": "GSE136831", "small": "GSE171541", "distal": "Rustam"}


def both(n, u, v, k):
    """Exact detection of both disjoint RNA species when drawing k of n observed molecules."""
    if not (n >= k >= 0 and u >= 0 and v >= 0 and n >= u + v):
        raise ValueError("Invalid counts")
    if min(u, v) == 0 or k < 2:
        return 0.0

    def zero(m):
        return hypergeom.pmf(0, n, m, k)

    return float(np.clip(1 - zero(u) - zero(v) + zero(u + v), 0, 1))


def pair_agreement(t):
    r = []
    for (study, donor), f in t.groupby(["study", "donor"], sort=True):
        q = f.set_index("type", verify_integrity=True)
        if "Ciliated" not in q.index:
            continue
        a = q.loc["Ciliated"]
        for cell in q.index.drop("Ciliated"):
            b = q.loc[cell]
            k = min(a.depth, b.depth)
            for g, h in PAIRS:
                r.append(
                    {
                        "study": study,
                        "donor": donor,
                        "group": a.group,
                        "smoke": a.smoke,
                        "compared": cell,
                        "pair": g + "_" + h,
                        "minimum": min(a.cells, b.cells),
                        "depth": k,
                        "ciliated_depth": a.depth,
                        "other_depth": b.depth,
                        "ciliated_seen": min(a[g], a[h]) > 0,
                        "other_seen": min(b[g], b[h]) > 0,
                        "ciliated_matched": both(a.depth, a[g], a[h], k),
                        "other_matched": both(b.depth, b[g], b[h], k),
                    }
                )
    return pd.DataFrame(r)


def coincidence(n, a, b):
    """Expected coincidences and probability of none given the two margins by person."""
    n, a, b = (np.asarray(x) for x in (n, a, b))
    if any(np.any(x != np.floor(x)) for x in (n, a, b)) or np.any(
        (n < 1) | (a < 0) | (b < 0) | (a > n) | (b > n)
    ):
        raise ValueError("Invalid cell counts")
    return float(np.sum(a * b / n)), float(np.prod(hypergeom.pmf(0, n, a, b)))


def summary(t):
    out = []
    if t.duplicated(["study", "donor", "type"]).any():
        raise ValueError("Duplicate donor")
    for minimum in (20, 5):
        for (s, group, c), part in t[t.cells.ge(minimum)].groupby(
            ["study", "group", "type"]
        ):
            for g, k in PAIRS:
                pair = g + "_" + k
                r = part[g].gt(0) & part[k].gt(0)
                expected, pzero = coincidence(
                    part.cells, part[g + "_cells"], part[k + "_cells"]
                )
                if not (
                    part[pair] <= part[[g + "_cells", k + "_cells"]].min(axis=1)
                ).all():
                    raise ValueError("Impossible same-cell count")
                out.append(
                    {
                        "study": s,
                        "group": group,
                        "type": c,
                        "minimum": minimum,
                        "pair": pair,
                        "people": len(part),
                        "aggregates": r.sum(),
                        "people_same_cell": part[pair].gt(0).sum(),
                        "cells": part.cells.sum(),
                        "same_cells": part[pair].sum(),
                        "shuffled_expected": expected,
                        "shuffled_pzero": pzero,
                        "total": part.depth.sum(),
                        "with_g": part[g].gt(0).sum(),
                        "with_k": part[k].gt(0).sum(),
                        "g_cells": part[g + "_cells"].sum(),
                        "k_cells": part[k + "_cells"].sum(),
                        "FOXJ1": part.FOXJ1.gt(0).sum(),
                        "DNAI1": part.DNAI1.gt(0).sum(),
                        "RGS5": part.RGS5.gt(0).sum(),
                    }
                )
    return pd.DataFrame(out)


def collect():
    frames = []
    for file, study in SETS.items():
        t = pd.read_csv(
            HERE / (file + ".csv"), dtype={"donor": str}, keep_default_na=False
        )
        if (
            (t.depth <= 0).any()
            or (t.cells <= 0).any()
            or (t[list(GENES)] < 0).any().any()
            or not t.smoke.ne("").all()
        ):
            raise ValueError("Incomplete counts")
        frames.append(t.assign(study=study))
    return pd.concat(frames, ignore_index=True)


def matched_depth(b, minimum):
    matched = b[(b.minimum >= minimum) & b.group.eq("COPD")]
    return (
        matched.groupby(["study", "pair", "compared"])
        .agg(
            donors=("donor", "size"),
            seen_ciliated=("ciliated_seen", "sum"),
            seen_other=("other_seen", "sum"),
            expected_ciliated=("ciliated_matched", "sum"),
            expected_other=("other_matched", "sum"),
        )
        .reset_index()
    )


def run(write):
    t = collect()
    a = summary(t)
    b = pair_agreement(t)
    save(HERE / "evidence.csv", a, write)
    save(HERE / "depth_pairs.csv", b, write)
    report = matched_depth(b, 20)
    save(HERE / "depth.csv", report, write)
    save(HERE / "depth_five.csv", matched_depth(b, 5), write)
    primary = a[(a.minimum == 20) & a.group.eq("COPD") & a.pair.str.startswith("ABCC9")]
    print(
        primary[
            [
                "study",
                "type",
                "pair",
                "people",
                "aggregates",
                "people_same_cell",
                "cells",
                "same_cells",
                "with_g",
                "with_k",
                "FOXJ1",
                "DNAI1",
                "RGS5",
            ]
        ].to_string(index=False)
    )
    print(report[(report.pair == "ABCC9_KCNJ8")].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
