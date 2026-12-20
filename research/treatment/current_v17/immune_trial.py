"""Compare two frozen laboratory sources on identical COPD subjects."""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
import pandas as pd

import airway_trial as az
import immune_predict as pred
import matched_trial as mt
from cilia_trial import estimate
from immune_predict import (
    GROUPS,
    MAP,
    METHODS,
    PEOPLE,
    PG,
    RAW,
    ROOT,
    earlier,
    fit,
    mf,
    save,
    unit,
)
from matched_predict import CORE
from matched_trial import deletion, span


def panel():
    q = pd.read_csv(mf.OUT / "panels.csv.gz")
    common = q.gene[q.common].tolist()
    if len(common) != 16619 or len(set(common)) != 16619:
        raise ValueError("Main panel")
    return common


FILES = {
    "GSE100521": "7bcfee9ae05ac75720861c219eedb3407bad58389ba88dab9e7b7137b9ae30b1",
    "GSE119314": "711a0907ee49b8e7a2440298208d7fbbc805202cc47592b34f4673aa800f5fc6",
}


def probes(path):
    with gzip.open(path, "rt") as f:
        ids = [
            row.split("\t", 1)[0].strip('"')
            for row in f
            if row.startswith(("ILMN_", '"ILMN_'))
        ]
    if len(ids) != len(set(ids)):
        raise ValueError("Repeated probe")
    return set(ids)


def coverage(folder, geo, disarm):
    m, v = probes(folder / fit.SOURCE), probes(geo / "GSE119314_series_matrix.txt.gz")
    for (name, stamp), expected in zip(FILES.items(), (m, v), strict=True):
        f = folder / (name + "_non-normalized.txt.gz")
        if fit.a.cd.stamp(f) != stamp or probes(f) != expected:
            raise ValueError("Different raw probes")
    a = fit.mapped(geo, disarm)

    def mapped(s):
        return set(a.loc[a.index.isin(s)])

    core = panel()
    same = mapped(m & v)
    different = mapped(m ^ v)
    out = pd.DataFrame({"gene": core})
    out["available"] = out.gene.isin(same)
    out["identical_probes"] = out.available & ~out.gene.isin(different)
    if set(out.gene[~out.available]) != {"COX7A2", "DSCR4", "IFI16", "TELO2"}:
        raise ValueError("Missing gene set")
    sizes = (len(m), len(v), len(m & v), len(same), int(out.identical_probes.sum()))
    if sizes != (47287, 47231, 47195, 20532, 16608):
        raise ValueError(f"Coverage {sizes}")
    if same != mapped(m) & mapped(v):
        raise ValueError("Mismatched mapping")
    return out, sorted(same)


def coefficients(columns, common):
    """Every comparison is linear in properly standardized similarities."""
    e = pd.DataFrame(np.eye(len(columns)), index=columns)
    rows = []
    signals = []
    for group in GROUPS:

        def series(rule, k="mac", g=group):
            return e.loc[g + "-" + k + "_" + rule].to_numpy()

        for method in METHODS:
            value = series(method)
            sep = value - series(method, "steroid")
            tests = {"match": value, "vs steroid": sep, "steroid": value - sep}
            if common:
                tests.update(
                    {
                        "vs airway": value - e.loc["azm_" + method].to_numpy(),
                        "vs budesonide": value - e.loc["add_" + method].to_numpy(),
                    }
                )
            if method == PG:
                for ctrl in [RAW, MAP]:
                    v = series(ctrl)
                    tests[f"match gain over {ctrl}"] = value - v
                    tests[f"separation gain over {ctrl}"] = sep - (
                        v - series(ctrl, "steroid")
                    )
            for test, h in tests.items():
                rows.append({"group": group, "rule": method, "test": test})
                signals.append(h)
    return pd.DataFrame(rows), np.column_stack(signals)


def results(tab, items, coeff, x, tx, blocks, draws, meta):
    if not tab.index.equals(x.columns):
        raise ValueError("Gene order")
    w, leave, boot, _ = draws
    axes = tab.to_numpy(float)
    y = x.to_numpy(float)
    if not np.isfinite(y).all() or not np.isfinite(axes).all():
        raise ValueError("Missing comparison")
    _, r, calc, z = estimate(y, w, axes)
    dist = calc(boot) @ coeff
    lower, upper = span(dist)
    drop = calc(leave) @ coeff
    target = w @ y
    genes = deletion(target, axes).T @ coeff
    count, n = az.exact(z @ coeff, tx, blocks)

    # Check the treated and placebo changes separately. These are descriptive.
    def side(v):
        if not v.any():
            raise ValueError("Empty arm")
        return calc(v / v.sum()) @ coeff

    return items.assign(
        **meta,
        features=len(tab),
        treated=int(tx.sum()),
        control=int((~tx).sum()),
        score=r @ coeff,
        low=lower,
        high=upper,
        p=count / n,
        assignments=n,
        drop_person_min=drop.min(0),
        drop_person_max=drop.max(0),
        drop_gene_min=genes.min(0),
        drop_gene_max=genes.max(0),
        treated_alone=side(np.maximum(0.0, w)),
        control_alone=side(np.maximum(0.0, -w)),
    )


def sources(frozen, prior, genes, common):
    d = frozen.loc[genes]
    if common:
        keys = [k + "_" + m for k in ["add", "azm"] for m in METHODS]
        d = d.join(prior.loc[genes, keys], validate="one_to_one")
    if d.isna().any().any() or not d.index.is_unique:
        raise ValueError("Missing drug")
    return d


def trial(geo, disarm, lab, prior, aligned, full):
    rows = []
    comparisons = []
    cols = aligned.gene[aligned.available].tolist()
    reduced = aligned.gene[aligned.identical_probes].tolist()
    previous = []
    detailed = None
    for q, (tx, blocks), _ in az.cases(geo, disarm / fit.NAMES):
        for name, genes in [
            ("intersection", cols),
            ("identical", reduced),
            ("same array", full),
        ]:
            if name == "same array" and set(genes) != set(lab.index):
                raise ValueError("Incomplete mapping")
            t = sources(lab, prior, genes, name != "same array")
            info, c = coefficients(t.columns, name != "same array")
            details = {"tissue": q.key, "subset": q.subset, "panel": name}
            row = results(t, info, c, q.data[genes], tx, blocks, q.draws, details)
            rows.append(row)
            if name != "same array":
                old = mt.single(q, genes, t, {})[0].set_index("rule")
                old = old.loc[["azm_" + m for m in METHODS]]
                original = pd.read_csv(mf.OUT / "trial.csv")
                u = original[
                    (original.key == q.key)
                    & (original.subset == q.subset)
                    & (original.panel == "common")
                ].set_index("rule", verify_integrity=True)
                for method in METHODS:
                    oldscore = u.loc[method, "correct"]
                    newscore = old.loc["azm_" + method, "score"]
                    previous.append(
                        dict(
                            **details,
                            rule=method,
                            original=oldscore,
                            matched=newscore,
                            change=newscore - oldscore,
                        )
                    )
                if (
                    name == "intersection"
                    and q.key == "Sputum"
                    and q.subset == az.UNADJ
                ):
                    detailed = unit(q.draws[0] @ q.data[genes].to_numpy(float))
                # Compare the two cell models directly in both source groups.
                for g in GROUPS:
                    for method in CORE:

                        def values(k, a=method, tab=t):
                            return unit(tab[k + "_" + a].to_numpy(float))

                        mac = values(g + "-mac")
                        comparisons.append(
                            dict(
                                **details,
                                group=g,
                                rule=method,
                                macrophage_airway=mac @ values("azm"),
                                macrophage_steroid=mac @ values(g + "-steroid"),
                                between_groups=mac
                                @ values(("cf" if g == "other" else "other") + "-mac"),
                            )
                        )
    if detailed is None:
        raise ValueError("No primary contrast")
    return (
        pd.concat(rows, ignore_index=True),
        pd.DataFrame(comparisons).drop(columns=["tissue", "subset"]).drop_duplicates(),
        detailed,
        pd.DataFrame(previous),
    )


def lab_omissions(x, epith, lab, prior, change, genes):
    # Match one paired culture donor deletion across both immune treatments.
    # A donor from the other study has no cross-lab link.
    hold = pred.per_person(x)
    earlier_fits = mt.donor_predictions(epith)["azm"]
    out = []
    for group in GROUPS:
        for method in CORE:

            def cosine(table, k, rule=method):
                return unit(table.loc[genes, k + "_" + rule].to_numpy(float)) @ change

            key = group + "-mac"
            steroid = group + "-steroid"
            idx = pd.Index(x[0].genes).get_indexer(genes)
            if idx.min() < 0 or any(not np.array_equal(p.genes, x[0].genes) for p in x):
                raise ValueError("Gene order")
            raw = cosine(prior, "azm")
            for who in PEOPLE:
                a = unit(hold[key, who][method][idx]) @ change
                b = unit(hold[steroid, who][method][idx]) @ change
                out.append(
                    {
                        "group": group,
                        "rule": method,
                        "lab": "immune",
                        "omit": who,
                        "match": a,
                        "vs_steroid": a - b,
                        "vs_airway": a - raw,
                    }
                )
            for who, bank in enumerate(earlier_fits, 1):
                v = cosine(lab, key)
                r = unit(bank.loc[genes, method].to_numpy(float)) @ change
                out.append(
                    {
                        "group": group,
                        "rule": method,
                        "lab": "airway",
                        "omit": who,
                        "match": v,
                        "vs_steroid": v - cosine(lab, steroid),
                        "vs_airway": v - r,
                    }
                )
    return pd.DataFrame(out)


def same_probes(folder, geo, disarm):
    # Use the original trial visit metadata to compare unchanged platform identifiers.
    raw = fit.read(folder, geo, disarm)
    with gzip.open(geo / (az.ID + "_series_matrix.txt.gz"), "rt") as f:
        for r in csv.reader(f, delimiter="\t"):
            if not r:
                continue
            if r[0] == "!Sample_title":
                titles = r[1:]
            if r[0] == "!series_matrix_table_begin":
                break
        trial = pd.read_csv(
            f, sep="\t", index_col=0, comment="!", float_precision="round_trip"
        )
    common = trial.index.intersection(raw.index, sort=False)
    if not common.is_unique or len(common) != 47195 or trial.shape[1] != len(titles):
        raise ValueError("Probe alignment")
    tab = pd.DataFrame(
        [az.SAMPLE.fullmatch(s).groups() for s in titles],
        columns=["chip", "tissue", "arm", "visit", "person"],
    )
    tab["id"] = trial.columns
    rows = []
    axes = {}
    for p in fit.pairs(raw.loc[common].T):
        axes[p.name] = p.delta().mean(0)
    d = pd.DataFrame(axes, index=common)
    info = []
    c = []
    for g in GROUPS:
        k = d.columns.get_loc(g + "-mac")
        j = d.columns.get_loc(g + "-steroid")
        eye = np.eye(len(d.columns))
        for test, v in [
            ("match", eye[k]),
            ("vs steroid", eye[k] - eye[j]),
            ("steroid", eye[j]),
        ]:
            info.append({"group": g, "rule": RAW, "test": test})
            c.append(v)
    data, _ = az.load(geo, disarm / fit.NAMES)
    for tissue, (orig, tx, chip) in data.items():
        pairs = (
            tab[tab.tissue == tissue]
            .pivot(index=["person", "arm", "chip"], columns="visit", values="id")
            .reset_index()
        )
        np.testing.assert_array_equal(tx, pairs.arm.eq("Azithromycin"))
        np.testing.assert_array_equal(chip, pairs.chip)
        y = trial.T
        x = (
            y.loc[pairs["Post-treatment"]].to_numpy()
            - y.loc[pairs.Pretreatment].to_numpy()
        )
        if not np.isfinite(x).all():
            raise ValueError("Nonfinite probe data")
        # Recreate the exact aggregated trial matrix, independently checking visit pairing.
        verify, _ = fit.d.collapse(
            pd.DataFrame(x.T, index=y.columns), fit.mapped(geo, disarm)
        )
        np.testing.assert_allclose(
            verify.to_numpy(), orig.to_numpy(), rtol=0, atol=1.0e-11
        )
        for label, block in [(az.UNADJ, np.zeros(len(tx), int)), (az.ADJ, chip)]:
            meta = {"tissue": tissue, "subset": label, "panel": "same probes"}
            rows.append(
                results(
                    d,
                    pd.DataFrame(info),
                    np.column_stack(c),
                    pd.DataFrame(x, columns=y.columns).loc[:, common],
                    tx,
                    block,
                    az.weights(tx, block),
                    meta,
                )
            )
    return pd.concat(rows, ignore_index=True)


def judge(t):
    b = t[
        (t.group == "other")
        & (t.tissue == "Sputum")
        & (t.subset == az.UNADJ)
        & (t.panel == "intersection")
    ]
    y = b.set_index(["rule", "test"], verify_integrity=True).low
    status = {
        rule: all(y[rule, z] > 0 for z in ("match", "vs steroid", "vs airway"))
        for rule in METHODS
    }
    z = pd.read_csv(ROOT / "summary.csv")
    internal = (
        z[(z.group == "other") & (z.drug == "mac")]
        .set_index("rule", verify_integrity=True)
        .mse
    )
    culture = all(internal[PG] < internal[m] for m in [MAP, RAW])
    advantage = {
        m: all(y[PG, f"{k} gain over {m}"] > 0 for k in ("match", "separation"))
        for m in [MAP, RAW]
    }
    return {
        "original": "unavailable",
        "missing": 4,
        "exploratory_transfer": status,
        "advantage": advantage,
        "culture": culture,
        "exploratory_credit": status[PG] and culture and all(advantage.values()),
        "laboratory": fit.a.cd.stamp(ROOT / "lock.json"),
    }


def run(folder, geo, disarm, epith, check):
    pred.lock()
    pairs = fit.prepare(folder, geo, disarm)
    fit.lock(pairs)
    lab = pd.read_csv(
        ROOT / "lab.csv.gz", index_col="gene", float_precision="round_trip"
    )
    prior = earlier.read("lab.csv.gz")
    aligned, full = coverage(folder, geo, disarm)
    table, compare, target, changes = trial(geo, disarm, lab, prior, aligned, full)
    donor = lab_omissions(
        pairs, epith, lab, prior, target, aligned.gene[aligned.available].tolist()
    )
    detail = pd.concat([table, same_probes(folder, geo, disarm)], ignore_index=True)
    if (
        detail.duplicated(["group", "rule", "test", "tissue", "subset", "panel"]).any()
        or detail.isna().any().any()
    ):
        raise ValueError("Incomplete comparisons")
    decision = judge(detail)
    for k, t in [
        ("availability.csv", aligned),
        ("changes.csv", changes),
        ("trial.csv", detail),
        ("donor.csv", donor),
        ("sources.csv", compare),
        ("decision.json", decision),
    ]:
        save(k, t, check)
    print(len(detail), decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["folder", "az", "disarm", "epith"]:
        p.add_argument(k, type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.folder, args.az, args.disarm, args.epith, args.check)
