"""Choose 16 preferences on outcomes from source studies only."""

from dataclasses import dataclass

import numpy as np
from rdkit import Chem

# isort: off
from membership import ROLES, TASKS, panel, place, read
from enrol import FINGERPRINT
from forecast import MAIN, STATE, bits_kernel
from preferences import BASIC
from propose import DIM, KEEP, POPULATION

MODES = ("full", "no_state", "no_early")
REMOVED = [BASIC.index(STATE), BASIC.index(MAIN)]
if len(BASIC) != 11 or REMOVED != [8, 10]:
    raise ValueError("Changed forecasts")
COLS = [f"x{i}" for i in range(1, 16)]
W = [f"w{i}" for i in range(1, 17)]


def inputs(raw, early, mode):
    x = np.array(raw, copy=True, dtype=float)
    if mode not in MODES or x.shape != (len(early), 15) or not np.isfinite(x).all():
        raise ValueError("Invalid input")
    np.testing.assert_allclose(x[:, 13], x[:, :11].std(1), rtol=0, atol=1e-12)
    x[:, 14] = 0.0 if mode == "no_early" else early
    if mode == "no_state":
        x[:, REMOVED] = 0.0
        x[:, 13] = np.delete(x[:, :11], REMOVED, axis=1).std(1)
    if not np.isfinite(x).all():
        raise ValueError("Invalid transformed inputs")
    return x


def rewards(obs):
    if set(obs.outcome) - {"pass", "fail", "unknown"} or obs.warning.dtype != bool:
        raise ValueError("Unadjudicated outcome")
    hit = obs.outcome.eq("pass").to_numpy()
    warn = obs.warning.to_numpy()
    if np.any(hit & warn):
        raise ValueError("Conflicting observation")
    return hit.astype(int) - warn.astype(int)


def source_reward(d, target, ids):
    if d == target or d not in TASKS or target not in TASKS:
        raise ValueError("Target labels are forbidden")
    obs = read(place(d) / "function/measured.csv", usecols=["id", "outcome", "warning"])
    return rewards(obs.set_index("id", verify_integrity=True).loc[ids])


@dataclass(frozen=True)
class Batch:
    study: str
    ids: np.ndarray
    keys: np.ndarray
    x: np.ndarray
    fp: np.ndarray
    y: np.ndarray | None

    def __post_init__(self):
        n = len(self.ids)
        if (
            n < 5
            or n != len(set(self.ids))
            or n != len(set(self.keys))
            or sorted(self.keys) != list(self.keys)
        ):
            raise ValueError("Nonunique or unsorted pool")
        if (
            self.x.shape != (n, 15)
            or self.fp.shape != (n, n)
            or not np.isfinite(self.x).all()
            or not np.isfinite(self.fp).all()
        ):
            raise ValueError("Feature mismatch")
        if self.y is not None and (
            self.y.shape != (n,) or not set(self.y) <= {-1, 0, 1}
        ):
            raise ValueError("Invalid labels")

    def order(self, w):
        if w.shape != (DIM,) or not np.isfinite(w).all():
            raise ValueError("Sixteen finite preferences required")
        v = self.x @ w[:-1]
        choices = []
        similar = np.zeros(len(v))
        for _ in range(5):
            i = int(np.argmax(v + w[-1] * similar))
            v[i] = -np.inf
            choices.append(i)
            similar = np.maximum(similar, self.fp[i])
        return np.array(choices)


def load_batch(rows, d, target, mode, legacy=False):
    r = rows.sort_values("inchi")
    ids = r.id.to_numpy()
    if (
        not r.study.eq(d).all()
        or (d == target) != r.role.eq("target").all()
        or r.role.nunique() != 1
    ):
        raise ValueError("Mixed stages")
    q = (
        read(place(d) / "function/signals.csv.gz")
        .set_index("id", verify_integrity=True)
        .loc[ids]
    )
    a = q[COLS].to_numpy(float)
    for i, k in enumerate(BASIC):
        np.testing.assert_allclose(
            a[:, i], np.tanh(10 * (q[k] - q["Training mean"])), atol=1e-12, rtol=0
        )
    x = a if legacy else inputs(a, r.early.to_numpy(float), mode)
    fp = bits_kernel(
        np.stack(
            [FINGERPRINT.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in r.parent]
        )
    )
    y = None if d == target else source_reward(d, target, ids)
    return Batch(d, ids, r.inchi.to_numpy(), x, fp, y)


def sources(target, mode):
    a = panel(target)
    return {
        role: [
            load_batch(a[(a.role == role) & (a.study == d)], d, target, mode)
            for d in TASKS
            if d != target
        ]
        for role in ROLES
    }


def held(target, mode="full", legacy=False):
    a = panel(target)
    return load_batch(a[a.role == "target"], target, target, mode, legacy)


def judge(groups, w):
    if (
        len(groups) != 2
        or len({p.study for p in groups}) != 2
        or any(p.y is None for p in groups)
    ):
        raise ValueError("Two distinct labeled source studies required")
    scores = []
    row = {}
    sets = []
    for p in groups:
        ix = p.order(w)
        z = p.y[ix]
        scores.append(z)
        picked = p.keys[ix[:3]]
        sets.append(tuple(sorted(picked)))
        row[p.study] = " ".join(picked)
        row[p.study + "_hits"] = int((z[:3] > 0).sum())
        row[p.study + "_flags"] = int((z[:3] < 0).sum())
    z = np.stack(scores)
    row.update(
        net=int(z[:, :3].sum()), hits=int((z[:, :3] > 0).sum()), net5=int(z.sum())
    )
    return row, tuple(sets)


def compare(pools, settings):
    results = [judge(pools, v) for v in settings]
    rows = [r for r, _ in results]
    get = lambda i: tuple(-rows[i][k] for k in ("net", "hits", "net5")) + (i,)
    order = sorted(range(len(rows)), key=get)
    return rows, order, len({s for _, s in results})


def initial(pools, seed):
    rng = np.random.default_rng(seed)
    start = rng.uniform(-1, 1, (POPULATION, DIM))
    detail, order, count = compare(pools, start)
    winners = order[: KEEP[0]]
    return start, winners, detail, count, rng


def ridge(pools):
    xs = []
    ys = []
    for p in pools:
        if p.y is None:
            raise ValueError("Labeled data only")
        scale = np.sqrt(sum(len(g.ids) for g in pools) / (len(pools) * len(p.ids)))
        xs.append(scale * (p.x - p.x.mean(0)))
        ys.append(scale * (p.y - p.y.mean()))
    x = np.vstack(xs)
    y = np.concatenate(ys)
    return np.r_[np.linalg.solve(x.T @ x + np.eye(15), x.T @ y), 0.0]
