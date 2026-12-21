"""Check whether matching the right molecule depends on a few genes or a narrow set of rivals."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_analysis as u
    from inhaler_analysis import HERE, MAIN, P, a, c, p, publish, read, stamp
require_local(p, u, c)
POST = "55027786ab0a296dd55a242bd24bfeb9b5d320db"
SAL = "CHEMBL1263"
OUT = P / "robustness"
NV = 2000
COUNTS = {
    "DISARM": (16, 20),
    "Healthy": (11, 11),
    "salmeterol_6mo": (14, 37),
    "salmeterol_30mo": (10, 17),
}
FILES = [
    "panel.csv",
    "summary.csv",
    "ranks.csv",
    "genes.csv.gz",
    "concentration.csv",
    "trim.csv",
    "random.csv",
    "subsets.csv.gz",
    "coverage.csv",
]


def predictions():
    _, v, genes, ident = p.frozen()
    f = p.cr.r.f
    keys, tissue, vals = f.frozen()
    panel = f.inputs()[0]
    if list(keys) != ["blank", *panel.key] or not tissue.gene.equals(genes.gene):
        raise ValueError("Unmatched gene set")
    extra = panel[ident.columns]
    shared = ident.merge(extra, on="key", suffixes=("_a", "_b"), validate="1:1")
    for k in ["name", "um", "inchikey"]:
        if not shared[k + "_a"].eq(shared[k + "_b"]).all():
            raise ValueError("Changed molecule")
    full = pd.concat([ident, extra[~extra.key.isin(ident.key)]], ignore_index=True)
    if (
        len(full) != 29
        or not full.key.is_unique
        or not full.inchikey.is_unique
        or not full.um.eq(1).all()
        or full.set_index("key").loc[SAL, "name"] != "salmeterol"
    ):
        raise ValueError("Panel changed")
    vectors = {}
    for state in p.STATES:
        raw = p.cr.r.by_position(vals[state])["balanced"]
        older = pd.DataFrame(raw, index=panel.key, columns=genes.gene)
        nine = v[v.state.eq(state)].set_index("key", verify_integrity=True)[genes.gene]
        np.testing.assert_array_equal(older.loc[shared.key], nine.loc[shared.key])
        combined = pd.concat([nine, older[~older.index.isin(nine.index)]]).loc[full.key]
        vectors[state] = combined
    return full, vectors


def trial_draws(treat):
    n = len(treat)
    rng = np.random.default_rng(c.SEED)
    boot = np.zeros((c.N, n))
    point = np.zeros(n)
    omit = np.zeros((n, n))
    for flag, s in [(True, 1), (False, -1)]:
        idx = np.flatnonzero(treat == flag)
        point[idx] = s / len(idx)
        boot[:, idx] = s * c.weights(len(idx), rng)
        omit[:, idx] = point[idx]
        omit[np.ix_(idx, idx)] = s * (1 - np.eye(len(idx))) / (len(idx) - 1)
    for arr in [point, boot, omit]:
        np.testing.assert_allclose(np.abs(arr).sum(axis=-1), 2, atol=1e-12)
        np.testing.assert_allclose(arr.sum(axis=-1), 0, atol=1e-12)
    return point, boot, omit


def contrasts(folder, control):
    trial, treated, former, _, acute = u.inputs(folder, control)
    weights = c.effects(len(treated), c.pattern(former, treated))
    n = len(acute)
    draws = (
        np.full(n, 1 / n),
        c.weights(n, np.random.default_rng(c.SEED)),
        (1 - np.eye(n)) / (n - 1),
    )
    out = {u.PATIENT: (trial["original"], weights, MAIN), u.CROSS: (acute, draws, MAIN)}
    original = read(p.ts.OTHER / "changes.csv.gz")
    for key, series, _, _, _, y, flags, info in p.ts.studies.datasets(control):
        if key not in ("salmeterol_6mo", "salmeterol_30mo"):
            continue
        if (int(flags.sum()), int((~flags).sum())) != COUNTS[
            key
        ] or series != "GSE36221":
            raise ValueError("Missing visits")
        draws = trial_draws(flags)
        p.ts.verify_effect(y, draws[0], original[original.key.eq(key)])
        out[key] = (y, draws, SAL)
    if set(out) != set(COUNTS):
        raise ValueError("Missing clinical trial")
    return out


def remove(x, v):
    # Exact deletion with means and lengths recomputed for every remaining panel.
    sx = a.unit(x)
    sv = a.unit(v)
    n = len(x)
    m = n / (n - 1)
    den = (1 - m * sx**2) * (1 - m * sv**2)
    if np.any(den <= 0):
        raise ValueError("No variation after gene omission")
    return ((sv @ sx)[:, None] - m * sv * sx) / np.sqrt(den)


def explain(study, state, panel, genes, x, v, names, index):
    meta = {"study": study, "state": state, "panel": panel}
    b = a.unit(x)
    y = a.unit(v)
    effect = b * y[index]
    weight = np.abs(effect) / np.abs(effect).sum()
    score = remove(x, v)
    rank = 1 + np.sum(score > score[index], axis=0)
    current = y @ b
    margin = score[index] - np.delete(score, index, axis=0).max(axis=0)
    order = np.argsort(-weight, kind="stable")
    tab = pd.DataFrame(
        dict(
            **meta,
            gene=genes,
            product=effect,
            absolute_share=weight,
            contribution_rank=1 + np.argsort(order),
            after=score[index],
            change=score[index] - current[index],
            rank=rank,
            margin=margin,
            first=np.asarray(names)[np.argmax(score, axis=0)],
        )
    )
    biggest = np.argmax(np.abs(tab.change.to_numpy()))
    result = dict(
        **meta,
        genes=len(genes),
        effective=1 / (weight @ weight),
        first_share=weight[order[0]],
        top5_share=weight[order[:5]].sum(),
        top10_share=weight[order[:10]].sum(),
        positive=genes[effect.argmax()],
        negative=genes[effect.argmin()],
        strongest=genes[biggest],
        max_change=tab.change.iat[biggest],
        best_rank=int(rank.min()),
        worst_rank=int(rank.max()),
        top=int((margin > 0).sum()),
    )
    return result, tab


def identity(x, z, draws, which, names):
    y = a.unit(z)
    values, b, omit = c.align(x, y, *draws)
    lo, hi = c.intervals(b)
    mask = np.arange(len(names)) != which
    diff = b[:, which] - b[:, mask].max(axis=1)
    low, high = c.intervals(diff)
    top = values[which] - values[mask].max()
    left = omit[:, which] - omit[:, mask].max(axis=1)
    ranks = np.argsort(np.lexsort((names.key.to_numpy(), -values))) + 1
    winner = np.argmin(ranks)
    mean = draws[0] @ x
    drop = remove(mean, z)
    leave = drop[which] - drop[mask].max(axis=0)
    result = {
        "cosine": values[which],
        "low": lo[which],
        "high": hi[which],
        "rank": ranks[which],
        "first": names.name.iloc[winner],
        "margin": top,
        "margin_low": low,
        "margin_high": high,
        "top_rate": (diff > 0).mean(),
        "omit_people_top": (left > 0).sum(),
        "people": len(x),
        "omit_genes_top": (leave > 0).sum(),
        "genes": x.shape[1],
    }
    passed = bool(
        values[which] > 0
        and top > 0
        and (diff > 0).mean() >= 0.8
        and (left > 0).all()
        and (leave > 0).all()
    )
    result["passed"] = passed
    full = pd.DataFrame(
        {"drug": names.name, "cosine": values, "low": lo, "high": hi, "rank": ranks}
    )
    return result, full


def resample(x, z, samples):
    stats = []
    for chunk in np.array_split(samples, 40):
        y = a.unit(x[chunk])
        v = a.unit(z[:, chunk])
        stats.append((y * v).sum(-1))
    return np.concatenate(stats, axis=1)


def diagnostic(genes, small, contexts, state, profiles, names, draws):
    tables = []
    measures = []
    trim = []
    random = []
    records = []
    index = names.key.tolist().index(MAIN)
    mask = genes.isin(small)
    z = profiles.loc[names.key, genes].to_numpy()
    for study in [u.PATIENT, u.CROSS]:
        x, w, _ = contexts[study]
        vec = w[0] @ x[genes].to_numpy()
        for label, use in [
            ("all", np.ones(len(genes), bool)),
            ("small", mask),
            ("extra", ~mask),
        ]:
            result, table = explain(
                study, state, label, genes[use], vec[use], z[:, use], names.name, index
            )
            measures.append(result)
            tables.append(table)
            for other in [u.PATIENT, u.CROSS]:
                ctrl, m, _ = contexts[other]
                change = m[0] @ ctrl[genes[use]].to_numpy()
                for k in [0, 1, 5, 10, 25, 100]:
                    keep = table.contribution_rank.to_numpy() > k
                    score = a.unit(z[:, use][:, keep]) @ a.unit(change[keep])
                    trim.append(
                        {
                            "study": study,
                            "applied": other,
                            "panel": label,
                            "state": state,
                            "removed": k,
                            "remaining": keep.sum(),
                            "cosine": score[index],
                            "rank": 1 + int((score > score[index]).sum()),
                            "first": names.name.iloc[score.argmax()],
                        }
                    )
        scores = resample(vec, z, draws)
        ranks = (scores > scores[index]).sum(0) + 1
        ids = np.argmax(scores, axis=0)
        true_small = a.unit(z[:, mask]) @ a.unit(vec[mask])
        records.append(
            pd.DataFrame(
                {
                    "study": study,
                    "state": state,
                    "draw": np.arange(len(draws)),
                    "rank": ranks,
                    "cosine": scores[index],
                    "first": names.name.to_numpy()[ids],
                }
            )
        )
        random.append(
            {
                "study": study,
                "state": state,
                "n": len(draws),
                "size": int(mask.sum()),
                "rank_mean": ranks.mean(),
                "first": int((ranks == 1).sum()),
                "last": int((ranks == len(names)).sum()),
                "cosine_low": np.quantile(scores[index], 0.025),
                "cosine_high": np.quantile(scores[index], 0.975),
                "at_most_small": int((scores[index] <= true_small[index]).sum()),
            }
        )
    return measures, tables, trim, random, records


def evaluate(folder, control):
    panel, vectors = predictions()
    data = contrasts(folder, control)
    cov = read(P / "coverage.csv")
    genes = pd.Index(cov[cov.panel.eq("all")].gene)
    small = pd.Index(cov[cov.panel.eq("small")].gene)
    if (len(genes), len(small)) != (9912, 727) or not small.isin(genes).all():
        raise ValueError("Earlier coverage")
    rng = np.random.default_rng(c.SEED)
    subsets = np.array(
        [rng.choice(len(genes), len(small), replace=False) for _ in range(NV)]
    )
    comparisons = []
    all_scores = []
    mass = []
    terms = []
    trim = []
    varying = []
    random = []
    coverage = []
    originals = read(P / "ranks.csv")
    originals = originals[
        (originals.scale == "original") & (originals.selection == "all")
    ]
    for state, t in vectors.items():
        more, detail, checks, indices, randomness = diagnostic(
            genes, small, data, state, t, panel.iloc[:9], subsets
        )
        mass.extend(more)
        terms.extend(detail)
        trim.extend(checks)
        varying.extend(indices)
        random.extend(randomness)
    available = pd.Index(vectors["generated"].columns)
    for x, _, _ in data.values():
        available = available.intersection(x.columns, sort=False)
    # Restrict all new comparisons to the same genes, including the earlier airway panel.
    shared = {
        "all": genes.intersection(available, sort=False),
        "small": small.intersection(available, sort=False),
    }
    for study, (x, weights, key) in data.items():
        tests = [("common", shared)]
        if key == MAIN:
            tests.append(("prior", {"all": genes, "small": small}))
        for block, groups in tests:
            for tag, g in groups.items():
                if len(g) < (600 if tag == "small" else 6000):
                    raise ValueError("Shorter than expected panel")
                coverage.append(
                    {"study": study, "block": block, "panel": tag, "n": len(g)}
                )
                y = x[g].to_numpy()
                for state, t in vectors.items():
                    v = t[g].to_numpy()
                    for size, adjusted in [(9, False), (29, False), (29, True)]:
                        use = v[:size].copy()
                        if adjusted:
                            use -= v.mean(axis=0)
                        names = panel.iloc[:size]
                        i = names.key.to_list().index(key)
                        main, full = identity(y, use, weights, i, names)
                        meta = {
                            "block": block,
                            "study": study,
                            "panel": tag,
                            "state": state,
                            "n": size,
                            "adjusted": adjusted,
                        }
                        if size == 9 and block == "prior":
                            prior = originals[
                                (originals.study == study)
                                & (originals.panel == tag)
                                & (originals.state == state)
                            ].set_index("drug")
                            for field in ["cosine", "low", "high", "rank"]:
                                np.testing.assert_allclose(
                                    prior.loc[full.drug, field],
                                    full[field],
                                    rtol=0,
                                    atol=1e-11,
                                )
                        comparisons.append(dict(**meta, **main))
                        all_scores.append(full.assign(**meta))
    comp = pd.DataFrame(comparisons)
    return [
        panel,
        comp,
        pd.concat(all_scores),
        pd.concat(terms),
        pd.DataFrame(mass),
        pd.DataFrame(trim),
        pd.DataFrame(varying),
        pd.concat(random),
        pd.DataFrame(coverage),
    ]


def decision(t):
    q = t[(t.n == 29) & (~t.adjusted) & (t.block == "common")]
    if len(q) != 32 or q.duplicated(["study", "panel", "state"]).any():
        raise ValueError("Omitted comparisons")
    return {state: bool(d.passed.all()) for state, d in q.groupby("state")}


def receipt():
    files = [
        HERE / "INHALER_ROBUSTNESS.md",
        HERE / "inhaler_robustness.py",
        P / "decision.json",
        HERE / "second_gene/receipts.json",
        *[OUT / n for n in FILES],
    ]
    return {str(k.relative_to(HERE)): stamp(k) for k in files}


def run(folder, control, check):
    if u.receipt() != json.loads((P / "decision.json").read_text())["inputs"]:
        raise ValueError("Earlier test changed")
    if folder and control:
        result = evaluate(folder, control)
        for name, t in zip(FILES, result, strict=True):
            publish(OUT / name, t, check)
    elif not folder and not control and check:
        p.frozen()
        result = [read(OUT / k) for k in FILES]
    else:
        raise ValueError("Supply both folders")
    verdict = decision(result[1])
    publish(
        OUT / "decision.json",
        {"lock": POST, "inputs": receipt(), "passes": verdict},
        check,
    )
    print(verdict)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("control", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
