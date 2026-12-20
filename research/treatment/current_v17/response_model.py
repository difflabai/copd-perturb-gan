"""Fit cross-series predictions with a family-excluded inner regression."""

import numpy as np
from scipy.linalg import solve

import warning_model as m

FULL = "All"
NO_CELL = "No CellGemma"
NO_GEN = "No generator contexts"
ARMS = [FULL, NO_CELL, NO_GEN]
SOURCES = ("Panel", "A549", "Other")
DIRECT = [
    "Panel direct",
    "Panel compressed",
    "Panel ParticleGAN",
    "A549 direct",
    "Other direct",
]
RNA = [k + " RNA" for k in SOURCES]
SIX = ["Six " + k for k in ["direct", "compressed", "ParticleGAN"]]
CHEM = "Chemical structure"
GEM = ["CellGemma " + k for k in ["reference", "direct", "projected", "generated"]]
COMBO = "Eight kernels"
TEXT = "Drug text"
LAB = "Three RNA panels"
FEATURES = [*DIRECT, *RNA, *SIX, CHEM, *GEM]
OMIT = {
    FULL: [],
    NO_CELL: GEM,
    NO_GEN: ["Panel ParticleGAN", "Six ParticleGAN", "CellGemma generated"],
}
DROP = {arm: [FEATURES.index(k) for k in names] for arm, names in OMIT.items()}
MEAN = "Average"
REG = "Linear regression"
FIXED = "Original best"
EXAMPLES = "Example mean"
FORCED = "Replace starter"
PG = m.MAIN
RANDOM = "Random search"
LOCAL = "Local search"
SEARCH = [PG, RANDOM, LOCAL]
PER_SERIES = 5


def cosine(x):
    den = np.linalg.norm(x, axis=1, keepdims=True)
    if not np.isfinite(den).all() or min(den[:, 0]) <= 1e-12:
        raise ValueError("Empty feature")
    u = x / den
    return u @ u.T


def fit(kernel, tr, y, te):
    if len(y) != len(tr) or not np.isfinite(y).all() or not len(te):
        raise ValueError("Check training outcomes")
    xx = kernel[np.ix_(tr, tr)]
    zx = kernel[np.ix_(te, tr)]
    mean = xx.mean(0)
    yy = y - y.mean()
    train = xx - mean - mean[:, None] + mean.mean()
    test = zx - mean - zx.mean(1, keepdims=True) + mean.mean()
    return y.mean() + test @ solve(train + np.eye(len(tr)), yy, assume_a="pos")


def stack(q, kernels, static, tr, te, y):
    if (
        not np.array_equal(np.sort(tr), tr)
        or not np.array_equal(np.sort(te), te)
        or len(tr) != len(y)
    ):
        raise ValueError("Index order")
    if set(q.family.iloc[tr]) & set(q.family.iloc[te]) or set(q.series.iloc[tr]) & set(
        q.series.iloc[te]
    ):
        raise ValueError("Overlapping data")
    fam = q.family.to_numpy()[tr]
    output = {key: v[te] for key, v in static.items()}
    output.update({key: fit(kernel, tr, y, te) for key, kernel in kernels.items()})
    train = []
    for key in FEATURES:
        if key in static:
            train.append(static[key][tr])
            continue
        col = np.empty(len(tr))
        for family in np.unique(fam):
            own = fam == family
            col[own] = fit(kernels[key], tr[~own], y[~own], tr[own])
        train.append(col)
    inside = np.column_stack(train)
    outside = np.column_stack([output[k] for k in FEATURES])
    if not np.isfinite(inside).all() or not np.isfinite(outside).all():
        raise ValueError("Missing features")
    # m.midrank uses the centered -1 to 1 scale. The raw 0.5 midpoint maps to zero.
    return m.midrank(inside, inside), m.midrank(inside, outside), output


def masked(x, z, label):
    u, v = x.copy(), z.copy()
    u[:, DROP[label]] = 0.0
    v[:, DROP[label]] = 0.0
    return u, v


def pairs(fam, y):
    return np.where((y[:, None] > y) & (fam[:, None] != fam))


def pct(y):
    return m.midrank(y[:, None], y[:, None]).ravel()


def pick(arm, x, z, y, fam, callback):
    x, z = masked(x, z, arm)
    tasks = pairs(fam, y)
    if not len(tasks[0]):
        raise ValueError("No informative differences")
    p, log = m.search(x, tasks, callback)
    if len(log["runs"]) != 2:
        raise ValueError("Both seeds")
    original = max(log["original"])
    start = p[FIXED]
    prediction = {
        FIXED: z @ start,
        EXAMPLES: z @ p[EXAMPLES],
        FORCED: z @ p[PG],
        REG: m.linear(x, pct(y), z),
        MEAN: z.mean(1),
    }
    meta = []
    stash = {key: [] for key in SEARCH}
    examples = np.random.default_rng(m.SEED).uniform(-1, 1, (64, 16))[log["selected"]]
    for j, (seed, run) in enumerate(zip(m.SEEDS, log["runs"], strict=True)):
        if run["status"] != "completed" or run["steps"][-1]["step"] != 1200:
            raise ValueError("Failed fit")
        rng = np.random.default_rng(seed)
        draws = rng.uniform(-1, 1, (24, 16))
        local = (examples[rng.integers(0, 24, 24)] + rng.normal(0, 0.1, (24, 16))).clip(
            -1, 1
        )
        generated = np.clip(np.asarray(run["steps"][-1]["raw"]), -1, 1)
        for key, w in zip(SEARCH, (generated, draws, local), strict=True):
            best, i, t = m.preference(w, x, tasks)
            if run["choices"][key] != {"index": i, "training": t}:
                raise ValueError("Wrong winner")
            chosen = best if t > original else start
            stash[key].append(chosen)
            prediction[key + " " + str(seed)] = z @ chosen
            rank = np.argsort(-(z @ w.T), axis=0, kind="stable")[:PER_SERIES]
            distinct = np.unique(np.sort(rank, axis=0), axis=1).shape[1]
            meta.append(
                {
                    "seed": seed,
                    "method": key,
                    "arm": arm,
                    "training": len(x),
                    "pairs": len(tasks[0]),
                    "starting": original,
                    "proposed": t,
                    "distinct": distinct,
                    "replaced": t > original,
                }
            )
            if key == PG:
                np.testing.assert_array_equal(best, p[m.SEPARATE[j]])
    for key, w in stash.items():
        prediction[key] = z @ np.mean(w, axis=0)
    return prediction, log, meta
