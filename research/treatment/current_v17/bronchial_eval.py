"""Score predeclared combinations. Keep HBEC repeat labels separate from donor counts."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import bronchial_predict as p
import cilia_eval as cilia
import matched_predict as drug
from bronchial_data import ALL, MAIN, PG, QUANTITY, RAW, REST, SINGLE, TARGET
from bronchial_predict import ROOT, ROUND, a, b

DRAW = 10000
SEED = 20122026
HIT = "direct_both"
RNA = "Full RNA"


def additional(src):
    drug.lock(True)
    lab = drug.read("lab.csv.gz")
    u, _ = cilia.axes(cilia.c.matrices(src))
    ax = cilia.val.average_by_fold(u, 12)[["direct", "mixed21"]].rename(
        columns={"direct": "cilia_direct", "mixed21": "cilia_ParticleGAN"}
    )
    return {
        "cilia": ax,
        "drugs": lab[[x + "_" + model for x in ["bud", "azm"] for model in [RAW, PG]]],
    }


def read_target(path, x, ids, genes, ref, src):
    t, mats = b.matrix(path, x, True)
    if not t.cell_id.eq(TARGET).all():
        raise ValueError("Wrong target")
    info, w = b.average_layout(t, ids, TARGET)
    ext = additional(src)
    results = []
    for mode in b.ALTS:
        delta = b.profile(mats, t, mode)
        frame, z = b.scores(info, w, b.detect(t, delta, genes, ref), ref, b.depth(t))
        frame["processing"] = mode
        if mode == MAIN:
            primary = z
        for label, axes in ext.items():
            u = axes.reindex(genes).dropna()
            if len(u) < 5000:
                raise ValueError("Panel changed")
            m = b.detect(t, delta, genes, u)
            frame[u.columns] = w @ m @ b.unit(u.to_numpy().T).T
            frame[label + "_genes"] = len(u)
        results.append(frame)
    raw = pd.concat(results, ignore_index=True)
    if not raw.groupby("id").size().eq(8).all():
        raise ValueError("Incomplete readouts")
    normal = raw.loc[raw.processing.eq(MAIN)].groupby("id").min(numeric_only=True)
    robust = raw.groupby("id").min(numeric_only=True)
    records = ids[b.LABELS + [SINGLE]].copy().set_index("id", verify_integrity=True)
    records["min_direct"] = normal[RAW]
    records["min_pg"] = normal[PG]
    records[HIT] = normal[RAW] > 0
    records["model_both"] = normal[PG] > 0
    records["joint"] = records[HIT] & records.model_both
    records["processing"] = robust[[RAW, PG]].gt(0).all(1)
    for smoker in ["former", "current"]:
        records[smoker] = robust[[f"{m}_{smoker}" for m in (PG, RAW)]].gt(0).all(1)
    records["stable"] = records[["processing", "former", "current"]].all(1)
    for label in ["cilia", "bud", "azm"]:
        names = [label + "_" + m for m in (RAW, PG)]
        records[label] = normal[names].gt(0).all(1)
        records[label + "_all"] = robust[names].gt(0).all(1)
    if records.isna().any().any():
        raise ValueError("Missing response")
    return raw, primary, records.reset_index()


def limits(levels):
    key = pd.read_csv(ROOT / "common_levels/current.csv").set_index(
        "name", verify_integrity=True
    )
    cols = ["name", "peak_1", "peak_2"]
    ext = pd.read_csv(ROOT / "extended/enrolled.csv")[cols + ["key"]]
    ext["name"] = ext.name.str.lower()
    ext = ext[ext.name.isin(levels.name)].copy()
    z = levels.copy()
    # Retain all possible identities. Take a conservative minimum only for the name-level check.
    z["possible_ids"] = z.name.map(ext.groupby("name").key.agg("|".join))
    z["listed_ids"] = (
        z.name.map(ext.groupby("name").key.nunique()).fillna(0).astype(int)
    )
    ext = ext.groupby("name")[cols[1:]].min()
    z["old_key"] = z.name.map(key.key)
    z["common_peak"] = z.name.map(key.free_peak_min_uM)
    z["extra_peak"] = z.name.map(ext[cols[1:]].min(axis=1))
    z.loc[z.name.eq("pomalidomide"), "reviewed_peak"] = pd.read_csv(
        ROOT / "clinical_overlap/pomalidomide.csv"
    ).peak_low.min()
    # Published mean human steady-state total peak 60 ng/mL, MW 230.31, >=95% bound.
    z.loc[z.name.eq("ibudilast"), "reviewed_peak"] = 60 / 230.31 * 0.05
    z["peak"] = z[["common_peak", "extra_peak", "reviewed_peak"]].min(axis=1)
    z["blood_check"] = np.select(
        [z.peak.isna(), z.peak.le(0), z.dose_uM.le(z.peak)],
        ["unknown", "zero estimate", "within"],
        default="above",
    )
    w = pd.read_csv(a.HERE / "warnings/outcomes.csv")
    w = w[w.name.str.lower().isin(z.name)].copy()
    w["name"] = w.name.str.lower()
    z = z.merge(
        w[["key", "name", "um", "donor1", "donor2a", "flag"]].rename(
            columns={"um": "growth_uM", "key": "growth_key", "flag": "growth_warning"}
        ),
        on="name",
        how="left",
        validate="m:1",
    )
    pairs = (
        z[z.blood_check.eq("within") & z.stable]
        .groupby("name")
        .dose_uM.agg(["min", "max"])
    )
    z["two_levels"] = (
        z.name.isin(pairs.index[pairs["max"] >= 2 * pairs["min"]])
        & z.stable
        & z.blood_check.eq("within")
    )
    return z


def random_names(names, n=DRAW):
    pop, labels = np.unique(names, return_inverse=True)
    rng = np.random.default_rng(SEED)
    return rng.multinomial(len(pop), np.full(len(pop), 1 / len(pop)), size=n)[
        :, labels
    ].astype(np.int16)


def boot(names, i, j, credit, draws=DRAW):
    # A duplicate name receives the same multiplicity everywhere, including other plates.
    w = random_names(names, draws)
    samples = []
    for k in range(0, draws, 250):
        a = w[k : k + 250]
        weights = (a[:, i] * a[:, j]).astype(float)
        den = weights.sum(1)
        samples.append((weights[den > 0] @ credit) / den[den > 0, None])
    return np.concatenate(samples)


def ci(values):
    return np.quantile(values, [0.025, 0.975], axis=0)


def ordering(q, design, primary):
    groups = q.series.to_numpy()
    names = q.name.to_numpy()
    y = q[HIT].to_numpy(int)
    r = design.pivot(index="id", columns="rule", values="score").loc[q.id]
    if not np.isfinite(r.to_numpy()).all():
        raise ValueError("Same drugs required")
    rules = r.columns.tolist()
    j0 = rules.index(primary)
    x = r.to_numpy()
    i, j = np.where(
        (y[:, None] > y) & (groups[:, None] == groups) & (names[:, None] != names)
    )
    credit = 0.5 + 0.5 * np.sign(x[i] - x[j])
    base = credit.mean(0)
    dist = boot(names, i, j, credit)
    lo, hi = ci(dist)
    dlo, dhi = ci(dist - dist[:, [j0]])
    ranks = design.pivot(index="id", columns="rule", values="rank").loc[q.id].to_numpy()
    field = "rank" if len(q) == 80 else "order_with_extra"
    if field != "rank":
        ranks = (
            design.pivot(index="id", columns="rule", values=field).loc[q.id].to_numpy()
        )
    chosen = (ranks <= p.BUDGET).astype(int)
    if not np.all(chosen.sum(0) == p.BUDGET) or not np.isfinite(ranks).all():
        raise ValueError("Budget")
    by = {}
    expected = np.zeros(len(rules))
    for g in sorted(set(groups)):
        by[g] = credit[groups[i] == g].mean(0)
        expected += y[groups == g].mean() * chosen[groups == g].sum(0)
    singles = ~q.name.duplicated(keep=False).to_numpy()
    summary = pd.DataFrame(
        dict(
            n=len(q),
            rule=rules,
            positives=int(y.sum()),
            names=len(set(names)),
            pairs=len(i),
            hits=y @ chosen,
            expected=expected,
            shared=chosen[:, j0] @ chosen,
            correct=base,
            low=lo,
            high=hi,
            draws=len(dist),
            difference=base - base[j0],
            diff_low=dlo,
            diff_high=dhi,
            **by,
            balanced=np.mean(list(by.values()), axis=0),
            single_name=credit[singles[i] & singles[j]].mean(0),
        )
    )
    for col in ["joint", "processing", "stable", "cilia", "bud", "azm", "two_levels"]:
        summary[col] = q[col].to_numpy(int) @ chosen
    summary["eligible"] = (
        (summary.hits >= 5)
        & (summary.hits >= 2 * summary.expected)
        & (summary.correct >= 0.6)
        & (summary.low > 0.5)
        & (summary.ILD1 > 0.5)
        & (summary.ILD2 > 0.5)
    )
    for src in b.SOURCES:
        ix = summary.rule.isin([p.method(src, s) for s in b.SEEDS])
        ok = summary.loc[ix, "correct"].gt(0.5).all()
        summary.loc[
            summary.rule.str.startswith(src + " ")
            & summary.rule.str.contains("ParticleGAN|seed|step"),
            "eligible",
        ] &= bool(ok)
    return summary


def swap(a, observed, i, j):
    # Input is conditions by replicate by coordinates. Evaluate both orientations.
    if a.shape != observed.shape or a.ndim != 3 or a.shape[1] != 2:
        raise ValueError("Paired coordinates required")
    return np.concatenate(
        [
            np.einsum(
                "ikg,ikg->ik", a[u] - a[v], (observed[u] - observed[v])[:, ::-1, :]
            )
            for u, v in ((i[k : k + 64], j[k : k + 64]) for k in range(0, len(i), 64))
        ]
    )


def credit(v):
    return 0.5 + 0.5 * np.sign(v)


def recognition(ids, t, z, spaces, ref, targets, calls, sample):
    counts = ids[b.SINGLE].to_numpy() if sample == 80 else np.ones(len(ids), bool)
    q = ids[counts]
    names = q.name.to_numpy()
    groups = q.series.to_numpy()
    dose = q.dose_uM.to_numpy()
    ii, jj = np.where(
        np.triu((names[:, None] != names) & (groups[:, None] == groups), 1)
    )
    detail = []
    output = []

    def pack(u):
        return u.reshape(len(u) // 2, 2, -1)

    def quantity(frame):
        return pack(frame.loc[frame.processing.eq(MAIN), QUANTITY].to_numpy())

    hb = pack(targets)[counts]
    y = quantity(calls)[counts]
    for same in [True, False]:
        valid = (dose[ii] == dose[jj]) if same else np.ones(len(ii), bool)
        i, j = ii[valid], jj[valid]
        cases = {}

        def attach(src, key, x0, z0, cases=cases, i=i, j=j):
            cases[p.method(src, key)] = swap(x0, z0, i, j)

        for src in [ALL, REST, *([SINGLE] if sample == 80 else []), TARGET]:
            if src == TARGET:
                x = hb
                v = y
            else:
                x = pack(z[src])
                v = quantity(t[t.source.eq(src)])
                if src != SINGLE:
                    x = x[counts]
                    v = v[counts]
            attach(src, RNA, x, hb)
            attach(src, QUANTITY, v, y)
            for model in (*b.CORE, *b.SEEDS):
                attach(
                    src, model, x @ ref[[model]].to_numpy(), hb @ ref[[RAW]].to_numpy()
                )
            for k, g in spaces.items():
                attach(src, k, x @ g, hb @ g)
        keys = list(cases)
        r = np.stack(list(cases.values()), axis=2)
        result = credit(r.mean(1))
        rates = result.mean(0)
        dist = boot(names, i, j, result)
        lo, hi = ci(dist)
        by = {g: result[groups[i] == g].mean(0) for g in sorted(set(groups))}
        direct = credit(r).mean(axis=0)
        refidx = keys.index(p.method(SINGLE if sample == 80 else REST, RNA))
        # For each projection, compare to the matching source and to the full panel.
        sameidx = [
            keys.index(p.method(SINGLE if sample == 80 else REST, k.split(" ", 1)[1]))
            for k in keys
        ]
        panelidx = [keys.index(p.method(ALL, k.split(" ", 1)[1])) for k in keys]
        dlo, dhi = ci(dist - dist[:, sameidx])
        rlo, rhi = ci(dist - dist[:, [refidx]])
        u = pd.DataFrame(
            dict(
                n=sample,
                scope="matched" if same else "any",
                rule=keys,
                names=len(set(names[i]) | set(names[j])),
                pairs=len(i),
                correct=rates,
                low=lo,
                high=hi,
                draws=len(dist),
                first=direct[0],
                second=direct[1],
                **by,
                paired_gain=rates - rates[sameidx],
                gain_low=dlo,
                gain_high=dhi,
                vs_full_reference=rates - rates[refidx],
                vs_low=rlo,
                vs_high=rhi,
                vs_panel=rates - rates[panelidx],
            )
        )
        u["passes"] = (
            (u.correct >= 0.60)
            & (u.low > 0.50)
            & (u[["first", "second", "ILD1", "ILD2"]].min(1) > 0.50)
        )
        output.append(u)
        if not same:
            for k, rules in enumerate(keys):
                detail.append(
                    pd.DataFrame(
                        {
                            "n": sample,
                            "left": q.id.to_numpy()[i],
                            "right": q.id.to_numpy()[j],
                            "series": groups[i],
                            "matched": dose[i] == dose[j],
                            "rule": rules,
                            "forward": r[:, 0, k],
                            "reverse": r[:, 1, k],
                            "credit": result[:, k],
                        }
                    )
                )
    return pd.concat(output, ignore_index=True), pd.concat(detail, ignore_index=True)


def run(path, src, check):
    p.frozen()
    ids, x, genes = b.archive(path)
    t, vectors, spaces, ref = p.sources(ids, x, genes, path)
    b.publish("sources.csv.gz", t, True)
    order, picks = p.ranking(ids, t)
    b.publish("order.csv.gz", order, True)
    b.publish(ROUND / "picks.json", picks, True)
    raw, target, records = read_target(path, x, ids, genes, ref, src)
    z = limits(records)
    common = z[z[SINGLE]]
    chosen = json.loads((ROUND / "picks.json").read_text())[p.PRIMARY]
    z["primary"] = z.id.isin(chosen)
    if not z.loc[z.primary, SINGLE].all():
        raise ValueError("Ineligible choice")
    summary = pd.concat(
        [
            ordering(common, order[order.id.isin(common.id)], p.PRIMARY),
            ordering(z, order[~order.rule.str.startswith(SINGLE + " ")], p.PRIMARY),
        ],
        ignore_index=True,
    )
    rec, detail = zip(
        *(recognition(ids, t, vectors, spaces, ref, target, raw, n) for n in (80, 81)),
        strict=True,
    )
    match = pd.concat(rec, ignore_index=True)
    top = summary[summary.n.eq(80)].set_index("rule")
    prog = top.loc[p.PRIMARY]
    control = top.loc[p.REFERENCES]
    gain = prog.hits - control.hits
    evidence = prog.eligible and (gain >= 2).all() and (control.diff_high < 0).all()
    swap0 = (
        match[match.n.eq(80) & match.scope.eq("matched")]
        .set_index("rule")
        .loc[p.method(ALL, RNA)]
    )
    judgement = {
        "conditions": len(z),
        "names": z.name.nunique(),
        "measured": len(common),
        "hits": int(prog.hits),
        "qualifies": bool(prog.eligible),
        "advantage": bool(evidence),
        "recognition": bool(swap0.passes),
        "two_levels": int(z.loc[z.two_levels, "name"].nunique()),
    }
    for k, val in [
        ("hb.csv.gz", raw),
        ("checks.csv", z),
        ("summary.csv", summary),
        ("identification.csv", match),
        ("swaps.csv.gz", pd.concat(detail, ignore_index=True)),
        ("decision.json", judgement),
    ]:
        b.publish(k, val, check)
    decisions = pd.DataFrame(
        {"id": common.id, "outcome": np.where(common[HIT], "pass", "fail")}
    )
    b.publish(ROUND / "outcomes.csv", decisions, check)
    print(judgement, flush=True)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("archive", type=Path)
    arg.add_argument("source", type=Path)
    arg.add_argument("--check", action="store_true")
    opts = arg.parse_args()
    run(opts.archive, opts.source, opts.check)
