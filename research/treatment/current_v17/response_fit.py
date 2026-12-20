"""Forecast the independent direct bronchial endpoint in each series from the other one."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

import response_forward as fw
import response_model as m
import warning_fit as fit
from response_forward import ROOT, cr, data, s
from response_inputs import pred

b = pred.b
ROUND = s.ROOT.parent / "rounds/2026-12-20-responses"
MAIN = m.FULL + " / " + m.PG
STATES = ["mean", "rep1", "rep2"]


def readouts(fwstate):
    v, table, bits = fwstate
    d = cr.drug_vectors(table, bits, v)
    a = table[table.state.eq(cr.cd.BASE)]
    z = cr.unpack(bits[a.index]).astype(float)
    d[cr.cd.BASE] = z[1:, 1] - z[0, 1]
    prefix = z[1:, 0] - z[0, 0]
    if set(m.GEM) != {f"CellGemma {k}" for k in cr.cd.CONTEXTS}:
        raise ValueError("CellGemma contexts")
    return {f"CellGemma {name}": m.cosine(d[name]) for name in cr.cd.CONTEXTS} | {
        m.TEXT: m.cosine(prefix)
    }


def sources(path, v):
    ids, x, genes = b.archive(path)
    t, vec, _, ref = pred.sources(ids, x, genes, path)
    b.publish("sources.csv.gz", t, True)
    bank = b.d.read()
    index = pd.Index(bank[0]).get_indexer(ref.index)
    if min(index) < 0:
        raise ValueError("Check genes")
    proj = {model: b.unit(bank[1][model, "all"][:, index]).T for model in b.CORE}
    static = {}
    vectors = {}
    for key in b.SOURCES:
        q = t[(t.source == key) & (t.processing == b.MAIN)].reset_index(drop=True)
        left = q.index[q.replicate == 1].to_numpy()
        if not np.array_equal(left, np.arange(0, len(q), 2)) or not np.array_equal(
            q.id.iloc[left], q.id.iloc[left + 1]
        ):
            raise ValueError("Replicate alignment")
        take = pd.Index(q.id.iloc[left]).get_indexer(v.key)
        if min(take) < 0:
            raise ValueError("Drug matching")
        pairs = left[take, None] + np.array([0, 1])
        vectors[key] = vec[key][pairs]
        for rule in b.CORE:
            static[pred.method(key, rule)] = q[rule].to_numpy()[pairs]
    return static, vectors, proj


def prepare(state, t, measurements, cell):
    raw, pairs, pr = measurements
    col = STATES.index(state) - 1
    static = {k: (v.min(1) if state == "mean" else v[:, col]) for k, v in raw.items()}
    x = {k: (v.mean(1) if state == "mean" else v[:, col]) for k, v in pairs.items()}
    lab = {f"{k} RNA": m.cosine(x[k]) for k in m.SOURCES}
    six = {f"Six {k}": m.cosine(x[b.ALL] @ pr[k]) for k in b.CORE}
    if set(lab) != set(m.RNA) or set(six) != set(m.SIX):
        raise ValueError("Airway features")
    kernels = {**lab, **six, m.CHEM: data.structure(t)[0], **cell}
    kernels[m.LAB] = np.mean([kernels[k] for k in m.RNA], axis=0)
    kernels[m.COMBO] = np.mean([kernels[k] for k in (*m.RNA, m.CHEM, *m.GEM)], axis=0)
    return kernels, static


def target(t, rows, state):
    request = t.key.iloc[rows].to_list()
    if state == "mean":
        scores = s.table(pred.OUT / "checks.csv").set_index("id", verify_integrity=True)
        return scores.loc[request, "min_direct"].to_numpy()
    z = s.table(pred.OUT / "hb.csv.gz")
    opposite = 2 if state == "rep1" else 1
    part = z[z.processing.eq(b.MAIN) & z.replicate.eq(opposite)].set_index(
        "id", verify_integrity=True
    )
    return part.loc[request, "direct"].to_numpy()


def file(state, arm, k, f):
    return ROOT / "fits" / f"{state}-{arm.replace(' ', '-')}-{k}-{int(100 * f)}.json.gz"


def forecast(t, state, prepared, k, f, refit, check):
    tr, te = data.split(t, k, f)
    y = target(t, tr, state)
    x, z, raw = m.stack(t, *prepared, tr, te, y)
    out = t.iloc[te][["key", "family", "fold"]].copy().reset_index(drop=True)
    meta = []
    for arm in m.ARMS:
        path = file(state, arm, k, f)
        fresh = refit and (check or not path.exists())
        callback = (
            fit.pg.train
            if fresh
            else fit.replay(json.loads(gzip.decompress(path.read_bytes())))
        )
        scores, log, dg = m.pick(arm, x, z, y, t.family.to_numpy()[tr], callback)

        def digest(v):
            return hashlib.sha256(np.asarray(v, dtype="<f8").tobytes()).hexdigest()

        log.update(
            train=t.key.iloc[tr].tolist(),
            test=t.key.iloc[te].tolist(),
            series=data.SERIES[k],
            arm=arm,
            state=state,
            fraction=f,
            inputs=digest(np.vstack((x, z))),
            target=digest(y),
        )
        s.save(path, log, check or not fresh)
        for name, col in scores.items():
            raw[arm + " / " + name] = col
        meta.extend(dict(**rec, state=state, fold=k, fraction=f) for rec in dg)
    score = pd.DataFrame(raw)
    if not np.isfinite(score.to_numpy()).all():
        raise ValueError("Invalid response")
    print(state, k, f, len(y), len(te), len(score.columns), flush=True)
    return pd.concat([out, score], axis=1).assign(
        state=state, fraction=f
    ), pd.DataFrame(meta)


def rules(frame):
    return [n for n in frame if n not in {"key", "family", "fold", "state", "fraction"}]


def choices(t, z):
    out = []
    for (state, f), q in z.groupby(["state", "fraction"]):
        if not q.key.is_unique or set(q.key) != set(t.key):
            raise ValueError("Incomplete groups")
        for k in rules(z):
            top = (
                q.sort_values(["fold", k, "key"], ascending=[True, False, True])
                .groupby("fold")
                .head(m.PER_SERIES)
            )
            if len(top) != 10:
                raise ValueError("Budget")
            out.append(
                pd.DataFrame(
                    {
                        "state": state,
                        "rule": k,
                        "fraction": f,
                        "id": top.key,
                        "fold": top.fold,
                        "score": top[k],
                        "rank": top.groupby("fold").cumcount() + 1,
                    }
                )
            )
    board = pd.concat(out, ignore_index=True)
    selected = board[board.fraction.eq(1) & board.state.eq("mean")]
    return board, {k: g.id.tolist() for k, g in selected.groupby("rule")}


def manifest():
    files = [
        ROOT / k
        for k in [
            "inputs.json",
            "inference.json",
            "scores.csv.gz",
            "training.csv",
            "choices.csv.gz",
        ]
    ]
    files.extend(
        s.HERE / k
        for k in [
            "response_fit.py",
            "response_model.py",
            "warning_fit.py",
            "warning_model.py",
            "bronchial/hb.csv.gz",
            "bronchial/checks.csv",
        ]
    )
    files.extend([ROUND / "round.json", ROUND / "picks.json"])
    paths = [
        file(u, arm, k, f)
        for u in STATES
        for arm in m.ARMS
        for k in (0, 1)
        for f in data.FRACTIONS
    ]
    if set(paths) != set((ROOT / "fits").glob("*.json.gz")):
        raise ValueError("Missing fit")
    return {str(k.relative_to(s.ROOT.parent)): s.stamp(k) for k in [*files, *paths]}


def frozen():
    t = data.frozen()
    if json.loads((ROOT / "lock.json").read_text()) != manifest():
        raise ValueError("Changed prediction")
    z = s.table(ROOT / "scores.csv.gz")
    board, picks = choices(t, z)
    s.save(ROOT / "choices.csv.gz", board, True)
    s.save(ROUND / "picks.json", picks, True)
    return t, z, board


def run(path, states, refit, check):
    if fit.pg.RELEASE != "0.19.0" or fit.pg.STEPS[-1] != 1200:
        raise ValueError("Wrong release")
    fwstate = fw.stored()
    t = fwstate[0]
    cell = readouts(fwstate)
    measurements = sources(path, t)
    rows = []
    for name in states or STATES:
        kernels = prepare(name, t, measurements, cell)
        for f in data.FRACTIONS:
            for k in range(len(data.SERIES)):
                rows.append(forecast(t, name, kernels, k, f, refit, check))
    if states:
        return
    parts, meta = zip(*rows, strict=True)
    z = pd.concat(parts, ignore_index=True)
    board, picks = choices(t, z)
    design = {
        "title": "COPD · does the full response help us choose?",
        "design": "Historical transfer of rankings between two screening series with all shared families excluded from training.",
        "endpoint": "Positive measured RNA direction in two bronchial readings at one amount. No function or safety test.",
        "source": "research/treatment/current_v17/BRONCHIAL_LEARNING.md",
    }
    for k, v in [
        (ROOT / "scores.csv.gz", z),
        (ROOT / "training.csv", pd.concat(meta, ignore_index=True)),
        (ROOT / "choices.csv.gz", board),
        (ROUND / "round.json", design),
        (ROUND / "picks.json", picks),
    ]:
        s.save(k, v, check)
    s.save(ROOT / "lock.json", manifest(), check)
    frozen()
    print(len(picks), "lists", flush=True)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("archive", type=Path)
    arg.add_argument("--refit", action="store_true")
    arg.add_argument("--check", action="store_true")
    arg.add_argument("--states", nargs="+", choices=STATES)
    param = arg.parse_args()
    run(param.archive, param.states, param.refit, param.check)
