"""Compare locked laboratory directions on the same patients, genes and assignments."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import airway_direction as ad
import airway_trial as az
import cilia_trial as ct
import matched_predict as pred
from matched_predict import CORE, EARLY, MAP, OUT, PG, RAW, SHORT, a, d, fit, save, unit

B = "FOR/BUD"
A = "Sputum"
C = "budesonide_6h"
F = "fluticasone_6mo"
S = "salmeterol_6mo"
PRIMARY = {B: "stratified", A: "everyone"}
PAIRED = (PG, RAW, MAP, SHORT, EARLY, *pred.GEN, *pred.SEPARATE)
PANELS = ("common", "861")


def shared(views, minimum):
    it = iter(views)
    genes = pd.Index(next(it))
    for v in it:
        genes = genes.intersection(v, sort=False)
    if len(genes) < minimum or not genes.is_unique or genes.isna().any():
        raise ValueError(f"Only {len(genes)} shared genes")
    return genes.sort_values()


def check_panel(tab, genes):
    y = tab.loc[genes]
    if y.isna().any().any() or not y.index.is_unique or not y.columns.is_unique:
        raise ValueError("Missing direction")
    return y


def pair_cols(key):
    value = d.BUD if key in [C, F] else d.ADD
    return [
        (f"{value}_{RAW if rule in (SHORT, EARLY) else rule}", f"{d.AZM}_{rule}")
        for rule in PAIRED
    ]


def pair_indices(tab, key):
    j = np.array([[tab.columns.get_loc(k) for k in keys] for keys in pair_cols(key)])
    if key in [A, "Blood"]:
        j = j[:, ::-1]
    return j.T


def span(x):
    return np.quantile(x, [0.025, 0.975], axis=0)


def remove_one(items):
    x = unit(items)
    n = x.shape[-1]
    bias = n / (n - 1)
    ratios = np.sqrt(1.0 - bias * x**2)
    if ratios.min() < 1.0e-10 or not np.isfinite(ratios).all():
        raise ValueError("Single gene determines contrast")
    return x, ratios, bias


def deletion(change, axes):
    q, k, w = remove_one(np.vstack([change, axes.T]))
    x = q[0]
    h = q[1:]
    return ((h @ x)[:, None] - w * (h * x)) / (k[1:] * k[0])


def single(q, genes, tab, info):
    y = check_panel(tab, genes)
    w, leave, boot, _ = q.draws
    if boot is None:
        raise ValueError("Missing draws")
    x = q.data[genes].to_numpy(float)
    projection, r, calc, z = ct.estimate(x, w, y.to_numpy(float))
    b = calc(boot)
    lo, hi = span(b)
    p = calc(leave)
    frame = pd.DataFrame(
        {
            "rule": y.columns,
            "score": r,
            "projection": projection,
            "low": lo,
            "high": hi,
            "omit_min": p.min(0),
            "omit_max": p.max(0),
        }
    ).assign(**info, genes=len(genes))
    return frame, r, z, b, p, x


def donor_predictions(folder):
    result = {}
    for p in fit.pairs(folder):
        omitted = []
        for donor in np.unique(p.donor):
            f = fit.build(p, donor)
            v = pred.supported(f)
            out = {k: v[k] for k in CORE}
            if p.name == d.AZM:
                out[SHORT] = pred.average(p, f.space.train, 24)
            omitted.append(pd.DataFrame(out, index=p.genes))
        result[p.name] = omitted
    return result


def leave_donor(row, key, omitted, tab, v, c):
    # Reuse the fit with exactly that source donor removed. Its other time point
    # leaves as well. The independent culture stays fixed.
    result = []
    labels = [d.ADD, d.AZM]
    if key == A:
        labels = labels[::-1]
    methods = [*CORE, SHORT]
    for role, source in enumerate(labels):
        for donor, x in enumerate(omitted[source], 1):
            for method in methods:
                name = RAW if source == d.ADD and method == SHORT else method
                q = unit(x.loc[tab.index, name].to_numpy(float)) @ v
                slot = PAIRED.index(method)
                right = q if role == 0 else c[0][slot]
                other = c[1][slot] if role == 0 else q
                result.append(
                    {
                        **row,
                        "rule": method,
                        "source": source,
                        "donor": donor,
                        "correct": right,
                        "other": other,
                        "margin": right - other,
                    }
                )
    return result


def tests(alloc, z, w, perm):
    if alloc is not None:
        counts, n = az.exact(z, *alloc)
        return counts / n, n, "exact"
    if perm is None:
        raise ValueError("No assignments")
    counts = 1 + (abs(perm @ z) >= abs(w @ z) - 1.0e-13).sum(0)
    return counts / (1 + len(perm)), len(perm), "random"


def evaluate(q, alloc, tab, genes, info, omitted):
    table = check_panel(tab, genes)
    frame, r, z, b, drop, x = single(q, genes, tab, info)
    w, _, _, perm = q.draws
    i, j = pair_indices(table, q.key)
    v = w @ x
    right, other = r[i], r[j]
    effect = right - other
    dist = b[:, i] - b[:, j]
    lo, hi = span(dist)
    right_lo, right_hi = span(b[:, i])
    dl, du = span(dist[:, [0]] - dist)
    take = drop[:, i] - drop[:, j]
    gene = deletion(v, table.to_numpy(float))
    dg = gene[i] - gene[j]
    if omitted is not None:
        people = leave_donor(info, q.key, omitted, table, unit(v), (right, other))
    else:
        people = []
    p, num, kind = tests(alloc, z[:, i] - z[:, j], w, perm)
    rows = []
    for k, name in enumerate(PAIRED):
        worst = np.argmax(np.abs(dg[k] - effect[k]))
        rows.append(
            {
                **info,
                "genes": len(genes),
                "rule": name,
                "target": table.columns[i[k]],
                "decoy": table.columns[j[k]],
                "correct": right[k],
                "left": right_lo[k],
                "right": right_hi[k],
                "other": other[k],
                "margin": effect[k],
                "low": lo[k],
                "high": hi[k],
                "gain": effect[0] - effect[k],
                "gain_low": dl[k],
                "gain_high": du[k],
                "assignments": num,
                "procedure": kind,
                "p": p[k],
                "drop_patient_min": take[:, k].min(),
                "drop_patient_max": take[:, k].max(),
                "drop_gene_min": dg[k].min(),
                "drop_gene_max": dg[k].max(),
                "strongest_gene": genes[worst],
                "after_removal": dg[k, worst],
            }
        )
    return frame, rows, people


def judge(table):
    x = table[(table.panel == PANELS[0]) & table.primary]
    if len(x) != 2 * len(PAIRED) or x.duplicated(["key", "rule"]).any():
        raise ValueError("Missing primary comparison")
    rows = []
    for name in PAIRED:
        rec = x[x.rule == name]
        rows.append(
            {
                "rule": name,
                "mean_margin": rec.margin.mean(),
                "gain": rec.gain.mean(),
                "both": bool((rec.left > 0).all() and (rec.low > 0).all()),
            }
        )
    # The two study resampling streams share historical seeds. The mean itself
    # is descriptive only. Never make the decision on a pooled margin.
    internal = json.loads((OUT / "decision.json").read_text())
    passes = {k: bool((x[x.rule == k].gain_low > 0).all()) for k in (RAW, MAP)}
    answer = {
        "culture_checks": internal,
        "better": passes,
        "recognized": rows[0]["both"],
    }
    answer["advance"] = bool(
        answer["recognized"]
        and all(passes.values())
        and internal[d.ADD]
        and internal[d.AZM]
    )
    return pd.DataFrame(rows), answer


def contexts(src):
    ev = ct.ev
    d0, _ = ev.axes(ct.c.matrices(src))
    ref = ct.val.average_by_fold(d0, 12)[[RAW, ev.PRIMARY]]
    return ad.read(), ref


def first_row(q):
    return {
        "series": q.series,
        "key": q.key,
        "subset": q.subset,
        "treated": q.n1,
        "control": q.n0,
        "primary": PRIMARY.get(q.key) == q.subset,
    }


def get_cases(src, disarm, trial):
    studies = {}
    for q, alloc in ct.cases(src, disarm, trial):
        if q.key not in [A, "Blood", B, C, F, S]:
            continue
        if (q.key, q.subset) in studies:
            raise ValueError("Duplicate study")
        studies[q.key, q.subset] = q, alloc
    if len(studies) != 12 or not set(PRIMARY.items()).issubset(studies):
        raise ValueError(f"Unexpected study count {list(studies)}")
    return studies


def lab_comparisons(tab, lab):
    base = tab[
        [d.ADD + "_" + RAW, d.BUD + "_" + RAW, d.AZM + "_" + RAW, d.AZM + "_" + SHORT]
    ]
    rows = []
    for measure in lab:
        choices = base.join(lab[[measure]], how="inner").dropna()
        q = unit(choices.to_numpy(float).T)
        for k, col in enumerate(base):
            rows.append(
                {
                    "first": col,
                    "second": measure,
                    "genes": len(choices),
                    "score": q[k] @ q[-1],
                }
            )
    return pd.DataFrame(rows)


def contextual(genes, bank, cilia):
    cols = [f"{k}_{n}" for k in d.KEYS for n in CORE]
    z = shared([genes, bank[0], cilia.index], 500)
    y = pd.DataFrame(
        {f"airway_{n}": ad.decode(bank, n, "all", z) for n in CORE}, index=z
    )
    return z, y.join(cilia.loc[z].add_prefix("maturation_")), cols


def trial_response(q, table, genes, info):
    # Is adding budesonide closer than giving budesonide alone in this study?
    frame, r, _, b, _, _ = single(q, genes, table, info)
    effects = []
    if q.key in (B, C):
        for rule in CORE:
            i, j = (table.columns.get_loc(k + "_" + rule) for k in (d.ADD, d.BUD))
            diff = r[i] - r[j]
            lo, hi = span(b[:, i] - b[:, j])
            effects.append(
                dict(
                    **info,
                    rule=rule,
                    genes=len(genes),
                    add=r[i],
                    alone=r[j],
                    difference=diff,
                    low=lo,
                    high=hi,
                )
            )
    return frame, effects


def run(src, disarm, trial, folder, check):
    pred.lock(True)
    lab = pred.read("lab.csv.gz")
    others = pred.read("controls.csv.gz")
    lines = pred.read("lines.csv.gz")
    arms = get_cases(src, disarm, trial)
    panel = a.read("symbols.csv")
    small = panel.loc[panel.primary, "gene"]
    common = shared(
        [lab.dropna().index, *[arms[case][0].data.columns for case in PRIMARY.items()]],
        5000,
    )
    old = shared([common, small], 500)
    bank, ref = contexts(src)
    omitted = donor_predictions(folder)
    scores = []
    rows = []
    donor = []
    contrasts = []
    index = []
    for (key, subset), (q, alloc) in arms.items():
        info = first_row(q)
        relevant = shared([common, q.data.columns], 5000)
        for mode, genes in zip(
            PANELS, [relevant, shared([relevant, old], 500)], strict=True
        ):
            value = {**info, "panel": mode}
            if key == S:
                scores.append(single(q, genes, lab, value)[0])
                continue
            frame, pairs, leave = evaluate(
                q, alloc, lab, genes, value, omitted if info["primary"] else None
            )
            scores.append(frame)
            rows.extend(pairs)
            donor.extend(leave)
            if info["primary"]:
                index.extend({"study": key, "panel": mode, "gene": k} for k in genes)
        z = shared([relevant, others.dropna().index], 5000)
        x = lab.loc[z].join(others.loc[z])
        q0, delta = trial_response(q, x, z, {**info, "panel": "all cultures"})
        scores.append(q0)
        contrasts.extend(delta)
        l = shared([relevant, lines.index], 500)
        scores.append(
            single(
                q,
                l,
                lab.loc[l].join(lines.loc[l].add_prefix("LINCS_")),
                {**info, "panel": "LINCS"},
            )[0]
        )
        v, y, cols = contextual(relevant, bank, ref)
        scores.append(
            single(q, v, lab.loc[v, cols].join(y), {**info, "panel": "context"})[0]
        )
    table = pd.DataFrame(rows)
    if table.duplicated(["key", "subset", "panel", "rule"]).any():
        raise ValueError("Duplicate result")
    avg, decision = judge(table)
    contents = pd.concat(scores, ignore_index=True)
    if contents.duplicated(["key", "subset", "panel", "rule"]).any():
        raise ValueError("Duplicate comparison")
    decision["inputs"] = a.cd.stamp(OUT / "laboratory.json")
    # Same roster from both studies, without including affiliations or person IDs.
    x = pd.DataFrame(index)
    y = x.pivot_table(
        index="gene", columns="panel", values="study", aggfunc="nunique", fill_value=0
    )
    if not y["common"].eq(2).all() or not y["861"].isin([0, 2]).all():
        raise ValueError("Different primary panels")
    for name, data in [
        ("panels.csv.gz", y.eq(2).reset_index()),
        ("trial.csv", table),
        ("donor.csv", pd.DataFrame(donor)),
        ("means.csv", avg),
        ("scores.csv.gz", contents),
        ("add.csv", pd.DataFrame(contrasts)),
        ("lab_comparisons.csv", lab_comparisons(lab, others)),
        ("verdict.json", decision),
    ]:
        save(name, data, check)
    print(len(common), len(old), len(contents), "rows", decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("src", "disarm", "trial", "folder"):
        p.add_argument(k, type=Path)
    p.add_argument("--check", action="store_true")
    u = p.parse_args()
    run(u.src, u.disarm, u.trial, u.folder, u.check)
