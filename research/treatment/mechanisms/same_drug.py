"""Same compound across two cell lines. Fit context differences on training RNA only."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from enrol import CACHE, CELL, loaded, save
from forecast import SIZES, bits_kernel, chemical, cosine, curve, language, regression
from represent import tensor_digest
from responses import average, norm, raw

HERE = Path(__file__).resolve().parent
PAIRS = {
    ("copd", "osteo"): (299, 81, 80),
    ("copd", "alz"): (275, 58, 57),
    ("osteo", "alz"): (108, 32, 32),
}
ZERO = "No difference"
MEAN = "Mean difference"
CHEM = "Chemistry"
FP = "Fingerprint"
PREFIX = "CellGemma prefix"
D = "ParticleGAN difference"
Q = "Measured difference"
MAIN = "ParticleGAN interaction"
OBS = "Measured interaction"
AVG = "ParticleGAN average interaction"
ADD = "ParticleGAN additive"
ADD_OBS = "Measured additive"
SEP = "Linked per line"
SEP_OBS = "Measured per line"
RULES = (ZERO, MEAN, FP, CHEM, PREFIX, D, Q, MAIN, OBS, AVG, ADD, ADD_OBS, SEP, SEP_OBS)
CHECKS = (MEAN, CHEM, OBS, SEP)


def aligned(first, second):
    for frame in (first, second):
        if not frame.key.is_unique or frame.test.dtype != bool:
            raise ValueError("Ambiguous drugs")
    keys = sorted(set(first.key) & set(second.key))
    ix = [pd.Index(x.key).get_indexer(keys) for x in (first, second)]
    l, r = (
        x.iloc[j].reset_index(drop=True)
        for x, j in zip((first, second), ix, strict=True)
    )
    pd.testing.assert_frame_equal(l, r, check_exact=True)
    if l.empty or l.groupby("family").test.nunique().max() != 1:
        raise ValueError("Overlapping family")
    return l, ix


def overlap(pair, base):
    t, ix = aligned(*[base[d] for d in pair])
    m = t.test.to_numpy()
    if (
        (~m).sum() != PAIRS[pair][0]
        or m.sum() != PAIRS[pair][1]
        or t.loc[m, "family"].nunique() != PAIRS[pair][2]
    ):
        raise ValueError("Coverage")
    return t, ix


def select(data, idx):
    return {k: np.take(v, idx, axis=1 if k == "assay" else 0) for k, v in data.items()}


def matched(x, y):
    for col in ("fingerprint", "chemberta", "assay", "readout"):
        np.testing.assert_allclose(x[col], y[col], rtol=1e-5, atol=1e-6)
    return x


def interaction(base, change):
    """Using a product kernel adds interactions without expanding a tensor of features."""
    return (base + change + base * change) / 3


def geometry(c, d, tr):
    """Compare how compounds are separated in the two inputs."""

    def center(k):
        x = k[np.ix_(tr, tr)]
        return x - x.mean(axis=0) - x.mean(axis=1)[:, None] + x.mean()

    a, b = map(center, (c, d))
    den = np.linalg.norm(a) * np.linalg.norm(b)
    u, v = np.triu_indices(len(tr), 1)
    return {
        "alignment": (a * b).sum() / den if den > 0 else None,
        "median_kernel_change": np.median(abs(a - b)[u, v]),
    }


def states(u, v, tr):
    kernels = {}
    for kind in ("separate", "direct"):
        kernels[kind] = (
            cosine(u[kind], tr),
            cosine(v[kind], tr),
            cosine(u[kind] - v[kind], tr),
        )
    return kernels


def predict_pair(chem, u, v, tr, te, ya, yb):
    if (
        len(set(tr) & set(te))
        or not len(te)
        or len(tr) != len(ya)
        or ya.shape != yb.shape
    ):
        raise ValueError("Split")
    fp = bits_kernel(chem["fingerprint"])
    c = (
        fp
        + cosine(chem["chemberta"], tr)
        + np.mean([cosine(w, tr) for w in chem["assay"]], axis=0)
    ) / 3
    s = states(u, v, tr)
    a, b, d = s["separate"]
    l, r, q = s["direct"]
    z = cosine((u["separate"] + v["separate"]) / 2, tr)
    k = {
        FP: fp,
        CHEM: c,
        PREFIX: cosine((u["prefix"] + v["prefix"]) / 2, tr),
        D: d,
        Q: q,
        MAIN: interaction(c, d),
        OBS: interaction(c, q),
        AVG: interaction(c, z),
        ADD: (c + d) / 2,
        ADD_OBS: (c + q) / 2,
    }
    target = ya - yb
    pred = {
        ZERO: np.zeros((len(te), ya.shape[1])),
        MEAN: np.tile(target.mean(0), (len(te), 1)),
    }
    pred.update({name: regression(gram, tr, te, target) for name, gram in k.items()})
    for key, left, right in [(SEP, a, b), (SEP_OBS, l, r)]:
        pred[key] = regression((3 * c + left) / 4, tr, te, ya) - regression(
            (3 * c + right) / 4, tr, te, yb
        )
    if tuple(pred) != RULES or not all(np.isfinite(x).all() for x in pred.values()):
        raise ValueError("Missing forecast")
    diag = []
    for name, left, right in [
        ("cell difference", d, q),
        ("linked interaction", k[MAIN], k[OBS]),
        ("chemistry versus cell difference", c, d),
    ]:
        diag.append(dict(comparison=name, **geometry(left, right, tr)))
    return pred, diag


def statistics(u, v):
    rows = []
    for key in ("prefix", "separate", "direct"):
        first, second = u[key], v[key]
        diff = first - second
        angle = (
            np.arccos(np.clip((norm(first) * norm(second)).sum(axis=1), -1, 1))
            * 180
            / np.pi
        )
        rows.append(
            {
                "feature": key,
                "n": len(first),
                "identical": int(np.sum(np.all(first == second, axis=1))),
                "median_angle_degrees": np.median(angle),
                "median_difference": np.median(np.linalg.norm(diff, axis=1)),
                "centered_rms": np.sqrt(np.mean((diff - diff.mean(axis=0)) ** 2)),
            }
        )
    return rows


def tag(pair):
    return "-".join(CELL[p] for p in pair)


def file(pair):
    return CACHE / ("contexts-" + tag(pair) + ".npz")


def build(pairs, write):
    frames, values = raw(False)
    if any(x.test.any() or set(x.use) != {"target"} for x in frames.values()):
        raise ValueError("Reserved RNA supplied")
    needed = set(sum(list(pairs), ()))
    base = {d: loaded(d) for d in needed}
    chem = {d: chemical(d, base[d]) for d in needed}
    hidden = {d: language(d, base[d]) for d in needed}
    for pair in pairs:
        t, indices = overlap(pair, base)
        x = matched(*(select(chem[k], j) for k, j in zip(pair, indices, strict=True)))
        u, v = (select(hidden[k], j) for k, j in zip(pair, indices, strict=True))
        ya, yb = [average(values, frames[k], t.key, "target") for k in pair]
        te = np.flatnonzero(t.test)
        if not (np.isnan(ya[te]).all() and np.isnan(yb[te]).all()):
            raise ValueError("Held labels")
        fixed = HERE / ("pair-" + tag(pair))
        save(fixed / "compounds.csv", t.loc[t.test, ["key", "name", "family"]], write)
        save(fixed / "context.csv", pd.DataFrame(statistics(u, v)), write)
        desc = []
        lines = []
        payload = {}
        for fraction in SIZES:
            tr = curve(t, fraction)
            if set(t.family.iloc[tr]) & set(t.family.iloc[te]) or t.test.iloc[tr].any():
                raise ValueError("Family leak")
            out, diag = predict_pair(x, u, v, tr, te, ya[tr], yb[tr])
            lines.extend(dict(size=fraction, **row) for row in diag)
            for name, a in out.items():
                payload[str(fraction) + "__" + name] = a
                desc.append(
                    {
                        "size": fraction,
                        "train": len(tr),
                        "families": t.family.iloc[tr].nunique(),
                        "held": len(te),
                        "method": name,
                        "training_ids": tensor_digest(
                            t.key.iloc[tr].to_numpy(dtype=str)
                        ),
                        "target_hash": tensor_digest(ya[tr] - yb[tr]),
                        "forecast": tensor_digest(a),
                    }
                )
            print(tag(pair), fraction, len(tr), len(te), len(out), flush=True)
        save(fixed / "alignment.csv", pd.DataFrame(lines), write)
        save(fixed / "predicted.csv", pd.DataFrame(desc), write)
        if write:
            np.savez_compressed(file(pair), **payload)
        with np.load(file(pair), allow_pickle=False) as cache:
            if set(cache.files) != set(payload):
                raise ValueError("Incomplete forecast")
            for key, x in payload.items():
                np.testing.assert_array_equal(cache[key], x)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--pair", nargs="+", choices=list(map(tag, PAIRS)))
    a = p.parse_args()
    build([x for x in PAIRS if not a.pair or tag(x) in a.pair], a.write)
