"""Learn drug response from training families only. No target labels at prediction time."""

import argparse
import hashlib
import json
import math

import numpy as np
import pandas as pd
from scipy.linalg import solve
from sklearn.feature_extraction.text import CountVectorizer

from enrol import CACHE, CELL, PROJECTS, loaded, place, save
from represent import tensor_digest, unpack
from responses import area, average, norm, opposition, raw, score_dir

MEAN = "Training mean"
THREE = "Three neighbors"
FP = "Fingerprint"
WORDS = "Character counts"
CHEM = "ChemBERTa"
ASSAY = "Assay networks"
PREFIX = "CellGemma prefix"
STATE = "CellGemma with ParticleGAN"
BASE = "Combined chemistry"
NOPRO = "Linked with prefix"
OBS = "Linked with measured state"
MAIN = "Linked with ParticleGAN"
BLIND = (MEAN, THREE, FP, WORDS, CHEM, ASSAY, PREFIX, BASE, NOPRO)
FULL = (*BLIND, STATE, OBS, MAIN)
SIZES = (0.25, 0.5, 1.0)
SLOTS = 10
TITLE = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}


def centered(x, train):
    z = np.asarray(x, dtype=float)
    return norm(z - z[train].mean(axis=0))


def cosine(z, train):
    a = centered(z, train)
    return a @ a.T


def bits_kernel(x):
    b = np.asarray(x, dtype=float)
    ab = b @ b.T
    n = b.sum(axis=1)
    den = n[:, None] + n[None, :] - ab
    return np.divide(ab, den, out=np.zeros_like(ab), where=den > 0)


def chemical(s, t):
    with np.load(CACHE / (s + "-chemical.npz"), allow_pickle=False) as saved:
        np.testing.assert_array_equal(t.key, saved["keys"])
        cfg = json.loads((place(s) / "arrays.json").read_text())
        data = {}
        for k, ref in cfg.items():
            y = saved[k]
            if (
                list(y.shape) != ref["shape"]
                or tensor_digest(y) != ref["sha256"]
                or not np.isfinite(y).all()
            ):
                raise ValueError("Input hashes")
            data[k] = y
        return data


def language(s, t):
    with np.load(place(s) / "states.npz", allow_pickle=False) as ar:
        np.testing.assert_array_equal(ar["keys"], ["blank", *t.key])
        z = {}
        for k in ("prefix", "separate", "direct"):
            x = unpack(ar[k]).astype(float)
            if x.shape != (len(t) + 1, 2560) or not np.isfinite(x).all():
                raise ValueError("Invalid hidden states")
            z[k] = x[1:] - x[0]
        return z


def kernels(data, t, train):
    words = CountVectorizer(
        analyzer="char", ngram_range=(2, 4), lowercase=False, dtype=np.float64
    )
    text = t.name + " " + t.smiles
    words.fit(text.iloc[train])
    matrix = words.transform(text).toarray()
    chem = cosine(data["chemberta"], train)
    fp = bits_kernel(data["fingerprint"])
    tau = np.mean([cosine(b, train) for b in data["assay"]], axis=0)
    out = {
        FP: fp,
        CHEM: chem,
        ASSAY: tau,
        WORDS: cosine(matrix, train),
        BASE: (fp + chem + tau) / 3,
    }
    if "prefix" in data:
        out[PREFIX] = cosine(data["prefix"], train)
        out[STATE] = cosine(data["separate"], train)
        for a, z in [
            (NOPRO, out[PREFIX]),
            (MAIN, out[STATE]),
            (OBS, cosine(data["direct"], train)),
        ]:
            out[a] = (fp + chem + tau + z) / 4
    return out


def regression(k, train, test, y):
    if len(train) != len(y) or not np.isfinite(y).all():
        raise ValueError("Only training labels allowed")
    avg = y.mean(axis=0)
    w = solve(
        k[np.ix_(train, train)] + np.eye(len(train)),
        y - avg,
        assume_a="pos",
        check_finite=True,
    )
    return avg + k[np.ix_(test, train)] @ w


def predict(data, t, train, test, y):
    if (
        set(train) & set(test)
        or not t.key.is_monotonic_increasing
        or not t.key.is_unique
    ):
        raise ValueError("Bad split or tie order")
    if set(t.iloc[train].family) & set(t.iloc[test].family):
        raise ValueError("Family leakage")
    mats = kernels(data, t, train)
    pred = {MEAN: np.tile(y.mean(axis=0), (len(test), 1))}
    knn = np.argsort(-mats[FP][np.ix_(test, train)], axis=1, kind="stable")[:, :3]
    pred[THREE] = y[knn].mean(axis=1)
    for key, gram in mats.items():
        pred[key] = regression(gram, train, test, y)
    return pred


def curve(a, fraction):
    train = a[~a.test]
    families = sorted(
        train.family.unique(),
        key=lambda k: hashlib.sha256(("learning|" + k).encode()).digest(),
    )
    n = math.ceil(len(families) * fraction)
    return train.index[train.family.isin(families[:n])].to_numpy()


def threshold(values):
    return max(0.05, float(np.quantile(values, 0.90, method="linear")))


def prepare(s, info, values, write, chem_only=False):
    t = loaded(s)
    training = np.flatnonzero(~t.test)
    test = np.flatnonzero(t.test)
    if info.test.any() or set(info.use) != {"target"}:
        raise ValueError("Forbidden measurements")
    raw_vectors = average(values, info, t.key, "target")
    axis = score_dir(s, values.columns, write)
    if (
        not np.isnan(raw_vectors[test]).all()
        or not np.isfinite(raw_vectors[training]).all()
    ):
        raise ValueError("Invalid training response")
    data = chemical(s, t)
    if not chem_only:
        data.update(language(s, t))
    print(
        s,
        "train",
        len(training),
        "held",
        len(test),
        "eligible genes",
        np.isfinite(axis).sum(),
    )
    payload = {}
    records = []
    for size in SIZES:
        train = curve(t, size)
        y = raw_vectors[train]
        threshold_score = threshold(opposition(y, axis))
        pred = predict(data, t, train, test, y)
        print(
            s,
            size,
            len(train),
            t.iloc[train].family.nunique(),
            threshold_score,
            flush=True,
        )
        if not chem_only and set(pred) != set(FULL):
            raise ValueError("Methods missing")
        for method, p in pred.items():
            if not np.isfinite(p).all():
                raise ValueError("Prediction failed")
            label = str(size) + "__" + method
            payload[label] = p
            records.append(
                {
                    "fraction": size,
                    "method": method,
                    "train": len(train),
                    "families": int(t.iloc[train].family.nunique()),
                    "threshold": threshold_score,
                    "sha256": tensor_digest(p),
                }
            )
    if chem_only:
        return
    target = place(s)
    save(target / "forecast.csv", pd.DataFrame(records), write)
    if write:
        np.savez_compressed(CACHE / (s + "-forecasts.npz"), **payload)
    with np.load(CACHE / (s + "-forecasts.npz"), allow_pickle=False) as ar:
        for key, p in payload.items():
            np.testing.assert_array_equal(ar[key], p)
    rank = t.loc[test, ["key", "family", "name"]].copy()
    selections = {}
    for method in FULL:
        rank[method] = opposition(pred[method], axis)
        selections[method] = (
            rank.sort_values([method, "key"], ascending=[False, True])
            .key.head(SLOTS)
            .tolist()
        )
    save(target / "ranking.csv", rank, write)
    save(area(s) / "picks.json", selections, write)
    save(
        area(s) / "round.json",
        {
            "title": TITLE[s] + " · predict drug RNA across chemical families",
            "endpoint": f"Measured 24 h RNA opposition in {CELL[s]} at 10 µM above {threshold_score:.6f} (full precision in forecast.csv).",
            "design": f"Retrospective transfer to {len(test)} reserved compounds after fitting to {len(training)}. One slot per compound. No evidence of functional benefit from RNA alone.",
            "source": "research/treatment/mechanisms/PROTOCOL.md",
        },
        write,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument(
        "--chem-only",
        action="store_true",
        help="Exercise training and chemical features before GPU completion",
    )
    cli.add_argument("--project", choices=PROJECTS, nargs="+")
    opt = cli.parse_args()
    train_frames, signatures = raw(False)
    for d in opt.project or PROJECTS:
        prepare(d, train_frames[d], signatures, opt.write, opt.chem_only)
