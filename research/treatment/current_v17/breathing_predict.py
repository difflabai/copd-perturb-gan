"""Freeze predicted COPD directions without reading lung expression or outcomes in evaluation."""

import argparse
import json
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

import airway_direction as airway
import context_data as context
import inputs
import label_lock
import lung_data as lung
import lung_fit
from reconstruct import coefficient
from v17 import HERE, SEEDS, STEPS, VERSION, WHEEL_SHA256, configuration

ROOT = HERE / "breathing"
AT = "alveolar"
AIR = "airway"
ALL = "tissue"
FORMER = "former"
SOURCES = (AT, AIR, ALL, FORMER)
MODEL = "ParticleGAN"
DIRECT = "measured"
COMP = "compressed"
RUNS = tuple(f"seed_{s}" for s in SEEDS)
METHODS = (MODEL, DIRECT, COMP, *RUNS)
CLASSES = (AT, AIR, ALL)
PANEL = 10576
RECIPE = "v21-mixed"
H5 = "COPD_metacells.metasample.h5ad"
META = "COPD_metasample_metadata.tsv"
ARRAY = "GSE29133_series_matrix.txt.gz"
GPL = "GPL570.annot.gz"
DIGEST = {
    H5: "41afcae91c2452ca09c8c2692ce2ec22de9cc35c8af5d9c262c391fe9e43cb6c",
    META: "e6b1cf3ab0c30e99fbad017df6c8f605e66130cb28e9c017717a8900e7d86c02",
    ARRAY: "30e53af7bf115fd94ec673b5528610d52504aeae8c63eb4c1056d5f9a2a0a9fd",
    GPL: "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394",
}
PLAN = "56e05a61d54c4af40a49740909c4eac02862e013"
FILE = ROOT / "predictions.npz"
LOCK = ROOT / "lock.json"


def source(path, name):
    f = path / name
    if name not in DIGEST or context.stamp(f) != DIGEST[name]:
        raise ValueError("Changed external input")
    return f


def save(filename, data, check):
    ROOT.mkdir(exist_ok=True)
    context.publish(ROOT / filename, data, check)


def delta(z):
    if z.shape[0] != 2:
        raise ValueError("Two diagnostic groups required")
    return z[1] - z[0]


def frozen(sp, raw, decoder, files):
    w = context.donor_weights(sp)
    context.audit(w, sp)
    est = {DIRECT: delta(w @ raw), COMP: delta(w @ sp.coord) @ decoder}
    outputs = []
    for seed, path, name in zip(SEEDS, files, RUNS, strict=True):
        with np.load(path, allow_pickle=False) as h:
            if (
                h["training_sha256"].item() != sp.signature()
                or h["seed"].item() != seed
                or h["release"].item() != VERSION
                or h["status"].item() != "completed"
            ):
                raise ValueError("Incompatible prediction")
            preds = h[f"support_{STEPS[-1]}"].astype(float)
            if preds.shape != (2, 64, 8) or not np.isfinite(preds).all():
                raise ValueError("Expected all 64 predictions per label")
            gap = delta(preds.mean(axis=1))
            est[name] = gap @ decoder
            outputs.append(gap)
    est[MODEL] = np.mean(outputs, axis=0) @ decoder
    return np.stack([est[m] for m in METHODS])


def rows(sp, chosen):
    if (
        not np.issubdtype(chosen.dtype, np.integer)
        or chosen.ndim != 1
        or chosen.size != 64 * len(sp.train)
        or np.any(chosen < 0)
        or np.any(chosen >= len(sp.coord))
    ):
        raise ValueError("Bad decoder rows")
    donors, n = np.unique(sp.donor[chosen], return_counts=True)
    if not np.array_equal(donors, np.sort(sp.train)) or not np.all(n == 64):
        raise ValueError("Held donor or altered weights")


def alveolar(processed):
    if RECIPE not in label_lock.lock():
        raise ValueError("Missing alveolar fit")
    counts, genes, people = inputs.expression(processed)
    parts = []
    for f, sp in enumerate(inputs.spaces(processed, check_control=False)):
        if sp.name != f"fold{f}" or not np.array_equal(
            sp.donor, people.donor_id.to_numpy(dtype=str)
        ):
            raise ValueError("Subject alignment")
        with inputs.basis(f) as basis:
            ids = basis["selected_rows"]
        rows(sp, ids)
        beta = coefficient(sp.coord[ids], counts[ids].toarray())
        files = [label_lock.file(RECIPE, sp.name, s) for s in SEEDS]
        parts.append(frozen(sp, counts, beta, files))
    if len(parts) != 3:
        raise ValueError("Missing alveolar split")
    return genes, np.mean(parts, axis=0)[:, None, :]


def tissue(folder):
    if RECIPE not in lung_fit.lock():
        raise ValueError("Missing tissue fit")
    packet = lung.cache(folder, lung.STUDY)
    raw = packet["x"]
    values = []
    for name in lung.FOLDS:
        sp, cols, mean = lung.training(folder, name)
        np.testing.assert_array_equal(
            sp.coord, lung.transform(sp, mean, raw[:, cols]).astype(np.float32)
        )
        np.testing.assert_array_equal(sp.genes, packet["genes"][cols])
        np.testing.assert_array_equal(sp.labels, packet["label"])
        beta = coefficient(sp.coord[sp.train], raw[sp.train])
        files = [lung_fit.path(RECIPE, name, s) for s in SEEDS]
        values.append(frozen(sp, raw, beta, files))
    v = np.mean(values, axis=0)
    ref = context.read(context.OUT / "differences.csv.gz").set_index(
        "gene", verify_integrity=True
    )
    np.testing.assert_array_equal(ref.index, packet["genes"])
    np.testing.assert_allclose(
        v[:3].T, ref[["generated", "direct", "projected"]], rtol=2e-10, atol=1e-12
    )
    return ref.index, v[:, None, :]


def branches():
    symbols, b = airway.read()
    # The released airway directions point from disease to comparison.
    ref = -np.stack(
        [b[key, "all"] for key in (airway.PG, airway.RAW, airway.MAP, *RUNS)]
    )
    return {
        AIR: (pd.Index(symbols), ref),
        FORMER: (pd.Index(symbols), ref[:, airway.sources(smoke="former")]),
    }


def make(processed, folder, archive):
    configuration()
    parts = {AT: alveolar(processed), ALL: tissue(folder), **branches()}
    with h5py.File(source(archive, H5)) as f:
        ids = f["var/gene_symbols"].asstr()[:]
        np.testing.assert_array_equal(ids, f["var/_index"].asstr()[:])
    if len(ids) != 36212 or len(set(ids)) != len(ids):
        raise ValueError("Unclear gene mapping")
    genes = pd.Index(
        sorted(set(ids).intersection(*(set(g) for g, _ in parts.values())))
    )
    if len(genes) != PANEL:
        raise ValueError("Gene overlap changed")
    fields = {"genes": genes.to_numpy(dtype=str), "methods": np.asarray(METHODS)}
    for name, (names, v) in parts.items():
        j = names.get_indexer(genes)
        if j.min() < 0:
            raise ValueError("Missing gene")
        fields[name] = v[:, :, j]
    return fields


def verify(fields):
    if set(fields) != {*SOURCES, "methods", "genes"} or list(fields["methods"]) != list(
        METHODS
    ):
        raise ValueError("Unknown methods or tissues")
    names = fields["genes"]
    if names.shape != (PANEL,) or sorted(set(names)) != list(names):
        raise ValueError("Gene order or duplication")
    for k, n in zip(SOURCES, (1, 6, 1, 3), strict=True):
        x = fields[k]
        if x.shape != (len(METHODS), n, PANEL) or not np.isfinite(x).all():
            raise ValueError("Invalid predictions")
        np.testing.assert_allclose(x[0], x[3:].mean(axis=0), rtol=1.0e-9, atol=2.0e-12)


def lock(check=True):
    configuration()
    with np.load(FILE, allow_pickle=False) as h:
        fields = {k: h[k] for k in h.files}
    verify(fields)
    files = [
        HERE / n
        for n in (
            "BREATHING_PLAN.md",
            "breathing_predict.py",
            "labels/lock.json",
            "lung/lock.json",
            "airway/directions.json",
            "context/differences.csv.gz",
            "inputs.py",
            "reconstruct.py",
            "context_data.py",
        )
    ]
    files.extend(
        [FILE, *(inputs.ROOT / f"models/at2/fold{f}-projection.npz" for f in range(3))]
    )
    record = {
        "plan": PLAN,
        "version": VERSION,
        "wheel": WHEEL_SHA256,
        "arm": RECIPE,
        "inputs": DIGEST,
        "genes": PANEL,
        "sign": "positive toward COPD",
        "files": {str(f.relative_to(inputs.ROOT)): context.stamp(f) for f in files},
    }
    if check and json.loads(LOCK.read_text()) != record:
        raise ValueError("Changed predictions")
    if not check:
        save("lock.json", record, False)
    return fields


def directions(fields, symbols):
    idx = pd.Index(fields["genes"]).get_indexer(symbols)
    if len(idx) != len(set(symbols)) or idx.min() < 0:
        raise ValueError("Ambiguous panel")
    return {
        (k, m): airway.combine(fields[k][i], idx)
        for k in SOURCES
        for i, m in enumerate(METHODS)
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    cli.add_argument(
        "--build", nargs=3, type=Path, metavar=("PROCESSED", "LUNG", "ARCHIVE")
    )
    a = cli.parse_args()
    if a.build:
        fields = make(*a.build)
        verify(fields)
        if a.check:
            original = lock()
            for k, v in fields.items():
                np.testing.assert_array_equal(v, original[k])
        else:
            ROOT.mkdir(exist_ok=True)
            with FILE.open("xb") as f:
                np.savez_compressed(f, **fields)
            lock(False)
    elif not a.check:
        cli.error("Specify --build with source folders or --check")
    print("Verified", len(lock()["genes"]), "genes", flush=True)
