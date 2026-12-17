"""Check a locked smoking-matched score against treatment in DISARM."""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
import pandas as pd

from tissue import HERE, SEED, N, P, emit, read, stamp

COUNT = "GSE162120_gene_NumReads.txt.gz"
META = "GSE162120_series_matrix.txt.gz"
MAP = "hgnc_complete_set.txt"
PINS = {
    COUNT: "1dc55de78143c6be1811ae87911f4d41b71906a9fe43b3481c4036ce52f58f7c",
    META: "24001899bcf2d3d398da7d0183da69c3989c51d21b95dc8796ec191ff6a03f6a",
    MAP: "806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed",
}
FOR = "FOR"
MAIN = "FOR/BUD"
OTHER = "SAL/FLU"
SMOKING = ["Current-smoker", "Ex-smoker"]
DIRECTIONS = [
    "followup_former",
    "followup_current",
    "excluded_former",
    "excluded_current",
    "small_current_current",
    "small_former_former",
]
REFS = ["direct", "separate"]
SMOKE = "six smoking comparisons"
SMALL = "small airways"
TRIAL = ["fluticasone_6mo", "budesonide_6h"]
CHALLENGE = ["salmeterol_6mo", "withdrawal_30mo"]
EXTRA = "without steroid templates"
ARMS = {FOR: (21, 20), MAIN: (20, 16), OTHER: (22, 18)}


def load(folder, check):
    for f, digest in PINS.items():
        if stamp(folder / f) != digest:
            raise ValueError(f)
    with gzip.open(folder / META, "rt") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    (titles,) = [r[1:] for r in rows if r and r[0] == "!Sample_title"]
    fields = [r[1:] for r in rows if r and r[0] == "!Sample_characteristics_ch1"]
    if len(fields) != 4 or len(titles) != 118 or len(set(titles)) != len(titles):
        raise ValueError("Metadata")
    m = pd.DataFrame(
        {t[0].split(": ")[0]: [v.split(": ")[1] for v in t] for t in fields},
        index=titles,
    )
    visit = m.timepoint.map({"pre-treatment": "V3", "post-treatment": "V7"})
    if not ("DIS" + m.subject + "-" + visit).eq(m.index).all():
        raise ValueError("Visit labels")
    if (
        m.duplicated(["subject", "timepoint"]).any()
        or m.groupby("subject").treatment.nunique().max() != 1
    ):
        raise ValueError("Arm labels")
    if len(m[m.treatment.eq("Not randomized")]) != 1:
        raise ValueError("Randomization")
    m = m[m.treatment.ne("Not randomized")].copy()
    a = m[m.timepoint.eq("pre-treatment")].copy()
    b = m[m.timepoint.eq("post-treatment")].copy()
    paired = a.reset_index().merge(
        b.reset_index(),
        on=["subject", "treatment"],
        suffixes=["_pre", "_post"],
        validate="1:1",
    )
    if (
        len(paired) != 54
        or not paired.smoking_status_pre.isin(SMOKING).all()
        or not paired.smoking_status_post.isin([*SMOKING, "NA"]).all()
    ):
        raise ValueError("Paired sample")
    paired["stable"] = paired.smoking_status_pre.eq(paired.smoking_status_post)
    out = []
    for group, (n, complete) in ARMS.items():
        these = paired[paired.treatment.eq(group)]
        if complete != len(these):
            raise ValueError("Completeness")
        out.append(
            {
                "group": group,
                "randomized": n,
                "baseline": int(a.treatment.eq(group).sum()),
                "post": int(b.treatment.eq(group).sum()),
                "paired": complete,
                "absent": n - complete,
                "current": int(these.smoking_status_pre.eq(SMOKING[0]).sum()),
                "former": int(these.smoking_status_pre.eq(SMOKING[1]).sum()),
                "stable": int(these.stable.sum()),
                "missing_label": int(these.smoking_status_post.eq("NA").sum()),
                "changed_label": int(
                    (~these.stable & these.smoking_status_post.ne("NA")).sum()
                ),
            }
        )
    emit("visits.csv", pd.DataFrame(out), check)
    raw = pd.read_csv(
        folder / COUNT, sep=" ", index_col=0, float_precision="round_trip"
    )
    if (
        not raw.index.is_unique
        or not raw.columns.is_unique
        or set(raw.columns) != set(titles)
        or not np.isfinite(raw).all().all()
        or raw.min().min() < 0
        or raw.sum().min() <= 0
    ):
        raise ValueError("Invalid count table")
    ids = raw.index.str.split(".", regex=False).str[0]
    if not ids.is_unique or not ids.str.fullmatch(r"ENSG\d+").all():
        raise ValueError("Feature names")
    h = pd.read_csv(folder / MAP, sep="\t", dtype=str, keep_default_na=False)
    u = h[h.status.eq("Approved") & h.ensembl_gene_id.ne("")]
    lookup = (
        u[~u.duplicated("ensembl_gene_id", keep=False)]
        .set_index("ensembl_gene_id")
        .symbol
    )
    gene = ids.map(lookup)
    total = raw.sum()
    fixed = read("repurpose/contrasts.csv.gz").set_index("gene")
    fixed = fixed[[*REFS, *DIRECTIONS]]
    shared = fixed.dropna().index.intersection(gene, sort=False)
    if len(shared) < 0.75 * fixed.notna().sum().max():
        raise ValueError("Few common genes")
    a = raw.loc[gene.isin(shared)].copy()
    a.index = gene[gene.isin(shared)]
    data = {}
    for name, factor in [("original", 10000), ("million", 1000000)]:
        mat = np.log1p(a * factor / total).groupby(level=0).mean().loc[shared]
        data[name] = (
            mat[paired.index_post].to_numpy().T - mat[paired.index_pre].to_numpy().T
        )
    print("Shared", len(shared), "paired", len(paired))
    return paired, data, fixed.loc[shared]


def unit(x):
    v = x - np.mean(x, axis=-1, keepdims=True)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    if (n < 1e-12).any() or not np.isfinite(n).all():
        raise ValueError("Flat direction")
    return v / n


def directions(base):
    g = read(HERE / "changes.csv.gz").pivot(index="gene", columns="key", values="delta")
    v = {k: -unit(base[k].to_numpy()) for k in [*REFS, *DIRECTIONS]}
    v[SMOKE] = unit(np.mean([v[k] for k in DIRECTIONS], axis=0))
    v[SMALL] = unit(np.mean([v[k] for k in DIRECTIONS[-2:]], axis=0))
    c = base.index.intersection(g[TRIAL].dropna().index, sort=False)
    if len(c) < 0.75 * len(base):
        raise ValueError("Short template")
    template = unit(g.loc[c, TRIAL].to_numpy().T)
    if np.linalg.matrix_rank(template) != 2:
        raise ValueError("Redundant template")
    i = base.index.get_indexer(c)
    w = unit(v[SMOKE][i])
    q, _ = np.linalg.qr(template.T)
    resid = unit(w - q @ (w @ q))
    np.testing.assert_allclose(template @ resid, 0, atol=1e-12)
    extended = {
        **dict(zip(TRIAL, template, strict=True)),
        "six on template genes": w,
        EXTRA: resid,
    }
    table = pd.DataFrame({k: [float(x @ w)] for k, x in extended.items()}).assign(
        genes=len(c)
    )
    return g, v, extended, i, table


def weights(is_active, status):
    """Equal smoking weights, equal contributions within each actual arm and stratum."""
    n = len(is_active)
    pool = np.unique(status)
    w = np.zeros(n)
    boot = np.zeros((N, n))
    perm = np.zeros((P, n))
    leave = np.zeros((n, n))
    rng = np.random.default_rng(SEED)
    for st in pool:
        j = np.flatnonzero(status == st)
        for arm, sign in [(True, 1), (False, -1)]:
            k = j[is_active[j] == arm]
            if len(k) < 2:
                raise ValueError("Small group")
            mass = sign / len(pool)
            w[k] = mass / len(k)
            boot[:, k] = rng.multinomial(
                len(k), np.full(len(k), 1 / len(k)), size=N
            ) * (mass / len(k))
            keep = np.arange(n)[:, None] != k[None, :]
            leave[:, k] = keep * (mass / keep.sum(axis=1, keepdims=True))
        order = np.argsort(rng.random((P, len(j))), axis=1)
        perm[:, j] = w[j][order]
    for arr in [w, boot, perm, leave]:
        np.testing.assert_allclose(arr.sum(axis=-1), 0, atol=1e-13)
        np.testing.assert_allclose(abs(arr).sum(axis=-1), 2, atol=1e-12)
    return w, boot, perm, leave


def intervals(x):
    return np.quantile(x, [0.025, 0.975])


def contrast(y, axis, gene, draw, header):
    w, b, p, leave = draw
    centered = y - y.mean(axis=1, keepdims=True)
    gram = centered @ centered.T
    scale = np.sqrt(((b @ gram) * b).sum(axis=1))
    if not scale.min() > 0:
        raise ValueError("Nonpositive scale")
    d = w @ centered
    direction = unit(d)
    out = []
    bootstraps = {}
    for k, v in axis.items():
        proj = centered @ v
        z = float(w @ proj)
        r = direction @ v
        bproj = b @ proj
        bootstraps[k] = bproj / scale
        low, high = intervals(bootstraps[k])
        pl, ph = intervals(bproj)
        test = (1 + int(np.sum(np.abs(p @ proj) >= abs(z) - 1e-13))) / (len(p) + 1)
        j = int(np.argmax(abs(d * v)))
        without = unit(np.delete(d, j)) @ unit(np.delete(v, j))
        drop = leave @ proj
        out.append(
            dict(
                **header,
                view=k,
                genes=len(v),
                projection=z,
                projection_lo=pl,
                projection_hi=ph,
                p=test,
                cosine=r,
                low=low,
                high=high,
                leave_min=drop.min(),
                leave_max=drop.max(),
                top_gene=gene[j],
                omit_cos=without,
            )
        )
    if SMOKE in axis:
        entry = next(q for q in out if q["view"] == SMOKE)
        for k in REFS:
            entry[k + "_gain"] = direction @ (axis[SMOKE] - axis[k])
            entry[k + "_low"], entry[k + "_high"] = intervals(
                bootstraps[SMOKE] - bootstraps[k]
            )
    return out


def judge(a):
    def take(group=MAIN, subset="stratified"):
        row = a[
            a.group.eq(group)
            & a.subset.eq(subset)
            & a.scale.eq("original")
            & a["view"].eq(SMOKE)
        ]
        if len(row) != 1:
            raise ValueError("Missing comparison")
        return row.iloc[0]

    t = take()
    flags = {
        "positive": t.projection > 0,
        "permutation": t.p < 0.05,
        "leave_person": t.leave_min > 0,
        "leave_gene": t.omit_cos > 0,
        "positive_in_both": all(take(subset=k).projection > 0 for k in SMOKING),
        "gain_over_direct": t.direct_low > 0,
        "gain_over_generated": t.separate_low > 0,
        "other_group": take(OTHER).projection > 0,
    }
    return {
        **{k: bool(v) for k, v in flags.items()},
        "all_checks": all(flags.values()),
        "changes_ranking": False,
    }


def run(folder, check=False):
    if folder:
        m, data, base = load(folder, check)
        g, axis, ext, i, table = directions(base)
        emit("templates.csv", table, check)
        scores = []
        changes = []
        for group in [MAIN, OTHER]:
            inside = m.treatment.isin([FOR, group])
            subs = {
                "stratified": inside,
                "unstratified": inside,
                "stable": inside & m.stable,
                **{k: inside & m.smoking_status_pre.eq(k) for k in SMOKING},
            }
            for sub, mask in subs.items():
                a = m.treatment[mask].eq(group).to_numpy()
                status = m.smoking_status_pre[mask].to_numpy()
                if sub == "unstratified":
                    status = np.zeros(len(a), int)
                draws = weights(a, status)
                for scale, v in data.items():
                    y = v[mask.to_numpy()]
                    desc = {
                        "group": group,
                        "scale": scale,
                        "subset": sub,
                        "active": int(a.sum()),
                        "control": int((~a).sum()),
                    }
                    scores.extend(contrast(y, axis, base.index, draws, desc))
                    scores.extend(contrast(y[:, i], ext, base.index[i], draws, desc))
                    if scale == "original" and sub == "stratified":
                        changes.append(
                            pd.DataFrame(
                                {
                                    "group": group,
                                    "gene": base.index,
                                    "delta": draws[0] @ y,
                                }
                            )
                        )
        emit("trial_effects.csv.gz", pd.concat(changes, ignore_index=True), check)
        emit("trial.csv", pd.DataFrame(scores), check)
        prior = []
        for key in [*TRIAL, *CHALLENGE]:
            use = g[key].reindex(base.index).notna().to_numpy()
            d = g[key].reindex(base.index).to_numpy()[use]
            for k, v in axis.items():
                prior.append(
                    {
                        "key": key,
                        "view": k,
                        "genes": len(d),
                        "cosine": unit(v[use]) @ unit(d),
                    }
                )
        emit("prior.csv", pd.DataFrame(prior), check)
    t = read(HERE / "trial.csv")
    v = read("repurpose/contrasts.csv.gz").set_index("gene").dropna()
    effect = read(HERE / "trial_effects.csv.gz")
    for arm, data in effect.groupby("group"):
        q = data.set_index("gene").delta
        _, axis, ext, i, _ = directions(v.loc[q.index])
        for k, ref in {**axis, **ext}.items():
            r = t[
                t.group.eq(arm)
                & t.scale.eq("original")
                & t.subset.eq("stratified")
                & t["view"].eq(k)
            ].iloc[0]
            delta = q.to_numpy() if k in axis else q.to_numpy()[i]
            np.testing.assert_allclose(
                np.corrcoef(delta, ref)[0, 1], r.cosine, atol=2e-13, rtol=0
            )
    emit("replication.json", judge(t), check)
    print(
        t[
            t.scale.eq("original")
            & t.subset.eq("stratified")
            & ~t["view"].isin([*DIRECTIONS, "six on template genes"])
        ][
            [
                "group",
                "view",
                "projection",
                "p",
                "cosine",
                "low",
                "high",
                "direct_low",
                "separate_low",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(judge(t))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
