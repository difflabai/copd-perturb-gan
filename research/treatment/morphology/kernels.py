"""Common, group-excluded predictions from structure and Cell Painting."""

from dataclasses import dataclass

import numpy as np
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from scipy.linalg import solve
from scipy.sparse.csgraph import connected_components

SEED = 12062026
METHODS = ("mean", "structure3", "image3", "structure", "image", "combined", "length")


def families(keys, similarity, scaffolds):
    """Closure across evaluated and training parents. No response enters this graph."""
    connect = np.array([k[:14] for k in keys])
    s = np.array(scaffolds)
    edges = (
        (similarity >= 0.5)
        | (connect[:, None] == connect)
        | ((s[:, None] == s) & (s != ""))
    )
    group = connected_components(edges, directed=False)[1]
    # Give each component a stable, interpretable label.
    return np.array([min(connect[group == g]) for g in group])


def scaffold(mol):
    core = MurckoScaffold.GetScaffoldForMol(mol)
    if core.GetNumHeavyAtoms() < 6:
        return ""
    return Chem.MolToSmiles(core, isomericSmiles=False)


def cosine(x):
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    unit = np.divide(x, norm, out=np.zeros_like(x, dtype=float), where=norm != 0)
    return unit @ unit.T


def neighbors(similarities, k=3):
    """Spread remaining weight evenly across all ties for the final slot."""
    count = min(k, similarities.shape[1])
    boundary = np.partition(similarities, -count, axis=1)[:, [-count]]
    strict = similarities > boundary
    tied = similarities == boundary
    share = (count - strict.sum(1, keepdims=True)) / tied.sum(1, keepdims=True)
    return (strict + share * tied) / count


def ridge(train, query):
    """Linear weights for unit-penalty kernel ridge with a fitted intercept."""
    means = train.mean(0)
    adjust = means - means.mean()
    centered = train - means[:, None] - adjust
    cross = query - query.mean(1, keepdims=True) - adjust
    centered.flat[:: len(train) + 1] += 1
    w = solve(centered, cross.T, assume_a="pos", check_finite=False).T
    return w - w.mean(1, keepdims=True) + 1 / len(train)


def compute_weights(matrices, fit, test):
    def take(m):
        return m[np.ix_(test, fit)]

    def kernel(m):
        return ridge(m[np.ix_(fit, fit)], take(m))

    structure, image, combined, length = matrices
    return np.stack(
        [
            np.full((len(test), len(fit)), 1 / len(fit)),
            neighbors(take(structure)),
            neighbors(take(image)),
            kernel(structure),
            kernel(image),
            kernel(combined),
            kernel(length),
        ]
    )


@dataclass
class Panel:
    keys: np.ndarray
    group: np.ndarray
    matrices: tuple

    @classmethod
    def build(cls, records, vectors):
        keys = records.key.to_numpy()
        assert len(set(keys)) == len(keys)
        mol = [Chem.MolFromSmiles(x) for x in records.parent]
        assert [Chem.MolToInchiKey(x) for x in mol] == list(keys)
        maker = rdFingerprintGenerator.GetMorganGenerator(
            radius=2, fpSize=2048, includeChirality=False
        )
        fp = [maker.GetFingerprint(x) for x in mol]
        chem = np.array([DataStructs.BulkTanimotoSimilarity(x, fp) for x in fp])
        group = families(keys, chem, [scaffold(m) for m in mol])
        x = vectors.loc[records.jump].to_numpy(float)
        assert np.isfinite(x).all()
        image = cosine(x)
        length = np.log1p(np.linalg.norm(x, axis=1))
        return cls(
            keys, group, (chem, image, (chem + image) / 2, np.outer(length, length))
        )

    def folds(self, available, queries, fraction, trial, drop):
        """Common random family draws across models for each held family."""
        rng = np.random.default_rng([SEED, round(100 * fraction), trial])
        for group in np.unique(self.group[queries]):
            test = queries[self.group[queries] == group]
            train = np.flatnonzero(available & (self.group != group))
            groups = np.unique(self.group[train])
            assert len(groups) > 1
            if fraction < 1:
                n = max(1, int(np.ceil(len(groups) * fraction)))
                subset = rng.choice(groups, n, replace=False)
                train = train[np.isin(self.group[train], subset)]
            if drop:
                for i in test:
                    near = self.closest(train, i)
                    yield train[train != near], np.array([i])
            else:
                yield train, test

    def closest(self, fit, i):
        scores = self.matrices[0][i, fit]
        tied = fit[scores == scores.max()]
        return min(tied, key=lambda j: self.keys[j])

    def predict(self, y, available, query, fraction=1.0, trial=0, drop=False):
        points = np.flatnonzero(query)
        assert np.isfinite(y[available]).all()
        pred = np.full((len(METHODS), len(y), y.shape[1]), np.nan)
        metadata = []
        for fit, test in self.folds(available, points, fraction, trial, drop):
            assert not set(self.group[fit]) & set(self.group[test])
            w = compute_weights(self.matrices, fit, test)
            pred[:, test] = w @ y[fit]
            for i in test:
                near = self.closest(fit, i)
                metadata.append(
                    {
                        "key": self.keys[i],
                        "family": self.group[i],
                        "n_fit": len(fit),
                        "n_families": len(set(self.group[fit])),
                        "nearest": self.keys[near],
                        "similarity": self.matrices[0][i, near],
                    }
                )
        assert np.isfinite(pred[:, query]).all()
        return pred[:, query], metadata
