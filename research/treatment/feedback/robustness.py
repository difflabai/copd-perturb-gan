"""Stress-test the proposal controls without retuning the three historical decisions."""

import argparse
import json
from dataclasses import replace

import numpy as np
import pandas as pd

# isort: off
from membership import TASKS, directory, panel, read, round_dir, save
from fitness import W, held, sources
from choose import CONTROL, ELITE, FRESH, NORMAL, PRIMARY_NAME, tag
from propose import SEEDS, gaussian

RUNS = np.arange(100000, 202400, 100)
REMOVED = {
    "full": [],
    "no_state": [8, 10],
    "no_cellgemma": [5, 7, 8, 9, 10],
    "no_neural": list(range(3, 11)),
    "no_initial": [],
    "shuffle": [],
}


def modify(p, mode):
    x = p.x.copy()
    drop = REMOVED[mode]
    if drop:
        x[:, drop] = 0
        x[:, 13] = np.delete(x[:, :11], drop, axis=1).std(1)
    if mode == "no_initial":
        x[:, 14] = 0
    return replace(p, x=x)


def orders(p, vectors):
    # Last axis of vectors holds the 16 preferences. Group all settings here.
    if vectors.shape[-1] != 16 or not np.isfinite(vectors).all():
        raise ValueError("Invalid preferences")
    flat = vectors.reshape(-1, 16)
    values = flat[:, :15] @ p.x.T
    sim = np.zeros_like(values)
    ids = np.empty((len(flat), 5), dtype=int)
    for i in range(5):
        new = (values + sim * flat[:, 15:]).argmax(1)
        ids[:, i] = new
        values[np.arange(len(flat)), new] = -np.inf
        np.maximum(sim, p.fp[new], out=sim)
    return ids.reshape(*vectors.shape[:-1], 5)


def shuffle_blocks(keys, labels, rng):
    # Order already sorted by parent key within each family.
    out = labels.copy()
    families = {}
    for i, key in enumerate(keys):
        families.setdefault(key, []).append(i)
    groups = {}
    for block in families.values():
        groups.setdefault(len(block), []).append(block)
    for group in groups.values():
        ix = np.array(group)
        out[ix] = labels[rng.permutation(ix, axis=0)]
    return out


def ranks(groups, w, maps, rngs=None):
    if len(groups) != 2 or any(p.y is None for p in groups):
        raise ValueError("Expected two labeled batches")
    n, m, _ = w.shape
    scores = np.zeros((n, m, 3), dtype=int)
    for p in groups:
        y = np.broadcast_to(p.y, (n, len(p.ids)))
        if rngs is not None:
            fam = maps.loc[p.keys].to_numpy()
            y = np.stack([shuffle_blocks(fam, p.y, r) for r in rngs])
        vals = y[np.arange(n)[:, None, None], orders(p, w)]
        scores[:, :, 0] += vals[:, :, :3].sum(-1)
        scores[:, :, 1] += (vals[:, :, :3] > 0).sum(-1)
        scores[:, :, 2] += vals.sum(-1)
    # Stable ties select earlier draws exactly as in fitness.compare.
    return np.lexsort((-scores[:, :, 2], -scores[:, :, 1], -scores[:, :, 0]), axis=1)


def controller_weights(a, b, mode, seeds, maps):
    n = len(seeds)
    first, second = ([modify(p, mode) for p in stage] for stage in (a, b))
    uniform = np.stack(
        [np.random.default_rng(s).uniform(-1, 1, (88, 16)) for s in seeds]
    )
    raw = uniform[:, :64]
    rngs = [np.random.default_rng(s + 27) for s in seeds] if mode == "shuffle" else None
    ix = ranks(first, raw, maps, rngs)
    elite = raw[np.arange(n)[:, None], ix[:, :20]]
    v = np.stack([gaussian(q, s) for q, s in zip(elite, seeds, strict=True)])
    options = np.concatenate((v, uniform[:, 64:]), axis=1)
    # One shuffled set shared by both methods within this stage.
    ix = ranks(second, options, maps, rngs)
    i = np.arange(n)
    normal = ix[ix < 24].reshape(n, 24)[:, 0]
    uniform = ix[ix >= 24].reshape(n, 24)[:, 0]
    picks = {
        NORMAL: options[i, normal],
        FRESH: options[i, uniform],
        ELITE: elite.mean(1),
        NORMAL + " first": options[:, 0],
        FRESH + " first": options[:, 24],
    }
    return picks


def proposals(a, b, t, mode, seeds, maps):
    target = modify(t, mode)
    picks = controller_weights(a, b, mode, seeds, maps)
    return {k: orders(target, w) for k, w in picks.items()}


def tallies(ids, y):
    s = y[ids]
    return np.column_stack([(s == 1).sum(1), (s == -1).sum(1), s.sum(1)])


def verify(d, a, b, t, maps):
    picks = json.loads((round_dir(d) / "picks.json").read_text())
    orders_by_method = proposals(a, b, t, "full", SEEDS, maps)
    for k in [NORMAL, FRESH, ELITE]:
        for seed, ids in zip(SEEDS, orders_by_method[k], strict=True):
            if t.ids[ids].tolist() != picks[tag(k, seed)]:
                raise ValueError("Control replay mismatch")
    if t.y is not None:
        raise ValueError("Target leak")
    return picks


def archived(d, t, y, picks, write):
    base = directory(d)
    hist = read(base / "history.csv.gz")
    metric = []
    for k in [PRIMARY_NAME, CONTROL]:
        for seed in SEEDS:
            s = hist[
                hist["mode"].eq("full")
                & hist.method.eq(k)
                & hist.seed.eq(seed)
                & hist.stage.eq("selection")
            ]
            if s.empty:
                if tag(k, seed) in picks:
                    raise ValueError("Missing proposals")
                continue
            if len(s) != 24 or s.retained.sum() != 1:
                raise ValueError("Unaudited proposal set")
            ids = orders(t, s[W].to_numpy(float))
            j = np.flatnonzero(s.retained).item()
            if t.ids[ids[j]].tolist() != picks[tag(k, seed)]:
                raise ValueError("Archive winner mismatch")
            z = tallies(ids, y)
            m = {
                "method": k,
                "seed": seed,
                "target_sets": len({tuple(sorted(r)) for r in ids}),
                "winner": int(s["index"].iloc[j]),
            }
            for i, name in enumerate(["hits", "warning", "net"]):
                m[name] = int(z[j, i])
                m[name + "_average"] = float(z[:, i].mean())
                m[name + "_gain"] = m[name] - m[name + "_average"]
                m[name + "_min"] = int(z[:, i].min())
                m[name + "_max"] = int(z[:, i].max())
            metric.append(m)
    save(base / "stability/archived.csv", pd.DataFrame(metric), write)


def contrast(a, b, mode, name):
    out = {"method": name, "against": mode}
    for j, v in enumerate(["hits", "warning", "net"]):
        z = a[:, j] - b[:, j]
        out[v + "_delta"] = z.mean()
        out[v + "_higher"] = int((z > 0).sum())
        out[v + "_tie"] = int((z == 0).sum())
        out[v + "_lower"] = int((z < 0).sum())
    return out


def repeats(d, write):
    root = directory(d)
    loc = root / "stability"
    groups = sources(d, "full")
    a, b = groups["initial"], groups["selection"]
    t = held(d)
    frame = panel(d)
    fm = frame.drop_duplicates("inchi").set_index("inchi").group
    if frame.groupby("inchi").group.nunique().max() != 1:
        raise ValueError("Unstable chemical families")
    picks = verify(d, a, b, t, fm)
    runs = {}
    for mode in REMOVED:
        chunks = [
            proposals(a, b, t, mode, slice_, fm) for slice_ in np.array_split(RUNS, 32)
        ]
        for k in chunks[0]:
            runs[mode, k] = np.concatenate([x[k] for x in chunks], axis=0)
    # No targets entered a search. Join all measurements after recording choices.
    measured = (
        read(root / "measured.csv").set_index("id", verify_integrity=True).loc[t.ids]
    )
    np.testing.assert_array_equal(t.keys, measured.inchi)
    y = measured.reward.to_numpy()
    archived(d, t, y, picks, write)
    summary, top, paired = [], [], []
    records = []
    for (mode, k), ids in runs.items():
        counts = tallies(ids, y)
        hit, warn, net = counts.T
        if not (len(ids) == 1024 and (np.diff(np.sort(ids, axis=1), axis=1) > 0).all()):
            raise ValueError("Invalid subsets")
        fq = np.bincount(ids.ravel(), minlength=len(t.ids))
        best = np.argsort(-fq, kind="stable")[:5]
        top.extend(
            {
                "mode": mode,
                "method": k,
                "rank": j + 1,
                "id": t.ids[i],
                "selected": int(fq[i]),
                "outcome": measured.iloc[i].outcome,
                "warning": bool(measured.iloc[i].warning),
            }
            for j, i in enumerate(best)
        )
        summary.append(
            dict(
                mode=mode,
                method=k,
                n=len(ids),
                mean_hits=hit.mean(),
                mean_warning=warn.mean(),
                mean_net=net.mean(),
                all_five=(hit == 5).mean(),
                consensus_hits=int((y[best] > 0).sum()),
                consensus_warnings=int((y[best] < 0).sum()),
                **{"with_" + str(i): int((hit == i).sum()) for i in range(6)},
            )
        )
        records.append(
            pd.DataFrame(
                dict(
                    mode=mode,
                    method=k,
                    population=RUNS,
                    **{f"slot_{j + 1}": ids[:, j] for j in range(5)},
                    hits=hit,
                    warnings=warn,
                    net=net,
                )
            )
        )
        if mode != "full":
            paired.append(contrast(tallies(runs["full", k], y), counts, mode, k))
        elif k in [NORMAL, FRESH]:
            paired.append(
                contrast(
                    counts, tallies(runs["full", k + " first"], y), "unselected", k
                )
            )
    for name, f in [
        ("repeats", pd.DataFrame(summary)),
        ("consensus", pd.DataFrame(top)),
        ("paired", pd.DataFrame(paired)),
        (
            "lookup",
            pd.DataFrame(
                {"index": np.arange(len(t.ids)), "id": t.ids, "inchi": t.keys}
            ),
        ),
    ]:
        save(loc / (name + ".csv"), f, write)
    save(loc / "picks.csv.gz", pd.concat(records, ignore_index=True), write)
    print(
        d,
        pd.DataFrame(summary).query('method == "Gaussian"').to_string(index=False),
        sep="\n",
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--study", choices=TASKS)
    args = p.parse_args()
    for d in [args.study] if args.study else TASKS:
        repeats(d, args.write)
