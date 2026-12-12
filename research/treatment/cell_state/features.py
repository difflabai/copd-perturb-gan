"""Fit family-held models to a causal transformer's representations of the compounds."""

import argparse
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lincs"))
sys.path.insert(0, str(HERE.parent / "morphology"))
from kernels import neighbors, ridge
from rank import (
    NAMES,
    TOPICS,
    Experiment,
    Panel,
    as_json,
    cosine,
    family_graph,
    inputs,
    paths,
    registry,
    write_or_check,
)
from signature import ANCHORS

ROUND = "2026-12-12-cell-state"
ARMS = {
    "text": "Drug text",
    "prefix": "Model before cell input",
    "reference": "Reference input",
    "case": "Measured case input",
    "observed": "Measured difference",
    "conditional": "Joint fit difference",
    "separate": "Separate fit difference",
}
METHODS = ("mean", "structure3", "structure", *ARMS, *("chem_" + name for name in ARMS))
DISPLAY = {
    **NAMES,
    **ARMS,
    **{"chem_" + k: "Structure and " + v.lower() for k, v in ARMS.items()},
}


def folders():
    return {d: f.parent / "cell_state" for d, f in paths().items()}


def unpack(bits):
    assert bits.dtype == np.uint16
    return (bits.astype(np.uint32) << 16).view(np.float32)


def joint(sim, rep):
    return sim if not np.any(rep) else 0.5 * (sim + rep)


def kernels_fit(sim, features, fit, test):
    # All standardization is per vector, independent of other rows.
    select = np.ix_(test, fit)
    sub = np.ix_(fit, fit)

    def f(w):
        return ridge(w[sub], w[select])

    return np.stack(
        [
            np.full((len(test), len(fit)), 1 / len(fit)),
            neighbors(sim[select]),
            f(sim),
            *[f(features[k]) for k in ARMS],
            *[f(joint(sim, features[k])) for k in ARMS],
        ]
    )


def reduce_vectors(raw):
    # Within each state subtract the no-drug prompt from the final state.
    # Last row is always the blank. The prefix does not include either gene list.
    levels = {state: val[:-1, 1] - val[-1, 1] for state, val in raw.items()}
    pre = raw["reference"][:, 0]
    return {
        "prefix": pre[:-1] - pre[-1],
        "reference": levels["reference"],
        "case": levels["direct"],
        **{
            key: levels[name] - levels["reference"]
            for key, name in [
                ("observed", "direct"),
                ("conditional", "conditional"),
                ("separate", "separate"),
            ]
        },
    }


def text_kernel(panel):
    # Exact count inner product. The union alphabet changes neither counts nor norms.
    terms = [
        f"Drug name: {r.name}\nDrug SMILES: {r.smiles}\nConcentration: {r.um:g} uM"
        for r in panel.itertuples()
    ]
    mat = CountVectorizer(
        analyzer="char", ngram_range=(2, 4), lowercase=False, dtype=np.float64
    ).fit_transform(terms)
    gram = (mat @ mat.T).toarray()
    return gram / np.sqrt(np.outer(gram.diagonal(), gram.diagonal()))


def response_covariates(prompt, panel, values):
    keys = panel.key.tolist() + ["blank"]
    raw = {}
    for state in ["reference", "direct", "conditional", "separate"]:
        frame = prompt[prompt.state == state].set_index("key", drop=False)
        assert frame.index.is_unique and set(frame.index) == set(keys)
        raw[state] = values[frame.loc[keys, "row"].values]
    return reduce_vectors(raw)


@lru_cache(maxsize=3)
def covariates(d, root):
    m = pd.read_csv(root / "prompts.csv", keep_default_na=False)
    m["row"] = np.arange(len(m))
    meta = json.loads((root / "run.json").read_text())
    assert meta["revision"] == "6212145e0131d3744171739ea5232afc6aaa7c76"
    with np.load(root / "representations.npz", allow_pickle=False) as f:
        np.testing.assert_array_equal(f["index"], m.prompt_hash)
        bits = f["states"]
    assert bits.shape == (len(m), 2, 2560)
    assert (
        hashlib.sha256(bits.astype("<u2").tobytes()).hexdigest()
        == meta["bfloat16_sha256"]
    )
    vals = unpack(bits).astype(float)
    assert np.isfinite(vals).all()
    t = pd.read_csv(root / "drugs.csv", keep_default_na=False)
    measures = []
    levels = []
    vectors = []
    for a in ANCHORS[d]:
        z = m[m.um.eq(a) | m.key.eq("blank")]
        q = t[t.um.eq(a)].sort_values("key")
        x = response_covariates(z, q, vals)
        mat = {"text": text_kernel(q)}
        for name, u in x.items():
            mat[name] = cosine(u)
            mag = np.linalg.norm(u, axis=1)
            vals_between = mat[name][np.triu_indices(len(u), 1)]
            measures.append(
                {
                    "um": a,
                    "source": name,
                    "n": len(mag),
                    "zero": int((mag == 0).sum()),
                    "median_norm": np.median(mag),
                    "max_norm": mag.max(),
                    "median_cosine": np.median(vals_between),
                    "distinct": len(np.unique(u, axis=0)),
                }
            )
        levels.append(mat)
        vectors.append(x)
        if len(levels) == 1:
            keys = q.key.values
        else:
            np.testing.assert_array_equal(q.key.values, keys)
    dose = []
    if len(levels) == 2:
        for k in vectors[0]:
            x, y = vectors[0][k], vectors[1][k]
            radius = np.linalg.norm(x, axis=1) * np.linalg.norm(y, axis=1)
            c = np.divide(
                np.sum(x * y, axis=1),
                radius,
                out=np.full(len(x), np.nan),
                where=radius > 0,
            )
            dose.append(
                {
                    "source": k,
                    "changed": np.sum((x != y).any(axis=1)),
                    "n": len(x),
                    "cosine": np.nanmedian(c) if np.isfinite(c).any() else np.nan,
                }
            )
    return pd.Index(keys), levels, pd.DataFrame(measures), pd.DataFrame(dose)


class Bench(Experiment):
    @property
    def methods(self):
        return METHODS

    @classmethod
    def build(cls, d, root, variant="main"):
        full = (
            registry(root)
            .drop_duplicates("key")
            .sort_values("key")
            .reset_index(drop=True)
        )
        sim, group = family_graph(full)
        index, levels, *_ = covariates(d, root)
        np.testing.assert_array_equal(index, full.key.to_numpy())
        valid = np.ones(len(full), bool)
        if variant == "matched":
            eligible = Experiment.build(d, root.parent / "lincs")
            valid = full.key.isin(eligible.table.key).to_numpy()
        if variant == "no_p38":
            valid = (
                ~full.name.str.lower().isin(["losmapimod", "neflamapimod"]).to_numpy()
            )
        group = group[valid]
        sim = sim[valid][:, valid]
        book = (
            full[valid]
            .reset_index(drop=True)
            .assign(family=group, quality="registered")
        )
        matrices = [{k: a[valid][:, valid] for k, a in m.items()} for m in levels]
        panel = Panel(book.key.to_numpy(), group, (sim,))
        area = root.parent / "morphology"
        fit, y, extra = inputs(book, area, d, variant)
        test = book.series.eq("epigenetic").to_numpy() if d == "osteo" else fit.copy()
        assert not np.isfinite(y[~fit]).any() and np.isfinite(y[fit]).all()
        return cls(d, area, variant, panel, book, fit, y, test, extra, matrices, None)

    def predict(self, fraction=1.0, trial=0, drop=False):
        valid = np.flatnonzero(self.test)
        a = self.panel
        out = np.full((len(METHODS), len(a.keys), self.y.shape[1]), np.nan)
        n = np.zeros(len(a.keys), int)
        groups = n.copy()
        near = n.copy()
        for train, held in a.folds(self.available, valid, fraction, trial, drop):
            assert not set(a.group[train]) & set(a.group[held])
            for i in held:
                n[i] = len(train)
                groups[i] = len(set(a.group[train]))
                near[i] = a.closest(train, i)
            for j, m in enumerate(self.levels):
                w = kernels_fit(a.matrices[0], m, train, held)
                if len(self.levels) == 1:
                    out[:, held, :] = w @ self.y[train]
                else:
                    out[:, held, j] = w @ self.y[train, j]
        assert np.isfinite(out[:, valid]).all() and np.min(n[valid]) > 0
        t = self.table.loc[
            self.test, ["key", "number", "name", "family", "quality"]
        ].copy()
        t["n_fit"] = n[valid]
        t["n_families"] = groups[valid]
        t["nearest"] = a.keys[near[valid]]
        t["similarity"] = a.matrices[0][valid, near[valid]]
        return out[:, valid], t


def register(d, root, table, write):
    path = root.parents[1] / "rounds" / ROUND
    if write:
        path.mkdir(parents=True, exist_ok=True)
    groups = table[table.selected].groupby("rule", sort=False)
    picks = {DISPLAY[k]: g.id.tolist() for k, g in groups}
    assert len(picks) == len(groups) and all(
        len(set(p)) == len(p) == 5 for p in picks.values()
    )
    title = {
        "copd": "Airway growth choices",
        "alz": "Neuron and glia preservation",
        "osteo": "Bone formation warnings",
    }[d]
    as_json(
        path / "round.json",
        {
            "title": title + " using CellGemma representations",
            "endpoint": TOPICS[d][1],
            "design": "Retrospective family-held ranking. Drug-only text, measured and generated states use the same pool. Previous assay outcomes are known.",
            "source": "research/treatment/cell_state/PROTOCOL.md",
        },
        write,
    )
    as_json(path / "picks.json", picks, write)


def run(d, root, write):
    main = Bench.build(d, root)
    _, _, stats, dose = covariates(d, root)
    write_or_check(root / "norms.csv", stats, write)
    if len(dose):
        write_or_check(root / "dose.csv", dose, write)
    t = main.order()
    register(d, root, t, write)
    extra = [main.order(drop=True), Bench.build(d, root, "matched").order()]
    if d == "alz":
        extra.append(Bench.build(d, root, "no_p38").order())
    table = pd.concat([t, *extra], ignore_index=True)
    write_or_check(root / "predictions.csv", table, write)
    print(d, table.groupby("variant").key.nunique().to_dict(), flush=True)
    sub = [main.order(f, i) for f in (0.25, 0.5) for i in range(20)]
    write_or_check(root / "subsamples.csv.gz", pd.concat(sub, ignore_index=True), write)
    print("Verified", d, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--project")
    args = parser.parse_args()
    for d, root in folders().items():
        if not args.project or args.project == d:
            run(d, root, args.write)
