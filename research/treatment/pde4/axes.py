"""Freeze the airway coefficients before reading any participant expression."""

import argparse
from hashlib import sha256

import numpy as np
import pandas as pd

from cultures import DISEASE, GADD, RADD
from visits import HERE, save

MODEL = "Linked with ParticleGAN|1|centered"
OBSERVED = "Linked with measured state|1|centered"
CHEM = "Fingerprint|1|centered"
CONSENSUS = "two measured add-ons"
COMBO = "consensus with linked model"
PLUS_OBS = "consensus with measured context"
PLUS_FP = "consensus with fingerprint"
CONTROLS = ["TNF", "PDGFA", "IL12B"]
KNOWN = "published markers"
BENCH = [RADD, GADD, CONSENSUS, CHEM, OBSERVED, DISEASE]
MARGIN = {MODEL: BENCH, COMBO: BENCH + [PLUS_FP, PLUS_OBS]}
NORM_EPS = 1e-12


def unit(v):
    if not v.index.is_unique or not np.isfinite(v).all() or not len(v):
        raise ValueError("Projection")
    a = v.to_numpy(dtype=float, copy=True)
    a -= a.mean()
    norm = np.linalg.norm(a)
    return pd.Series(a / norm if norm > NORM_EPS else np.zeros_like(a), index=v.index)


def assemble(cult, model):
    if (
        not cult.index.is_unique
        or not model.index.is_unique
        or not np.isfinite(model.to_numpy()).all()
        or not {MODEL, CHEM, OBSERVED} <= set(model)
        or set(cult) & set(model)
    ):
        raise ValueError("Regressor alignment")
    chip = cult[GADD].dropna().sort_index().index
    common = chip.intersection(cult.dropna().index).intersection(model.index)
    common_frame = pd.concat(
        [cult.loc[common], model.loc[common]], axis=1, verify_integrity=True
    )
    fixed = {k: unit(common_frame[k]) for k in common_frame}
    fixed[CONSENSUS] = unit(fixed[RADD] + fixed[GADD])
    for rule, k in [(COMBO, MODEL), (PLUS_OBS, OBSERVED), (PLUS_FP, CHEM)]:
        fixed[rule] = unit(fixed[CONSENSUS] + fixed[k])
    wide = {"wide " + k: unit(cult.loc[chip, k].dropna()) for k in cult}
    ctrl = {}
    for gene in CONTROLS:
        if gene in chip:
            ctrl["published " + gene] = pd.Series([-1.0], index=[gene])
    if len(ctrl) != 3:
        raise ValueError("Missing positive control")
    ctrl[KNOWN] = pd.Series([-1.0 / 3] * 3, index=CONTROLS)
    weights = pd.DataFrame({**fixed, **wide, **ctrl}, index=chip)
    if weights.isna().all().any():
        raise ValueError("Empty direction")
    sizes = weights.notna().sum()
    w = weights.fillna(0)
    w.index.name = "gene"
    records = []
    for tag, vector in w.items():
        raw = vector.to_numpy(dtype="<f8")
        typ = "markers" if tag in ctrl else "culture" if tag in wide else "landmarks"
        if typ != "markers" and abs(raw.sum()) > 1e-9:
            raise ValueError(tag + " not centered")
        records.append(
            {
                "rule": tag,
                "space": typ,
                "symbols": int(sizes[tag]),
                "norm": np.linalg.norm(raw),
                "hash": sha256(raw.tobytes()).hexdigest(),
            }
        )
    return w, weights.notna(), pd.DataFrame(records), common


def read(name):
    return pd.read_csv(
        HERE / name,
        index_col="gene",
        keep_default_na=False,
        na_values=[""],
        float_precision="round_trip",
    )


def freeze(write=False):
    cult = read("references.csv.gz")
    model = read("forecasts.csv.gz")
    if (
        cult.shape != (30719, 25)
        or model.shape != (978, 72)
        or not model.columns.is_unique
    ):
        raise ValueError("Incomplete comparison")
    w, mask, details, shared = assemble(cult, model)
    if w.shape != (19780, 130) or len(shared) != 865:
        raise ValueError("Coverage")
    save("coefficients.csv", details, write)
    save("landmarks.csv", pd.DataFrame({"symbol": shared}), write)
    return w, mask, details, shared


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    w, mask, details, shared = freeze(p.parse_args().write)
    print(details.groupby("space").size().to_string())
    print("common genes", len(shared))
