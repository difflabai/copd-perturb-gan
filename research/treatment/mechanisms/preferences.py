"""Build inputs for the proposal search using three disjoint family groups on the training side."""

import argparse
import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

from enrol import CACHE, PROJECTS, loaded, place, save
from forecast import (
    FULL,
    MAIN,
    MEAN,
    OBS,
    STATE,
    bits_kernel,
    chemical,
    cosine,
    language,
    opposition,
    predict,
    regression,
    tensor_digest,
    threshold,
)
from responses import average, raw, score_dir

BASIC = tuple(x for x in FULL if x != MEAN)
STATIC = (*BASIC, "closest", "five neighbors", "dispersion", "sensitivity")
ALL = (*STATIC, "redundancy")
MEASURED = "CellGemma with measured state"
STAGES = ("fit", "initial", "screen", "select", "external")
EXPECTED = {
    "copd": (510, 175, 187, 182, 256),
    "osteo": (206, 68, 68, 68, 109),
    "alz": (184, 60, 75, 65, 78),
}
if len(ALL) != 16 or BASIC[-3:] != (STATE, OBS, MAIN):
    raise ValueError("Model interface")


def folder(d):
    return place(d) / "search"


def split(t):
    if (
        not t.key.is_monotonic_increasing
        or not t.key.is_unique
        or t.test.dtype != bool
        or t.groupby("family").test.nunique().max() != 1
    ):
        raise ValueError("Families or order")
    train = t[~t.test]
    fam = sorted(
        train.family.unique(),
        key=lambda k: hashlib.sha256(("policy|" + k).encode()).digest(),
    )
    bins = np.array_split(fam, 6)
    parts = [
        np.flatnonzero(t.family.isin(g)) for g in (np.concatenate(bins[:3]), *bins[3:])
    ]
    parts.append(np.flatnonzero(t.test))
    if not np.array_equal(np.sort(np.concatenate(parts)), np.arange(len(t))):
        raise ValueError("Missing compounds")
    if sum(t.family.iloc[ix].nunique() for ix in parts) != t.family.nunique():
        raise ValueError("Shared family")
    return dict(zip(STAGES, parts, strict=True))


@dataclass(frozen=True)
class Pool:
    key: np.ndarray
    x: np.ndarray
    fp: np.ndarray
    measured: np.ndarray
    y: np.ndarray | None
    cutoff: float

    def __post_init__(self):
        n = len(self.key)
        if n < 10 or len(set(self.key)) != n or sorted(self.key) != list(self.key):
            raise ValueError("Unsorted or repeated candidates")
        if (
            self.x.shape != (n, len(STATIC))
            or self.fp.shape != (n, n)
            or self.measured.shape != (n,)
        ):
            raise ValueError("Feature shape")
        if not all(
            np.isfinite(m).all() for m in (self.x, self.fp, self.measured, self.cutoff)
        ):
            raise ValueError("Inputs")
        if self.y is not None and (
            self.y.shape != (n,) or not np.isfinite(self.y).all()
        ):
            raise ValueError("Missing development outcome")

    def version(self, sub):
        z = self.x.copy()
        if sub not in ("observed", "zero"):
            raise ValueError("Substitution")
        z[:, BASIC.index(STATE)] = self.measured if sub == "observed" else 0
        z[:, BASIC.index(MAIN)] = z[:, BASIC.index(OBS)] if sub == "observed" else 0
        z[:, -2] = z[:, : len(BASIC)].std(axis=1)
        z[:, -1] = 0
        return Pool(self.key, z, self.fp, self.measured, self.y, self.cutoff)


def coordinates(scores, avg, chemical, seen, cut):
    scores = np.stack([scores[k] for k in BASIC], axis=1)
    forecast = np.tanh(10 * (scores - avg))
    ix = np.argsort(-chemical, axis=1, kind="stable")[:, :5]
    if ix.shape[1] != 5 or not np.isfinite(seen).all():
        raise ValueError("Training neighborhood")
    return np.column_stack(
        (
            forecast,
            chemical.max(axis=1),
            (seen[ix] > cut).mean(axis=1),
            forecast.std(1),
            np.abs(forecast[:, BASIC.index(MAIN)] - forecast[:, BASIC.index(OBS)]),
        )
    )


def external_vectors(d, t, query, cut):
    fixed = place(d)
    audit = pd.read_csv(fixed / "forecast.csv", float_precision="round_trip")
    audit = audit[audit.fraction == 1].set_index("method", verify_integrity=True)
    order = pd.read_csv(
        fixed / "ranking.csv", keep_default_na=False, float_precision="round_trip"
    )
    np.testing.assert_array_equal(t.key.iloc[query], order.key)
    if set(audit.index) != set(FULL) or not (audit.threshold == cut).all():
        raise ValueError("Not the registered fit")
    out = {}
    with np.load(CACHE / (d + "-forecasts.npz"), allow_pickle=False) as z:
        for method in FULL:
            obs = z["1.0__" + method]
            if tensor_digest(obs) != audit.at[method, "sha256"] or obs.shape != (
                len(query),
                978,
            ):
                raise ValueError("Prediction mismatch")
            out[method] = obs
    return out


def generate(d, t, data, y, axis, folds, external):
    train = np.flatnonzero(~t.test) if external else folds["fit"]
    stages = ("external",) if external else STAGES[1:4]
    query = np.sort(np.concatenate([folds[k] for k in stages]))
    if (
        set(t.family.iloc[train]) & set(t.family.iloc[query])
        or t.test.iloc[train].any()
        or not t.test.iloc[query].eq(external).all()
        or not np.isfinite(y[train]).all()
    ):
        raise ValueError("Leakage")
    scores = opposition(y[train], axis)
    cut = threshold(scores)
    pred = (
        external_vectors(d, t, query, cut)
        if external
        else predict(data, t, train, query, y[train])
    )
    if set(pred) != set(FULL):
        raise ValueError("Missing forecasts")
    measure = regression(cosine(data["direct"], train), train, query, y[train])
    labels = {k: opposition(z, axis) for k, z in pred.items()}
    avg = labels[MEAN]
    if np.ptp(avg) > 1e-12:
        raise ValueError("Varying mean")
    mat = bits_kernel(data["fingerprint"])
    static = coordinates(labels, avg[:, None], mat[np.ix_(query, train)], scores, cut)
    measured = np.tanh(10 * (opposition(measure, axis) - avg))
    pools = {}
    for part in stages:
        q = folds[part]
        loc = pd.Index(query).get_indexer(q)
        if (loc < 0).any():
            raise ValueError("Stage lookup")
        actual = None if external else opposition(y[q], axis)
        pools[part] = Pool(
            t.key.iloc[q].to_numpy(dtype=str),
            static[loc],
            mat[np.ix_(q, q)],
            measured[loc],
            actual,
            cut,
        )
    return pools


def cache(d, part):
    return CACHE / (d + "-preferences-" + part + ".npz")


def store_pools(d, pools, write):
    rows = []
    side = "external" if set(pools) == {"external"} else "development"
    for stage, pool in pools.items():
        values = {
            "key": pool.key,
            "x": pool.x,
            "fp": pool.fp,
            "measured": pool.measured,
            "cutoff": np.asarray([pool.cutoff]),
        }
        if stage != "external":
            values["y"] = pool.y
        if write:
            np.savez_compressed(cache(d, stage), **values)
        with np.load(cache(d, stage), allow_pickle=False) as z:
            if set(z.files) != set(values):
                raise ValueError("Forbidden or absent data")
            for k, v in values.items():
                np.testing.assert_array_equal(z[k], v)
                rows.append(
                    {
                        "stage": stage,
                        "n": len(pool.key),
                        "cutoff": pool.cutoff,
                        "name": k,
                        "sha256": tensor_digest(v),
                    }
                )
    save(folder(d) / (side + ".csv"), pd.DataFrame(rows), write)


def get(d, part):
    if part not in STAGES[1:]:
        raise ValueError("Stage")
    side = "external" if part == "external" else "development"
    df = pd.read_csv(folder(d) / (side + ".csv"), float_precision="round_trip")
    hashes = df[df.stage == part].set_index("name", verify_integrity=True)
    with np.load(cache(d, part), allow_pickle=False) as z:
        fields = {"key", "x", "fp", "measured", "cutoff"}
        if part != "external":
            fields.add("y")
        if fields != set(z.files) or set(hashes.index) != fields:
            raise ValueError("Fields")
        values = {k: z[k] for k in z.files}
        if any(tensor_digest(a) != hashes.at[k, "sha256"] for k, a in values.items()):
            raise ValueError("Input hash")
    values["cutoff"] = values["cutoff"].item()
    values.setdefault("y", None)
    return Pool(**values)


def run(d, frames, values, external, write):
    t = loaded(d)
    parts = split(t)
    if tuple(map(len, parts.values())) != EXPECTED[d]:
        raise ValueError("Unexpected split")
    design = t[["key", "family"]].copy()
    for s, v in parts.items():
        design.loc[v, "stage"] = s
    save(folder(d) / "split.csv", design, write and not external)
    training = frames[d]
    if training.test.any() or set(training.use) != {"target"}:
        raise ValueError("Reserved data")
    y = average(values, training, t.key, "target")
    if not np.isnan(y[t.test]).all() or not np.isfinite(y[~t.test]).all():
        raise ValueError("Measurements")
    axis = score_dir(d, values.columns)
    data = chemical(d, t) | language(d, t)
    pools = generate(d, t, data, y, axis, parts, external)
    store_pools(d, pools, write)
    for k in pools:
        p = get(d, k)
        print(
            d,
            k,
            len(p.key),
            p.cutoff,
            "unopened" if external else int((p.y > p.cutoff).sum()),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--external", action="store_true")
    p.add_argument("--project", nargs="+", choices=PROJECTS)
    a = p.parse_args()
    frames, values = raw(False)
    for d in a.project or PROJECTS:
        run(d, frames, values, a.external, a.write)
