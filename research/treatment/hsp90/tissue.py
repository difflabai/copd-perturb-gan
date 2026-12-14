"""Transfer the locked forecasts into an independent primary airway experiment."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from paired_stats import benchmark, oppose_stats, remove, summary, unit
from evaluate import d, locked, observed
from airway_input import HERE, arm, matrix, save
# isort: on

SAMPLES = {
    "drug during IL13": (2, "IL13+Geldanamycin", "IL13"),
    "drug alone": (1, "Geldanamycin", "Vehicle"),
    "ISOX": (1, "ISOX", "Vehicle"),
}
STATES = {
    **SAMPLES,
    "IL13": (2, "IL13", "Vehicle"),
    "combination vs vehicle": (2, "IL13+Geldanamycin", "Vehicle"),
}
MARKERS = {
    "goblet": "SPDEF MUC5AC CLCA1 AGR2 FOXA3",
    "cilia": "FOXJ1 DNAH5 RFX3 PIFO TPPP3",
    "heat shock": "HSPA1A HSPA1B HSPH1 DNAJB1 HSP90AA1",
    "epithelium": "EPCAM CDH1 TJP1 OCLN CLDN1",
}
ACTIVE = next(iter(SAMPLES))
MEASURED = "A549"
BOTH = "luminespib and BIIB021"
LEVELS = ("target", "lower")
RESIDUAL = "growth residual"
RAW = "direct"


def readouts(raw, write):
    store, coverage = [], []
    for offset in [1, 0.1]:
        for state, (b, h, l) in STATES.items():
            tables = {}
            a, c = arm(raw, b, h), arm(raw, b, l)
            for k, names in MARKERS.items():
                genes = names.split()
                use = [g for g in genes if g in raw]
                if len(use) < 3:
                    raise ValueError("Insufficient panel for " + k)
                v = np.log2(a[use] + offset) - np.log2(c[use] + offset)
                if offset == 1:
                    for g in genes:
                        r = {
                            "state": state,
                            "category": k,
                            "gene": g,
                            "available": g in use,
                        }
                        if g in use:
                            r.update(
                                treated_median=a[g].median(),
                                reference_median=c[g].median(),
                                below_one_treated=int((a[g] < 1).sum()),
                                below_one_reference=int((c[g] < 1).sum()),
                            )
                        coverage.append(r)
                tables.update({g: v[g] for g in use})
                tables[k] = v.mean(axis=1)
            t = summary(pd.DataFrame(tables)).reset_index(names="feature")
            store.append(t.assign(state=state, offset=offset))
    all_stats = pd.concat(store, ignore_index=True)
    save(HERE / "coverage_markers.csv", pd.DataFrame(coverage), write)
    save(HERE / "markers.csv", all_stats, write)
    print(
        all_stats.loc[
            all_stats.feature.isin(MARKERS) & all_stats.offset.eq(1),
            ["state", "feature", "mean", "positive", "low", "high"],
        ]
        .round(3)
        .to_string(index=False)
    )


def templates(z, arrays, predicted, genes):
    """Index every direction by source, concentration, adjustment and output label."""
    col = arrays["target"].columns.get_indexer(genes)
    if min(col) < 0 or not genes.is_unique:
        raise ValueError("Landmark alignment")
    original = z.index[z.prior_test]
    if len(original) != 256:
        raise ValueError("Wrong background")
    warning = original[z.loc[original].growth.eq("warning") & ~original.isin(d.TARGETS)]
    if len(warning) < 2 or set(warning) & d.TARGETS:
        raise ValueError("Bad growth reference")
    if not z.loc[list(d.PAIR)].growth.eq("warning").all():
        raise ValueError("Recheck matched warnings")
    vectors, controls = {}, {}
    for level in LEVELS:
        values = arrays[level][genes].dropna()
        if not set(d.PAIR) <= set(values.index):
            raise ValueError("Paired exposure")
        a = pd.DataFrame(unit(values), index=values.index)
        keys = original.intersection(a.index)
        marked = warning.intersection(keys)
        basis = unit(a.loc[marked].mean().values)
        known = d.TARGETS if level == "target" else set(d.PAIR)
        pair = unit(a.loc[list(d.PAIR)].mean().values)
        vectors[MEASURED, level, RAW, "growth reference"] = basis
        for adj in (RAW, RESIDUAL):

            def process(x, adj=adj, basis=basis):
                return unit(x) if adj == RAW else remove(x, basis)

            for k in sorted(known):
                vectors[MEASURED, level, adj, z.at[k, "name"]] = process(
                    a.loc[k].values
                )
            vectors[MEASURED, level, adj, BOTH] = process(pair)
            controls[MEASURED, level, adj, "parents"] = (
                keys,
                process(a.loc[keys].values),
            )
            for pool, idx in (
                ("matched warning pairs", marked),
                (
                    "warning pairs at both doses",
                    marked.intersection(arrays["lower"].dropna().index),
                ),
            ):
                if len(idx) < 2:
                    raise ValueError("Insufficient matched warning compounds")
                pairs = np.array(list(combinations(range(len(idx)), 2)))
                profiles = a.loc[idx].values
                mix = profiles[pairs[:, 0]] + profiles[pairs[:, 1]]
                controls[MEASURED, level, adj, pool] = (None, process(mix))
            if level == "target":
                for name, t in predicted.items():
                    x = process(t[:, col])
                    vectors[name, level, adj, "geldanamycin"] = x[
                        z.index.get_loc(d.GEL)
                    ]
                    controls[name, level, adj, "parents"] = (
                        original,
                        x[z.index.get_indexer(original)],
                    )
    order = pd.MultiIndex.from_tuples(
        list(vectors), names=["source", "level", "adjustment", "compound"]
    )
    if not order.is_unique or not set(d.FULL) <= set(order.get_level_values(0)):
        raise ValueError("Direction roster")
    return pd.DataFrame(list(vectors.values()), index=order, columns=genes), controls


def transfer(change, directions, controls, z, scale):
    y = (
        unit(change)
        if scale == "cosine"
        else change - change.mean(axis=1, keepdims=True)
    )
    p = pd.DataFrame(y @ directions.values.T, columns=directions.index)
    stats = summary(p)
    stats["cosine_mean_change"] = directions.values @ unit(change.mean(0))
    reference = []
    for (method, k, adj, who), row in stats.iterrows():
        if who == "growth reference":
            continue
        pools = (
            ["parents"]
            if who != BOTH
            else ["matched warning pairs", "warning pairs at both doses"]
        )
        for pool in pools:
            keys, panel = controls[method, k, adj, pool]
            # For a parent, omit any comparison of that parent to itself.
            comp = panel @ y.mean(0)
            flags = None
            if keys is not None:
                flags = z.loc[keys, "growth"]
                if method == MEASURED:
                    use = z.loc[keys, "name"].ne(who).values
                    comp, flags = comp[use], flags[use]
            reference.append(
                dict(
                    source=method,
                    level=k,
                    adjustment=adj,
                    compound=who,
                    background=pool,
                    **benchmark(comp, row["mean"], flags),
                )
            )
    index = (d.MAIN, "target", RAW, "geldanamycin")
    paired = {}
    for method in [MEASURED, d.OBS, d.FP, d.MEAN]:
        paired[method] = p[index] - p[(method, "target", RAW, "geldanamycin")]
    return (
        stats.reset_index(),
        pd.DataFrame(reference),
        summary(pd.DataFrame(paired)).reset_index(names="versus"),
        p.T.set_axis(["donor_" + str(i) for i in range(1, 9)], axis=1).reset_index(),
    )


def verdict(stats, comparisons, gains):
    def active(x):
        return x[x.state.eq(ACTIVE) & x.scale.eq("cosine")]

    results = active(stats)
    ix = ["source", "level", "adjustment", "compound"]
    t = results.set_index(ix, verify_integrity=True)
    pct = (
        active(comparisons)
        .set_index(ix + ["background"], verify_integrity=True)
        .percentile
    )
    learned = (d.MAIN, "target", RAW, "geldanamycin")
    measured = (MEASURED, "target", RAW, BOTH)
    checks = active(gains)
    a = t.loc[learned]
    b = t.loc[measured]
    if len(checks) != 4:
        raise ValueError("Incomplete contrasts")
    names = [
        t.loc[(MEASURED, "target", RAW, k), "mean"] for k in ["luminespib", "biib021"]
    ]
    return {
        "linked_pass": bool(
            a.positive >= 7
            and a.low > 0
            and (checks.low > 0).all()
            and pct.loc[learned + ("parents",)] > 95
        ),
        "pair_pass": bool(
            b.positive >= 7
            and min(names) > 0
            and t.loc[(MEASURED, "target", RESIDUAL, BOTH), "mean"] > 0
            and pct.loc[measured + ("matched warning pairs",)] > 95
        ),
    }


def run(root, write):
    # Check that the A549 comparison has already been completed.
    _reg, labels, predicted, _ = locked()
    z = pd.read_csv(HERE / "observed.csv", float_precision="round_trip").set_index(
        "key", verify_integrity=True
    )
    pd.testing.assert_frame_equal(
        labels[["prior_test", "name", "family"]], z[["prior_test", "name", "family"]]
    )
    arrays = observed(labels, False, False)
    raw = matrix(root, True)
    x = np.log2(1 + raw)
    genes = arrays["target"].columns.intersection(x.columns)
    if len(genes) != 971:
        raise ValueError("Unexpected coverage")
    directions, controls = templates(z, arrays, predicted, genes)
    v = x[genes]
    result = []
    for state, (b, h, l) in SAMPLES.items():
        delta = (arm(v, b, h) - arm(v, b, l)).values
        if state == ACTIVE:
            ref = (arm(v, b, "IL13") - arm(v, b, "Vehicle")).values
            cross = oppose_stats(delta, ref)
            save(HERE / "opposition.csv", cross, write)
            print(cross.round(4).to_string(index=False))
        for scale in ("cosine", "projection"):
            result.append(
                [
                    r.assign(state=state, scale=scale)
                    for r in transfer(delta, directions, controls, z, scale)
                ]
            )
    stats, comparisons, gains, people = [
        pd.concat(group, ignore_index=True) for group in zip(*result, strict=True)
    ]
    for table, file in [
        (stats, "comparison"),
        (comparisons, "specificity"),
        (gains, "gains"),
        (people, "paired"),
    ]:
        save(HERE / (file + ".csv"), table, write)
    decision = verdict(stats, comparisons, gains)
    save(HERE / "transfer_result.json", decision, write)
    readouts(raw, write)
    print(decision)
    q = stats[stats.state.eq(ACTIVE) & stats.scale.eq("cosine")]
    show = q.loc[
        (q.source.eq(MEASURED) & (q.adjustment.eq(RAW) | q.compound.eq(BOTH)))
        | (q.source.isin([d.MAIN, d.OBS, d.FP, d.MEAN]) & q.adjustment.eq(RAW))
    ]
    print(
        show[
            [
                "source",
                "compound",
                "level",
                "adjustment",
                "mean",
                "positive",
                "low",
                "high",
                "exact",
                "maxT",
                "cosine_mean_change",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.root, args.write)
