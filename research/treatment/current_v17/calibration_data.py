"""Read frozen signed CellGemma predictions and their paired assay measurements."""

from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import calibration_core as c
    from calibration_core import EXPECTED, HERE, STATES, D, merged_ids, unit
require_local(c)

with local_imports():
    import control_eval as src
require_local(src, src.a, src.c, src.b)
B = HERE / "controls"
FILES = [
    B / "predictions.json",
    B / "lock.json",
    HERE / "control_eval.py",
    HERE / "control_choices.py",
    HERE / "bronchial_data.py",
    HERE / "prediction/conditions.csv",
    B / "values.npz",
]
SOURCES = [
    "bronchial",
    "bronchial direct",
    "bronchial projected",
    "bronchial generated",
    "generated",
]


def panel():
    t, g, idx, w = src.a.f.predictions()
    base = src.c.data.frozen().set_index("id", verify_integrity=True).loc[t.id]
    if not np.array_equal(base.parent, t.parent) or not np.array_equal(
        base.source, t.source
    ):
        raise ValueError("Material changed")
    z = pd.DataFrame(
        {
            "id": t.id,
            "sample": t.id,
            "name": t.name,
            "block": t.series,
            "um": t.dose_uM,
            "key": t.parent,
            "smiles": base.core.to_numpy(),
            "earlier": t.family,
        }
    )
    views = {
        k: src.a.extract(idx, w, t, v)[:, 0]
        for k, v in zip(STATES, SOURCES, strict=True)
    }
    return z, g.gene, -g.delta_direct.to_numpy(), views


def response(table, genes, path):
    t, g, *_ = src.c.locked()
    if not t.id.equals(table.id) or not genes.equals(g.gene):
        raise ValueError("Changed airway assignment")
    reps, _ = src.measurements(path, t, g)
    return reps.mean(1), [(reps[:, 0], reps[:, 1])]


def arguments(p):
    p.add_argument("hbec", type=Path)


def measure(t, genes, a):
    return response(t, genes, a.hbec)


def load():
    t, genes, d, views = panel()
    if (
        (len(t), len(genes)) != EXPECTED[D]
        or not genes.is_unique
        or not t["sample"].is_unique
        or t.isna().any().any()
    ):
        raise ValueError("Changed assay or missing data")
    if (
        set(views) != set(STATES)
        or any(
            z.shape != EXPECTED[D] or not np.isfinite(z).all() for z in views.values()
        )
        or (t.um <= 0).any()
        or not np.isfinite(t.um).all()
        or len(d) != len(genes)
        or t.block.nunique() != 2
    ):
        raise ValueError("Changed features")
    t["family"] = merged_ids(t)
    if (
        t.groupby("key").family.nunique().max() != 1
        or not t.groupby("earlier").family.nunique().eq(1).all()
    ):
        raise ValueError("Split chemical family")
    rows = t.groupby("id")
    if (
        not rows.size().eq(2 if D == "alz" else 1).all()
        or not rows["block"].nunique().eq(1).all()
    ):
        raise ValueError("A choice spans plates")
    if D == "alz" and not all(set(a.um) == {1, 10} for _, a in rows):
        raise ValueError("Missing amount")
    return t, genes, unit(d, center=D != "copd"), views


if __name__ == "__main__":
    t, genes, d, v = load()
    print(
        D,
        len(genes),
        "genes",
        t.family.nunique(),
        "families",
        t.id.nunique(),
        "choices",
        len(t),
        "rows",
    )
    for name in sorted(t.block.unique()):
        tr, te = c.split(t, name, 1)
        print(name, len(te), len(tr), t.family.iloc[tr].nunique(), "training families")
