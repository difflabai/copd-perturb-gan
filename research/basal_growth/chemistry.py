"""Build scaffold-disjoint folds and fit chemical features using development drugs."""

import hashlib

import numpy as np
import pandas as pd
from library import HERE, ROOT, matches, paired, ranking_inputs
from rdkit import Chem
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold


def features(cache):
    m = matches(cache)
    pd.testing.assert_frame_equal(m, pd.read_csv(HERE / "identity.csv"))
    y = paired(cache, "1", m).sort_index()
    d = ranking_inputs().loc[y.index].assign(donor1=y)
    c = pd.read_csv(ROOT / "data/expanded_compounds.csv").set_index("drug").loc[y.index]
    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=2048, includeChirality=True
    )
    largest = rdMolStandardize.LargestFragmentChooser(preferOrganic=True)
    bits = []
    scaffolds = []
    for smiles in c.smiles:
        mol = largest.choose(Chem.MolFromSmiles(smiles))
        bits.append(generator.GetFingerprintAsNumPy(mol))
        scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
        scaffolds.append(scaffold or "<acyclic>")
    d["scaffold"] = scaffolds
    d["fold"] = -1
    for fold, (_, held) in enumerate(GroupKFold(n_splits=5).split(d, groups=scaffolds)):
        d.loc[d.index[held], "fold"] = fold
    assert d.fold.ge(0).all() and d.groupby("scaffold").fold.nunique().eq(1).all()
    return d, np.asarray(bits, dtype=np.float64)


def split(d, bits, fold):
    test = d.fold.eq(fold).to_numpy()
    pca = PCA(n_components=4, svd_solver="full").fit(bits[~test])
    x = np.column_stack([pca.transform(bits), d.primary])
    raw = np.column_stack([x[~test], d.donor1.to_numpy()[~test]]).astype("<f8")
    assert (raw.std(axis=0) > 0).all() and np.isfinite(raw).all()
    digest = hashlib.sha256(
        "\n".join(d.index[~test]).encode() + raw.tobytes()
    ).hexdigest()
    return raw, digest, x[test]


def structure_predictions(d, bits, fold):
    held = d.fold.eq(fold).to_numpy()
    intersection = bits @ bits[~held].T
    union = bits.sum(axis=1)[:, None] + bits[~held].sum(axis=1)[None, :] - intersection
    kernel = intersection / union
    response = d.donor1.to_numpy()[~held]
    center = response.mean()

    def predict(k):
        coeff = np.linalg.solve(k[~held] + np.eye(len(response)), response - center)
        return center + k[held] @ coeff

    s = d.primary.to_numpy()
    z = (s - s[~held].mean()) / s[~held].std()
    return {
        "training_mean": np.full(held.sum(), center),
        "structure_ridge": predict(kernel),
        "structure_plus_at2": predict(kernel + np.outer(z, z[~held])),
    }
