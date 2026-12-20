"""Map smoke and control observations, preserving person, day and within-person repeat."""

import argparse
import itertools
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from three_base import HERE, save, stamp, table
from v17 import Space

P = HERE / "smoke"
INPUT = "83076b7b26646cb0f9024d62a7a930b5d99d5bb0c31cf2adcf934bcb78c87ecf"
DAYS = (7, 14, 21)
PEOPLE = (1, 2, 3)
REGISTRY = {1: ("646466", 2), 2: ("642823", 1), 3: ("119095", 1)}
GROUP = {"early": (7, 14), "all": DAYS}
PAIR = ["person", "day", "repeat"]
PATTERN = r"(\d)_\d+_(\d+)_N(\d+)_Day-(\d+)_CSE-(0|3)"


def metadata(names):
    rows = []
    for v in names:
        a = re.fullmatch(PATTERN, v)
        if not a:
            raise ValueError("Unrecognized sample")
        donor, lot, rep, day, code = a.groups()
        p = int(donor)
        expected, start = REGISTRY[p]
        if lot != expected or not 0 <= int(rep) - start < 3:
            raise ValueError("Wrong donor identification")
        rows.append(
            {
                "person": p,
                "day": int(day),
                "repeat": int(rep) - start,
                "exposed": int(code == "3"),
                "column": v,
            }
        )
    order = PAIR + ["exposed"]
    x = pd.DataFrame(rows).sort_values(order, ignore_index=True)
    if list(x[order].itertuples(index=False, name=None)) != list(
        itertools.product(PEOPLE, DAYS, range(3), range(2))
    ):
        raise ValueError("Require all 27 pairs")
    return x


def source(file):
    if stamp(file) != INPUT:
        raise ValueError("Unexpected spreadsheet")
    t = pd.read_excel(file, keep_default_na=False)
    if t.shape != (14617, 65) or not t.EnsemblGene.str.startswith("ENSG").all():
        raise ValueError("Expected human gene rows")
    ann = metadata(t.columns[11:])
    raw = t[ann.column].to_numpy(float)
    if np.min(raw) < 0 or not np.isfinite(raw).all() or raw.max() < 1000:
        raise ValueError("Check expression scale")
    np.testing.assert_allclose(
        raw.mean(1), t.BaseMean.to_numpy(float), atol=1e-9, rtol=1e-10
    )
    labels = t.GeneName.replace("", np.nan)
    use = t[["EnsemblGene", "GeneName"]].copy()
    use["included"] = labels.notna()
    use["merged"] = use.included & labels.duplicated(keep=False)
    genes = pd.DataFrame(np.log2(raw + 1), columns=ann.column).groupby(labels).mean()
    if not genes.index.is_unique or not np.isfinite(genes).all().all():
        raise ValueError("Incomplete data")
    return ann, genes, use


def training(ann, raw, genes, p, g):
    """Difference within a culture. Fit PCA and whitening only on the other two donors."""
    if len(raw) != 54 or not np.array_equal(ann.exposed, [0, 1] * 27):
        raise ValueError("Require paired rows")
    valid = ann.day.isin(GROUP[g]).to_numpy()
    held = ann.person.eq(p).to_numpy()
    tr = valid & ~held
    a = raw - raw.reshape(27, 2, -1).mean(1).repeat(2, axis=0)
    panel = np.argsort(-a[tr].var(0), kind="stable")[:256]
    fit = PCA(n_components=8, svd_solver="full").fit(a[tr][:, panel])
    scale = np.sqrt(fit.explained_variance_)
    if len(panel) != 256 or min(scale) < 1.0e-9:
        raise ValueError("Degenerate projection")
    dual = fit.components_.T / scale
    kept = tr | held
    coordinates = ((a[kept][:, panel] - fit.mean_) @ dual).astype(np.float32)
    study = ann[kept]
    sp = Space(
        f"smoke-{g}-{p}",
        coordinates,
        study.exposed.to_numpy(),
        study.person.to_numpy(),
        np.array([j for j in PEOPLE if j != p]),
        np.array([p]),
        genes[panel],
        dual,
    )
    sp.validate()
    mask = np.isin(sp.donor, sp.train)
    if not np.array_equal(sp.labels[mask], ann.exposed[tr]) or held[tr].any():
        raise ValueError("Held exposure")
    return sp, mask, a[tr]


def run(file, check):
    ann, x, used = source(file)
    for name, data in [
        ("samples.csv", ann),
        ("symbols.csv.gz", used),
        ("expression.csv.gz", x.reset_index()),
    ]:
        save(P / name, data, check)
    ann, x = load()
    raw = x.to_numpy().T
    signatures = {}
    for p in PEOPLE:
        for g in GROUP:
            sp, mask, _t = training(ann, raw, x.index.to_numpy(str), p, g)
            signatures[sp.name] = sp.signature()
            if len(set(sp.donor[mask])) != 2 or set(sp.donor[~mask]) != {p}:
                raise ValueError("Donor overlap")
            y = raw.copy()
            y[ann.person == p] += np.random.default_rng(26).normal(
                size=y[ann.person == p].shape
            )
            s2, *_ = training(ann, y, x.index.to_numpy(str), p, g)
            if sp.signature() != s2.signature():
                raise ValueError("Test donor changed training inputs")
    files = [P / k for k in ["samples.csv", "symbols.csv.gz", "expression.csv.gz"]] + [
        HERE / k
        for k in [
            "SMOKE_PLAN.md",
            "smoke_data.py",
            "label_fit.py",
            "lung_fit.py",
            "airway_direction.py",
            "v17.py",
        ]
    ]
    save(
        P / "inputs.json",
        {
            "raw": INPUT,
            "files": {f.name: stamp(f) for f in files},
            "signatures": signatures,
        },
        check,
    )
    print(
        len(x), len(ann), int(used.merged.sum()), "rows in merged symbols", flush=True
    )


def load():
    a = table(P / "samples.csv")
    x = table(P / "expression.csv.gz").set_index("GeneName", verify_integrity=True)
    pd.testing.assert_frame_equal(a, metadata(x.columns))
    return a, x


def frozen():
    f = json.loads((P / "inputs.json").read_text())
    for name, h in f["files"].items():
        if stamp((HERE if name.endswith((".md", ".py")) else P) / name) != h:
            raise ValueError("Input changed " + name)
    return (*load(), f["signatures"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
