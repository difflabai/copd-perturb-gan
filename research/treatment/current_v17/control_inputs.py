"""Prepare matched drug prompts using only solvent wells and locked references."""

import argparse
import json
import os
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from generate import PREAMBLE, ranked

import bronchial_data as b
import context_data as cd
import multi_first as mf
import response_inputs as data
from context_data import HERE, read, stamp

NEURAL = (
    Path(os.environ["NEURON"])
    / "research/treatment/current_v17/predicted/compounds.csv"
)
P = HERE / "controls"
PLAN = "ef6aa9c626fd2894bb9b183247bb639afb70d011"
SCALE = 1543
LUNG = ["reference", "direct", "projected", "generated"]
HB = "bronchial"
OTHER = "other series"
A549 = "A549"
STATES = [*LUNG, HB, A549, OTHER, *[HB + " " + k for k in LUNG[1:]]]
SERIES = ["ILD1", "ILD2"]
ACTIVE = "ParticleGAN"
ROUND = HERE.parents[1] / "rounds/2026-12-20-control-cells"


def save(name, obj, check=False):
    cd.publish(P / name, obj, check)


def scale(x):
    if x.min() < 0 or not np.isfinite(x).all() or x.sum() <= 0:
        raise ValueError("Invalid signal")
    return np.log1p(x * SCALE / x.sum())


def combine(ctrl, x, ref):
    return scale(np.expm1((ctrl + x - ref).clip(lower=0)))


def roster():
    t = data.frozen()
    v = read(NEURAL)
    if (
        len(v) != 57
        or not v.key.is_unique
        or len(t) != 72
        or not t.id.is_unique
        or t.family.nunique() != 67
    ):
        raise ValueError("Changed panel")
    t = t[
        ["id", "name", "series", "dose_uM", "smiles", "source", "parent", "family"]
    ].copy()
    if (t.smiles == "").any() or not t.dose_uM.map(
        lambda x: float(f"{x:g}") == x
    ).all():
        raise ValueError("Inexact query")
    t["overlap"] = (
        t.name.str.lower().isin(v.name.str.lower())
        | t.source.str[:14].isin(v.key.str[:14])
        | t.parent.str[:14].isin(v.key.str[:14])
    )
    return t


def profiles(model, h):
    mf.g.verify()
    if model.name != mf.g.SNAPSHOT:
        raise ValueError("Revision")
    _, x, genes = b.archive(h)
    axis = pd.Index(genes).str.upper()
    lung = read(cd.OUT / "profiles.csv.gz").set_index("gene").rename(index=str.upper)
    vocabulary = read(HERE / "multi/tokens.csv.gz").set_index(
        "gene", verify_integrity=True
    )
    shift = pd.Series(
        json.loads((model / "decoders/tahoe/mean_delta_global.json").read_text())
    )
    if not lung.index.is_unique or not axis.is_unique or len(shift) != 19720:
        raise ValueError("Ambiguous symbols")
    keep = (
        axis.intersection(lung.index)
        .intersection(vocabulary.index)
        .intersection(shift.index)
        .sort_values()
    )
    if len(keep) < 6000:
        raise ValueError("Short axis")
    meta = (
        vocabulary.loc[keep].copy().rename(columns={k: "delta_" + k for k in LUNG[1:]})
    )
    meta["shift"] = shift[keep]
    out = lung.loc[keep, LUNG].apply(lambda x: scale(np.expm1(x)))
    idx = np.flatnonzero(x.vehicle & x.cell_id.isin([b.TARGET, b.SINGLE]))
    selected = x.iloc[idx]
    if (
        not selected.vehicle.all()
        or not selected.name.eq("dmso").all()
        or not np.array_equal(idx, selected.archive_row)
    ):
        raise ValueError("Unexpected treated row")
    with h5py.File(h, "r") as f:
        counts = f["layers/counts"][idx, :].astype(float)
    if (
        not np.isfinite(counts).all()
        or np.any(counts < 0)
        or not np.equal(counts, np.floor(counts)).all()
    ):
        raise ValueError("Invalid counts")
    for label, cell, omit in [
        (HB, b.TARGET, None),
        (A549, b.SINGLE, None),
        *[(OTHER + " " + k, b.TARGET, k) for k in SERIES],
    ]:
        mask = selected.cell_id.eq(cell) & selected.series.ne(omit)
        if mask.sum() < 2 or set(selected.loc[mask, "replicate"]) != {1, 2}:
            raise ValueError("Missing controls")
        out[label] = scale(counts[mask, :].sum(0)[axis.get_indexer(keep)])
    for k in LUNG[1:]:
        out[HB + " " + k] = combine(out[HB], out[k], out["reference"])
    np.testing.assert_allclose(np.expm1(out).sum(), SCALE, atol=1e-7, rtol=0)
    return meta.join(out).rename_axis("gene").reset_index(), selected[
        ["archive_row", "cell_id", "plate", "replicate", "series", "library_id", "name"]
    ].copy()


def prompts(t, g):
    u = g.set_index("gene")
    for k in STATES:
        for group in SERIES if k == OTHER else ["both"]:
            col = u[OTHER + " " + group if k == OTHER else k]
            src = ranked(col)
            base = ranked((col + u["shift"]).clip(lower=0))
            if len(src.split()) != 1000 or len(base.split()) != 1000:
                raise ValueError("Short prompt")
            eligible = t if group == "both" else t[t.series == group]
            seq = [(a.id, a.name, a.smiles, a.dose_uM) for a in eligible.itertuples()]
            for label, name, structure, amount in [("blank", "none", "", 0), *seq]:
                text = (
                    f"<bos><|turn>user\n{PREAMBLE}\n\nDrug name: {name}\nDrug SMILES: {structure}\nConcentration: {amount:g} uM\n\n"
                    f"Source: {src}\n\nMean Global prediction: {base}\nTarget: <turn|>\n<|turn>model\n"
                )
                yield (
                    {
                        "state": k,
                        "target": group,
                        "id": label,
                        "prompt_hash": mf.g.cf.digest(text),
                    },
                    text,
                )


def lock():
    src = [
        HERE / "CONTROL_PLAN.md",
        HERE / "control_inputs.py",
        HERE / "multi_first.py",
        HERE / "multi/tokens.csv.gz",
        HERE / "context/profiles.json",
        HERE / "prediction/inputs.json",
        HERE / "prediction/conditions.csv",
        HERE / "bronchial_data.py",
        HERE / "response_inputs.py",
        HERE.parent / "generate.py",
    ]
    return {
        "plan": PLAN,
        "model": mf.g.SNAPSHOT,
        "data": b.PIN,
        "neural": stamp(NEURAL),
        "code": {f.name: stamp(f) for f in src},
        "files": {
            f: stamp(P / f)
            for f in ["compounds.csv", "profiles.csv.gz", "controls.csv", "inputs.csv"]
        },
    }


def locked():
    if json.loads((P / "lock.json").read_text()) != lock():
        raise ValueError("Changed inputs")
    t, g, idx = [
        read(P / file) for file in ["compounds.csv", "profiles.csv.gz", "inputs.csv"]
    ]
    pd.testing.assert_frame_equal(t, roster(), check_exact=True)
    rows, s = zip(*prompts(t, g), strict=True)
    pd.testing.assert_frame_equal(idx, pd.DataFrame(rows), check_exact=True)
    return t, g, idx, s


def run(model, h, check):
    t = roster()
    g, u = profiles(model, h)
    a = pd.DataFrame([r for r, _ in prompts(t, g)])
    if (
        a.duplicated(["state", "target", "id"]).any()
        or len(STATES) != 10
        or len(a) != len(STATES) * 73 + 1
    ):
        raise ValueError("Incomplete prompt list")
    for f, v in [
        ("compounds.csv", t),
        ("profiles.csv.gz", g),
        ("controls.csv", u),
        ("inputs.csv", a),
    ]:
        save(f, v, check)
    save("lock.json", lock(), check)
    locked()
    print(len(t), len(g), len(u), len(a), a.prompt_hash.nunique(), t.overlap.sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    p.add_argument("h", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
