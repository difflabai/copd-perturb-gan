"""Grade frozen airway and drug response scores. Export aggregate results only."""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_compare as c
    import inhaler_profiles as p
    from inhaler_profiles import (
        HERE,
        MAIN,
        ROOT,
        P,
        a,
        ds,
        healthy,
        publish,
        read,
        stamp,
    )
require_local(p, c)
PRE = "11b2d45cec70433350dbf1955784bab816ea2022"
FILES = [
    "airway.csv",
    "differences.csv",
    "drug_pairs.csv",
    "drug_differences.csv",
    "ranks.csv",
    "transfer.csv",
    "bounds.csv",
    "omissions.csv",
    "coverage.csv",
]
PATIENT = "DISARM"
CROSS = "Healthy"
SIMPLE = [a.PG, a.RAW, a.MAP]
PRIMARY = "ParticleGAN · all · both · none"


def inputs(folder, control):
    m, small, fixed = ds.load(folder, True)
    raw = pd.read_csv(
        folder / ds.COUNT, sep=" ", index_col=0, float_precision="round_trip"
    )
    h = pd.read_csv(folder / ds.MAP, sep="\t", dtype=str, keep_default_na=False)
    u = h[h.status.eq("Approved") & h.ensembl_gene_id.ne("")]
    names = (
        u[~u.duplicated("ensembl_gene_id", keep=False)]
        .set_index("ensembl_gene_id")
        .symbol
    )
    raw.index = raw.index.str.split(".", regex=False).str[0].map(names)
    use = m.treatment.isin([ds.MAIN, ds.FOR])
    drugs = m[use].treatment.eq(ds.MAIN).to_numpy()
    former = m[use].smoking_status_pre.eq(ds.SMOKING[1]).to_numpy()
    stable = m.loc[use, "stable"].to_numpy()
    if (len(drugs), drugs.sum(), former.sum(), stable.sum()) != (36, 16, 20, 34):
        raise ValueError("People changed")
    trial = {}
    total = raw.sum()
    original = read(p.ts.OTHER / "trial_effects.csv.gz")
    for scale, level in [("original", 10000), ("million", 1000000)]:
        x = np.log1p(raw * level / total).groupby(level=0).mean()
        y = pd.DataFrame(
            (x[m.index_post].to_numpy() - x[m.index_pre].to_numpy()).T, columns=x.index
        )
        np.testing.assert_allclose(y[fixed.index], small[scale], rtol=1e-13, atol=1e-13)
        trial[scale] = y.loc[use.to_numpy()].reset_index(drop=True)
    w = c.effects(len(drugs), c.pattern(former, drugs))[0]
    p.ts.verify_effect(trial["original"], w, original[original.group.eq(ds.MAIN)])
    meta, x = healthy.study(control, True)
    people, acute = healthy.pairs(meta, x, "treatment", "Placebo", "Budesonide")
    if not people.id.is_unique or len(acute) != 11 or not acute.columns.is_unique:
        raise ValueError("Unpaired crossover")
    known = read(p.ts.OTHER / "changes.csv.gz")
    check = known[known.key.eq("budesonide_6h")].set_index(
        "gene", verify_integrity=True
    )
    np.testing.assert_allclose(
        acute[check.index].mean(), check.delta, rtol=0, atol=1e-11
    )
    return trial, drugs, former, stable, acute


def add_missing_status(folder, table):
    """Narrow the worst-case bounds only where an actual baseline was recorded."""
    with gzip.open(folder / ds.META, "rt") as stream:
        fields = [
            r[1:]
            for r in csv.reader(stream, delimiter="\t")
            if r and r[0] == "!Sample_characteristics_ch1"
        ]
    m = pd.DataFrame(
        {t[0].split(": ")[0]: [v.split(": ")[1] for v in t] for t in fields}
    )
    single = m[~m.subject.duplicated(keep=False)]
    ok = np.ones(len(table), bool)
    for field, arm in [("treated", ds.MAIN), ("control", ds.FOR)]:
        only = single[single.treatment == arm]
        if not table[field + "_missing"].eq(len(only)).all():
            raise ValueError("Uncounted missing visit")
        baseline = only.loc[only.timepoint == "pre-treatment", "smoking_status"]
        n = int(baseline.eq(ds.SMOKING[1]).sum())
        unknown = len(only) - int(baseline.isin(ds.SMOKING).sum())
        ok &= table[field + "_former"].between(n, n + unknown).to_numpy()
    if not ok.any():
        raise ValueError("No compatible allocation")
    return table.assign(consistent_with_baseline=ok)


def adverse_omissions(z, d):
    results = []
    for group, (a, b, *_) in d.items():
        x = z[a, None] - z[b]
        wins = (x > 0) + 0.5 * (x == 0)
        for sub, axis, n in [("active", 1, len(b)), ("control", 0, len(a))]:
            values = (wins.sum() - wins.sum(axis)) / (wins.size - n)
            results.append(
                {
                    "group": group,
                    "removed": sub,
                    "n": len(values),
                    "minimum": values.min(),
                    "maximum": values.max(),
                }
            )
    return results


def airway(axes, y, treat, former, design, weights, header):
    meta = axes.iloc[:, :4]
    methods = meta.agg(" · ".join, axis=1).to_list()
    v = axes.iloc[:, 4:]
    x = y[v.columns].to_numpy(float)
    z = x @ v.to_numpy().T
    gain = []
    for method in SIMPLE:
        main = methods.index(method + " · all · both · none")
        left = methods.index(method + " · all · current · none")
        right = methods.index(method + " · all · former · none")
        vmatch = np.where(former, z[:, right], z[:, left])
        gain.append((len(methods), main))
        methods.append(method + " · all · matched · none")
        z = np.column_stack((z, vmatch))
    primary = methods.index(PRIMARY)
    for other in [a.RAW, a.MAP]:
        for tag in ["both", "matched"]:
            gain.append(
                (
                    methods.index(a.PG + " · all · " + tag + " · none"),
                    methods.index(other + " · all · " + tag + " · none"),
                )
            )
    table, paired = c.results(header, methods, z, treat, former, design, gain)
    for match in (True, False):
        i = methods.index(
            a.PG + " · all · " + ("matched" if match else "both") + " · none"
        )
        point = weights[0] @ z[:, i]
        recorded = table[
            (table.method == methods[i]) & (table.group == "balanced")
        ].change.item()
        np.testing.assert_allclose(point, recorded, rtol=0, atol=1e-11)
    if header == {"selection": "all", "scale": "original"}:
        u = a.a.read("treatment.csv.gz")
        old = u[
            (u.key == ds.MAIN)
            & (u.panel.astype(str) == "861")
            & (u.subset == "stratified")
            & (u["size"] == "all")
            & (u.smoking == "both")
        ]
        keep = old[old.method.isin(SIMPLE)]
        if len(keep) != 3:
            raise ValueError("Missing primary comparator")
        for row in keep.itertuples():
            j = methods.index(row.method + " · all · both · none")
            value = c.align(x, v.iloc[[j]].to_numpy(), *weights)[0].item()
            np.testing.assert_allclose(
                [value, weights[0] @ z[:, j]],
                [row.score, row.projection],
                atol=1e-11,
                rtol=0,
            )
    return table, paired, z[:, primary]


def profile_table(
    genes,
    items,
    names,
    x,
    header,
    weights,
    design=None,
    treat=None,
    former=None,
    template=None,
    bank=None,
):
    comparisons = []
    changes = []
    ranks = []
    transfer = []
    methods = list(names.name)
    keys = list(names.key)
    mid = keys.index(MAIN)
    mol = {}
    for state in p.VIEWS:
        part = (
            items[items.state == state]
            .set_index("key", verify_integrity=True)
            .loc[keys, genes]
        )
        v = a.unit(part.to_numpy(float))
        scores = x @ v.T
        mol[state] = scores[:, mid]
        obs, draws, leave = c.align(x, v, *weights)
        lo, hi = c.intervals(draws)
        rank = np.argsort(np.lexsort((keys, -obs))) + 1
        ahead = (leave[:, :, None] > leave[:, None, :]).sum(1) + 1
        for i, drug in enumerate(methods):
            best = np.delete(draws, i, axis=1).max(1)
            wins = draws[:, i] > best
            runner = np.delete(obs, i).max()
            gap = draws[:, i] - best
            bounds = c.intervals(gap)
            ranks.append(
                dict(
                    **header,
                    state=state,
                    drug=drug,
                    genes=len(genes),
                    cosine=obs[i],
                    low=lo[i],
                    high=hi[i],
                    rank=int(rank[i]),
                    margin=obs[i] - runner,
                    margin_low=bounds[0],
                    margin_high=bounds[1],
                    unique_best=bool(obs[i] > runner),
                    top_rate=wins.mean(),
                    omit_best=ahead[:, i].min(),
                    omit_worst=ahead[:, i].max(),
                    omit_top=int(
                        (leave[:, i] > np.delete(leave, i, axis=1).max(1)).sum()
                    ),
                    omit_n=len(x),
                    positive=int((scores[:, i] > 0).sum()) if design is None else None,
                )
            )
    if design is not None:
        for m in SIMPLE:
            mol["airway_" + m] = x @ a.decode(bank, m, "all", genes)
        healthy_direction = a.unit(template[genes].mean(axis=0).to_numpy())
        mol["healthy_average"] = x @ healthy_direction
        mat = np.column_stack(list(mol.values()))
        ref = [(0, j) for j in range(1, len(mol))]
        t, v = c.results(header, list(mol), mat, treat, former, design, ref)
        comparisons.append(t)
        changes.append(v)
        shift, boot, _ = c.align(x, healthy_direction[None, :], *weights)
        lo, hi = c.intervals(boot)
        transfer.append(
            dict(
                **header,
                method="healthy_average",
                genes=len(genes),
                cosine=shift[0],
                low=lo[0],
                high=hi[0],
            )
        )
    return comparisons, changes, ranks, transfer


def evaluate(folder, control):
    axes, items, coverage, names = p.frozen()
    bank = a.read()
    trial, treated, former, stable, acute = inputs(folder, control)
    common = coverage[
        coverage.gene.isin(acute)
        & coverage.gene.isin(trial["original"])
        & coverage.gene.isin(bank[0])
    ]
    panels = {
        "all": common.gene.to_list(),
        "small": common.loc[common.small, "gene"].to_list(),
    }
    if len(panels["all"]) < 6000 or len(panels["small"]) < 600:
        raise ValueError("Shorter comparison")
    recorded = []
    for tag, q in panels.items():
        for k in q:
            recorded.append({"panel": tag, "gene": k})
    people = []
    diffs = []
    pairs = []
    contrasts = []
    ranks = []
    transfer = []
    omissions = []
    bounds = []
    for selection, mask in [("all", np.ones(len(treated), bool)), ("stable", stable)]:
        tx = treated[mask]
        sub = former[mask]
        design = c.pattern(sub, tx)
        weights = c.effects(len(tx), design)
        for scale, t in trial.items():
            y = t.loc[mask]
            header = {"selection": selection, "scale": scale}
            tab, comp, z = airway(axes, y, tx, sub, design, weights, header)
            people.append(tab)
            diffs.append(comp)
            omissions.extend(
                dict(**header, **row) for row in adverse_omissions(z, design)
            )
            if selection == "all":
                bounds.append(c.bounds(z, design).assign(scale=scale))
            for tag, genes in panels.items():
                meta = dict(**header, study=PATIENT, panel=tag)
                q, s, o, m = profile_table(
                    genes,
                    items,
                    names,
                    y[genes].to_numpy(),
                    meta,
                    weights,
                    design,
                    tx,
                    sub,
                    acute,
                    bank,
                )
                pairs.extend(q)
                contrasts.extend(s)
                ranks.extend(o)
                transfer.extend(m)
    n = len(acute)
    draws = (
        np.full(n, 1 / n),
        c.weights(n, np.random.default_rng(c.SEED)),
        (1 - np.eye(n)) / (n - 1),
    )
    for tag, genes in panels.items():
        meta = {"selection": "all", "scale": "original", "study": CROSS, "panel": tag}
        ranks.extend(
            profile_table(genes, items, names, acute[genes].to_numpy(), meta, draws)[2]
        )
    return [
        pd.concat(people),
        pd.concat(diffs),
        pd.concat(pairs),
        pd.concat(contrasts),
        pd.DataFrame(ranks),
        pd.DataFrame(transfer),
        add_missing_status(folder, pd.concat(bounds)),
        pd.DataFrame(omissions),
        pd.DataFrame(recorded),
    ]


def decision(people, diff, pairs, ranks):
    def main(t):
        return t[(t.selection == "all") & (t.scale == "original")]

    table = people[people.method == PRIMARY]
    x = table[table.group == "difference"]
    if len(x) != 4:
        raise ValueError("Missing groups")
    group = main(x).iloc[0]
    sig = 1 if group.fraction > 0 else -1
    same = all(
        (x[k] * sig > 0).all()
        for k in [
            "fraction",
            "change",
            "omit_min",
            "omit_max",
            "omit_min_mean",
            "omit_max_mean",
        ]
    )
    consistent = bool(
        same and all(group[k] * sig > 0 for k in ["low", "high", "hc3_low", "hc3_high"])
    )
    b = main(table[table.group == "balanced"]).iloc[0]
    delta = main(diff[(diff.group == "balanced") & (diff.method == PRIMARY)])
    if len(delta) != 2:
        raise ValueError("Simple comparisons missing")
    prefer = bool(b.low > 0.5 and delta.low.gt(0).all())
    out = {}
    for state in p.VIEWS:
        m = main(ranks[ranks.state.eq(state) & ranks.drug.eq("budesonide")])
        q = main(
            pairs[pairs.method.eq(state) & pairs.group.isin(["current", "former"])]
        )
        if len(m) != 4 or len(q) != 4:
            raise ValueError("Missing study")
        out[state] = bool(
            m.unique_best.all()
            and m.top_rate.ge(0.8).all()
            and m.loc[m.study == CROSS, "positive"].ge(8).all()
            and q.change.gt(0).all()
        )
    return {"smoking": consistent, "prefer_particle": prefer, "identify": out}


def receipt():
    files = [
        P / "lock.json",
        HERE / "inhaler_analysis.py",
        HERE / "inhaler_compare.py",
        HERE / "treated_score.py",
        HERE / "airway_direction.py",
        HERE / "airway/treatment.csv.gz",
        p.ts.OTHER / "disarm.py",
        p.ts.OTHER / "tissue.py",
        p.ts.OTHER / "visits.csv",
        p.ts.OTHER / "trial_effects.csv.gz",
        p.ts.OTHER / "changes.csv.gz",
        ROOT / "bronchial/sources.py",
        *[P / n for n in FILES],
    ]
    return {str(x.relative_to(ROOT)): stamp(x) for x in files}


def run(folder, control, check):
    if folder and control:
        q = evaluate(folder, control)
        for name, t in zip(FILES, q, strict=True):
            publish(P / name, t, check)
    elif not folder and not control and check:
        p.frozen()
        q = [read(P / n) for n in FILES]
        q[4]["positive"] = pd.to_numeric(q[4]["positive"])
    else:
        raise ValueError("Provide DISARM and crossover folders or --check")
    verdict = decision(q[0], q[1], q[2], q[4])
    publish(P / "decision.json", dict(lock=PRE, inputs=receipt(), **verdict), check)
    print(verdict)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("control", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
