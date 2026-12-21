"""Compare fixed model identities with paired airway data and preserve the denominators."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_evaluate as e
    from inhaler_evaluate import HERE, P, dec, old, publish, read, stamp
with local_imports():
    import active_receipts as ar
    import matched_data as md
require_local(md, ar, e, old)
ROOT = P / "cells"
ARCHIVE = ROOT / "receipts.json"
B, F = "budesonide", "formoterol"
PAIR = [B, F]
EXTRA = ["salmeterol", "indacaterol"]
FILES = [
    "cell_ranks.csv",
    "assignment.csv",
    "paired.csv",
    "four.csv",
    "trial.csv",
    "repeat.csv",
]
SOURCES = {
    HERE
    / "matched/controls.csv.gz": "151243eca37064d5b2450243419c25f3d3d9c16297a29307070d77c311498e07",
    HERE
    / "matched/cultures.json": "026207d7a4d618f3c91b64b9492d73011aec081347982d721a08a65a01ed0375",
    HERE.parent
    / "pde4/references.csv.gz": "75d53a963548a206d80e44d995e08c442db54dd52a76ee26d47fe4165fe4064c",
}
MAIN = e.MAIN
RULES = ["decoded", "consistent", "early", "short", "swap"]
SEED = 20261221


def norm(a):
    return old.a.unit(a)


def assay(folder):
    for path, h in SOURCES.items():
        if stamp(path) != h:
            raise ValueError("Changed supporting study")
    data = md.load(folder, "hbe")
    support = pd.read_csv(
        HERE / "matched/controls.csv.gz", float_precision="round_trip", index_col="gene"
    )
    other = pd.read_csv(
        HERE.parent / "pde4/references.csv.gz",
        float_precision="round_trip",
        index_col="gene",
    )
    if not all(q.index.is_unique for q in (support, other)):
        raise ValueError("Duplicate symbol")
    x = np.stack(
        [
            data.loc[[md.hbe_title(k, i) for i in range(1, 7)]].to_numpy()
            for k in md.ARMS
        ]
    )
    if (
        md.ARMS != ("control", "bud", "form", "bud + form")
        or x.shape != (4, 6, 18640)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Different matched donors")
    c, b, f, bf = x
    donors = {
        "single": np.stack([b - c, f - c], 1),
        "added": np.stack([bf - f, bf - b], 1),
    }
    samples = {}
    for key, col in [
        ("donors", "primary"),
        *((f"BEAS {i}h", f"beas_{i}h") for i in (1, 2, 6, 18)),
    ]:
        q = support[
            [col + "_" + v for v in ("bud", "formoterol", "combination", "add")]
        ].dropna()
        if len(q) != 18640:
            raise ValueError("Changed culture coverage")
        x = q.iloc[:, :2].copy()
        x.columns = PAIR
        y = q.iloc[:, 3].to_frame().copy()
        y.columns = [B]
        y[F] = q.iloc[:, 2] - x[B]
        samples[key] = {"single": x, "added": y}
    for k, by_person in donors.items():
        np.testing.assert_allclose(
            samples["donors"][k].loc[data.columns],
            by_person.mean(0).T,
            atol=1e-12,
            rtol=0,
        )
    side = other[["Salmeterol", "Indacaterol 2h"]].copy()
    side.columns = EXTRA
    four = samples["BEAS 2h"]["single"].join(side, how="inner").dropna()
    return samples, four, donors, data.columns


def predictions(a):
    panel, old_vectors, first, v, extra, w, tissue = a
    names = panel.name.tolist()
    if len(set(names)) != 29 or not set(PAIR + EXTRA) <= set(names):
        raise ValueError("Wrong panel")
    result = {}
    for s in e.STATES:
        for rule in RULES:
            kind, recipe = ("swap", "decoded") if rule == "swap" else ("original", rule)
            z = e.assemble(
                (list(panel.key), kind), s, recipe, old_vectors, first, v, extra, w
            )
            result[s + "." + rule] = pd.DataFrame(
                z.T, columns=names, index=pd.Index(tissue.gene)
            )
    return panel, result


def positions(q, keys):
    return np.argsort(np.lexsort((np.asarray(keys), -q))) + 1


def assignment(m):
    if m.shape[-2:] != (2, 2):
        raise ValueError("A pair is required")
    return ((m[..., 0, 0] - m[..., 0, 1]) + (m[..., 1, 1] - m[..., 1, 0])) / 2


def pair_matrix(w, x, y):
    # Gram matrices avoid a 5000 by gene tensor, with exact centering per donor.
    c = x - x.mean(axis=-1, keepdims=True)
    both = norm(y)
    out = []
    for j in (0, 1):
        a = c[:, j, :]
        gram = a @ a.T
        size = np.sqrt(((w @ gram) * w).sum(-1))
        if np.any(size < 1e-12) or not np.isfinite(size).all():
            raise ValueError("Zero assay vector")
        out.append((w @ (a @ both.T)) / size[:, None])
    return np.stack(out, axis=1)


def test_swaps(x, y):
    mask = np.array(list(itertools.product([False, True], repeat=len(x))))
    # A swap exchanges both observations in a donor. Treat exact ties inclusively.
    rows = []
    for m in mask:
        mean = np.where(m[:, None, None], x[:, ::-1], x).mean(axis=0)
        rows.append(assignment(norm(mean) @ norm(y).T))
    v = np.array(rows)
    if not np.isclose(v[0], -v[-1], rtol=0, atol=1e-13):
        raise ValueError("Unpaired draws")
    return min(1, 2 * min((v <= v[0] + 1e-13).mean(), (v >= v[0] - 1e-13).mean()))


def intervals(v):
    if np.shape(v) != (5000,) or not np.isfinite(v).all():
        raise ValueError("Incorrect resamples")
    return np.quantile(v, [0.025, 0.975])


def pair_study(rows, donors, columns, genes, profiles, condition):
    idx = columns.get_indexer(genes)
    if np.any(idx < 0):
        raise ValueError("Missing symbol")
    x = donors[condition][:, :, idx]
    r = np.random.default_rng(SEED).integers(0, 6, (5000, 6))
    w = np.vstack(
        [np.full((1, 6), 1 / 6), (1 - np.eye(6)) / 5, np.eye(6)[r].mean(axis=1)]
    )
    out = []
    both = {}
    scores = {}
    for name, m in profiles.items():
        z = m.loc[genes, PAIR].to_numpy().T
        got = pair_matrix(w, x, z)
        scores[name] = v = assignment(got)
        block = got[0]
        for i, drug in enumerate(PAIR):
            a = rows[(rows.drug == drug) & (rows.method == name)].iloc[0]
            np.testing.assert_allclose(block[i, i], a.cosine, rtol=0, atol=1e-11)
        both[name] = (block[0, 0] > block[0, 1]) and (block[1, 1] > block[1, 0])
    for name, v in scores.items():
        lo, hi = intervals(v[7:])
        z = profiles[name].loc[genes, PAIR].to_numpy().T
        dx = scores[MAIN] - v
        gl, gh = intervals(dx[7:])
        out.append(
            {
                "setting": condition,
                "method": name,
                "n_donors": 6,
                "n_genes": len(genes),
                "gap": v[0],
                "low": lo,
                "high": hi,
                "both": both[name],
                "lowest_omit": v[1:7].min(),
                "positive_omit": sum(v[1:7] > 0),
                "swap_p": test_swaps(x, z),
                "learned_gain": dx[0],
                "gain_low": gl,
                "gain_high": gh,
            }
        )
    return out


def permute(m):
    if len(m) not in (4, 7) or m.shape != (len(m), len(m)) or not np.isfinite(m).all():
        raise ValueError("Incomplete panel")
    index = np.arange(len(m))
    permutations = np.asarray(list(itertools.permutations(index)))
    scores = m[index, permutations]
    closest = (scores == m.max(1)) & ((m == m.max(1, keepdims=True)).sum(axis=1) == 1)
    totals = scores.mean(1)
    num = closest.sum(1)
    return {
        "mean": totals[0],
        "closest": num[0],
        "rank": 1 + int(sum(totals > totals[0] + 1e-12)),
        "ties": int(sum(abs(totals - totals[0]) <= 1e-12)),
        "permutations": len(num),
        "at_least": sum(num >= num[0]),
    }


def laboratory(samples, four, donors, cols, profiles, panel):
    rows = []
    study = []
    pairs = []
    multi = []
    symbols = profiles[MAIN].index
    for source, values in samples.items():
        for condition, frame in values.items():
            g = symbols.intersection(frame.index, sort=False)
            x = norm(frame.loc[g].to_numpy().T)
            for name, v in profiles.items():
                meta = {
                    "culture": source,
                    "setting": condition,
                    "method": name,
                    "genes": len(g),
                }
                a = x @ norm(v.loc[g].to_numpy().T).T
                mat = a[:, v.columns.get_indexer(PAIR)]
                study.append(
                    dict(
                        **meta,
                        gap=assignment(mat),
                        both=(mat[0, 0] > mat[0, 1]) and (mat[1, 1] > mat[1, 0]),
                    )
                )
                for i, drug in enumerate(PAIR):
                    j = v.columns.get_loc(drug)
                    w = a[i]
                    r = positions(w, panel.key)
                    rows.append(
                        dict(
                            **meta,
                            drug=drug,
                            rank=r[j],
                            cosine=w[j],
                            first=v.columns[r.argmin()],
                            margin=w[j] - np.delete(w, j).max(),
                            versus_partner=w[j] - mat[i, 1 - i],
                        )
                    )
            if source == "donors":
                t = pd.DataFrame(rows)
                pairs.extend(
                    pair_study(
                        t[t.setting.eq(condition)], donors, cols, g, profiles, condition
                    )
                )
    g = symbols.intersection(four.index, sort=False)
    if list(four.columns) != PAIR + EXTRA:
        raise ValueError("Wrong four-drug grouping")
    x = norm(four.loc[g].to_numpy().T)
    for name, v in profiles.items():
        y = norm(v.loc[g, four.columns].to_numpy().T)
        multi.append(dict(method=name, genes=len(g), **permute(x @ y.T)))
    return [pd.DataFrame(x) for x in (rows, study, pairs, multi)]


def trial(data, samples, profiles):
    out = []
    for trial in ("DISARM", "Healthy"):
        x, w, drug = data[trial]
        if drug != old.MAIN:
            raise ValueError("Wrong drug")
        refs = {k: v[PAIR] for k, v in profiles.items()}
        for source in ("donors", "BEAS 6h"):
            for setting, a in samples[source].items():
                refs[source + " " + setting] = a
        g = profiles[MAIN].index.intersection(x.columns, sort=False)
        for v in refs.values():
            g = g.intersection(v.index, sort=False)
        z = np.vstack([v.loc[g, PAIR].to_numpy().T for v in refs.values()])
        point, boot, leave = old.c.align(x[g].to_numpy(), norm(z), *w)
        for i, name in enumerate(refs):
            b, f = 2 * i, 2 * i + 1
            v = boot[:, b] - boot[:, f]
            lo, hi = intervals(v)
            out.append(
                {
                    "study": trial,
                    "profiles": name,
                    "people": len(x),
                    "genes": len(g),
                    "bud": point[b],
                    "form": point[f],
                    "gap": point[b] - point[f],
                    "low": lo,
                    "high": hi,
                    "top_rate": (v > 0).mean(),
                    "positive_omit": (leave[:, b] > leave[:, f]).sum(),
                }
            )
    return pd.DataFrame(out)


def id_match(x, y):
    def center(a):
        b = a - a.mean(0)
        length = np.linalg.norm(b, axis=1, keepdims=True)
        return np.divide(b, length, out=np.zeros_like(b), where=length > 0)

    return center(x) @ center(y).T


def repeats(raw):
    _, _, first, v, extra, w, _ = raw
    earlier = read(P / "repeats.csv")
    common = sorted(set(first[2:]) & set(extra[2:]))
    if len(common) != 7:
        raise ValueError("Need seven repeats")
    rows = []
    for s in e.STATES:
        for rule in dec.VIEWS:

            def pick(a, roster, s=s, rule=rule):
                x = a[s][rule].astype(float)
                return x[:, [roster.index(k) for k in common]] - x[:, :2].mean(
                    1, keepdims=True
                )

            x, y = pick(v, first), pick(w, extra)
            for i, seed in enumerate([*e.SEEDS, "mean"]):
                m = (
                    id_match(x.mean(0), y.mean(0))
                    if seed == "mean"
                    else id_match(x[i], y[i])
                )
                b = (
                    earlier[
                        (earlier.state == s)
                        & (earlier.rule == rule)
                        & earlier.draw.eq(str(seed))
                    ]
                    .set_index("key", verify_integrity=True)
                    .loc[common]
                )
                np.testing.assert_allclose(b.centered, m.diagonal(), atol=1e-11, rtol=0)
                for direction, a in [("original", m), ("reverse", m.T)]:
                    info = permute(a)
                    if (
                        direction == "original"
                        and info["closest"] != b.unique_match.sum()
                    ):
                        raise ValueError("Changed match")
                    rows.append(
                        dict(state=s, rule=rule, draw=seed, direction=direction, **info)
                    )
    return pd.DataFrame(rows)


def receipt():
    files = [
        HERE / "inhaler_cultures.py",
        HERE / "INHALER_CULTURES.md",
        HERE / "active_models.csv",
        HERE / "matched_data.py",
        *SOURCES,
        P / "comparison.json",
        dec.RECORD,
        *(ROOT / v for v in FILES),
    ]
    return {str(p.relative_to(HERE.parent)): stamp(p) for p in files}


def decision(a, b):
    cell = a[
        (a.method == MAIN) & a.setting.eq("single") & a.culture.eq("BEAS 6h")
    ].iloc[0]
    rows = b[b.setting.eq("single")].set_index("method", verify_integrity=True)
    q = rows.loc[MAIN]
    repeat = bool(
        q.both and q.low > 0 and q.lowest_omit > 0 and cell.both and cell.gap > 0
    )
    return {
        "eligible_to_retest": repeat,
        "tissue_gain": bool(
            repeat
            and rows.loc[["direct.decoded", "projected.decoded"], "gain_low"].min() > 0
        ),
    }


def run(folder, disarm, src, check):
    ar.run(True, None)
    if folder and disarm and src:
        raw = e.inputs()
        e.verify_original(read(P / "summary.csv"), read(P / "ranks.csv.gz"))
        if json.loads((P / "comparison.json").read_text()) != e.metadata():
            raise ValueError("Changed comparisons")
        panel, profiles = predictions(raw)
        samples, four, donors, cols = assay(folder)
        t = laboratory(samples, four, donors, cols, profiles, panel)
        t.extend([trial(old.contrasts(disarm, src), samples, profiles), repeats(raw)])
        for path, table in zip(FILES, t, strict=True):
            publish(ROOT / path, table, check)
        publish(ARCHIVE, dict(files=receipt(), **decision(t[1], t[2])), check)
    elif any([folder, disarm, src]) or not check:
        raise ValueError("Need culture and patient data paths or --check")
    _u, a, b, c, d, _r = [read(ROOT / p) for p in FILES]
    if json.loads(ARCHIVE.read_text()) != {"files": receipt(), **decision(a, b)}:
        raise ValueError("Archive changed")
    print(b[b.method == MAIN].to_string(index=False))
    print(c[c.method == MAIN].to_string(index=False))
    print(
        d[d.profiles.isin([MAIN, "donors single", "donors added"])].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("folder", "disarm", "src"):
        p.add_argument(k, type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
