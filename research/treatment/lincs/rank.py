"""Hold out complete chemical families. Do not use the transfer outcomes here."""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

from catalogue import HERE, paths, registry
from signature import ANCHORS, AXES

sys.path.insert(0, str(HERE.parent / "morphology"))
from choices import DISPLAY, as_json, intervention
from kernels import Panel, cosine, families, neighbors, ridge, scaffold
from panels import OUTCOMES, inputs, target
from profiles import write_or_check

ROUND = "2026-12-12-lincs"
NAMES = {
    **DISPLAY,
    "rna3": "Three RNA neighbors",
    "rna": "RNA kernel",
    "mix": "Chemistry plus RNA",
    "metadata": "Cell line count and agreement",
    "combined": "Chemistry plus images",
    "plus_empirical": "Mixture with measured contrast",
    "plus_v17": "Mixture with ParticleGAN",
    "plus_separate": "Mixture with separate fits",
    "simulated": "CellGemma response kernel",
    "chem_simulated": "Chemistry plus CellGemma responses",
    "both": "Chemistry with both RNA sources",
}
TOPICS = {
    "copd": (
        "Airway growth using independent RNA profiles",
        "Growth Z above 1.96 at the single selected exposure.",
    ),
    "osteo": (
        "Bone formation warnings using independent RNA profiles",
        "ALP per DNA at most 70% of control. A hit is a warning.",
    ),
    "alz": (
        "Neuron and glia counts using independent RNA profiles",
        "All six margins met in at least two later runs.",
    ),
}
BASE = (
    "mean",
    "structure3",
    "rna3",
    "structure",
    "rna",
    "mix",
    "metadata",
    *("plus_" + name for name in AXES),
)


def family_graph(frame):
    mols = [Chem.MolFromSmiles(x) for x in frame.parent]
    assert [Chem.MolToInchiKey(m) for m in mols] == frame.key.tolist()
    fp = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=2048, includeChirality=False
    )
    x = [fp.GetFingerprint(m) for m in mols]
    sim = np.array([DataStructs.BulkTanimotoSimilarity(a, x) for a in x])
    group = families(frame.key.to_numpy(), sim, [scaffold(m) for m in mols])
    return sim, group


def feature_kernel(x, fit):
    mu = x[fit].mean(axis=0)
    sd = x[fit].std(axis=0)
    z = (x - mu) / np.where(sd > 1e-12, sd, np.inf)
    return z @ z.T


SIM = ("simulated", "chem_simulated", "both")


def weights(chem, expr, extra, fit, q, image=None, simulated=None):
    assert not np.intersect1d(fit, q).size and len(fit)

    def take(a):
        return a[np.ix_(q, fit)]

    def did(a):
        return ridge(a[np.ix_(fit, fit)], take(a))

    mix = (chem + expr) / 2
    out = {
        "mean": np.full((len(q), len(fit)), 1 / len(fit)),
        "structure3": neighbors(take(chem)),
        "rna3": neighbors(take(expr)),
        "structure": did(chem),
        "rna": did(expr),
        "mix": did(mix),
    }
    out["metadata"] = did(feature_kernel(extra[:, :2], fit))
    for i, name in enumerate(AXES, 2):
        aux = feature_kernel(extra[:, [i]], fit)
        # A constant projection adds no information, so retain the mixture's penalty.
        out["plus_" + name] = did((mix + aux) / 2) if np.any(aux) else out["mix"]
    if simulated is not None:
        out["simulated"] = did(simulated)
        out["chem_simulated"] = did((chem + simulated) / 2)
        out["both"] = did(0.5 * chem + 0.25 * (expr + simulated))
    if image is not None:
        out["image"] = did(image)
        out["combined"] = did((chem + image) / 2)
    return np.stack(list(out.values()))


@dataclass
class Experiment:
    disease: str
    folder: Path
    variant: str
    panel: Panel
    table: pd.DataFrame
    available: np.ndarray
    y: np.ndarray
    test: np.ndarray
    extra: dict
    levels: list
    image: object
    simulated: object = None

    @property
    def methods(self):
        return (
            BASE
            + (SIM if self.simulated is not None else ())
            + (("image", "combined") if self.image is not None else ())
        )

    @classmethod
    def build(cls, d, root, variant="main"):
        pool = "nine" if variant == "nine" else "full"
        space = "expanded" if variant == "expanded" else "landmark"
        full = (
            registry(root)
            .drop_duplicates("key")
            .sort_values("key")
            .reset_index(drop=True)
        )
        sim, group = family_graph(full)
        hits = pd.read_csv(
            root / "links.csv", dtype={"number": str}, keep_default_na=False
        ).drop_duplicates("key")
        levels = pd.read_csv(root / "summary.csv")
        levels = levels[levels.pool == pool]
        vectors = pd.read_csv(root / "vectors.csv.gz")
        vectors = vectors[vectors.pool == pool].drop(columns="pool")
        ok = levels.groupby("key").anchor.nunique() == len(ANCHORS[d])
        if variant == "close":
            ok &= levels.groupby("key").within_two.min() > 0
        keep = full.key.isin(ok.index[ok])
        if variant != "connectivity":
            keep &= full.key.isin(hits.loc[hits.quality == "exact", "key"])
        if variant == "no_p38":
            keep &= ~full.name.str.lower().isin(["losmapimod", "neflamapimod"])
        if variant == "development":
            keep &= full.series.eq("signaling")
        image = None
        if variant == "images":
            v = pd.read_csv(root.parent / "morphology/vectors.csv.gz", index_col="jump")
            keep &= full.excluded.eq("") & full.jump.isin(v.index)
            image = cosine(v.loc[full.loc[keep, "jump"]].to_numpy(float))
        book = full[keep].reset_index(drop=True).copy()
        book["quality"] = hits.set_index("key").quality.loc[book.key].to_numpy()
        book["family"] = group[keep]
        g = sim[keep][:, keep]
        panel = Panel(book.key.to_numpy(), book.family.to_numpy(), (g,))
        data = []
        for a in ANCHORS[d]:
            r = (
                vectors[vectors.anchor.eq(a)]
                .drop(columns="anchor")
                .set_index("key")
                .loc[book.key]
            )
            z = levels[levels.anchor.eq(a)].set_index("key").loc[book.key]
            x = r.to_numpy(float)
            assert x.shape == (len(book), 978) and z.index.is_unique
            np.testing.assert_allclose(np.linalg.norm(x, axis=1), 1, atol=1e-8)
            features = np.column_stack(
                [np.log1p(z.lines), z.agreement, *[z[space + "_" + k] for k in AXES]]
            )
            assert np.isfinite(features).all()
            data.append((cosine(x), features))
        simulated = None
        if d == "copd":
            g = pd.read_csv(root / "generated.csv.gz")
            simulated = []
            for a in ANCHORS[d]:
                raw = (
                    g[g.anchor == a]
                    .drop(columns=["anchor", "name"])
                    .set_index("key")
                    .loc[book.key]
                )
                assert set(raw.columns) <= set(vectors.columns)
                x = raw.to_numpy(float)
                assert np.isfinite(x).all() and np.min(np.linalg.norm(x, axis=1)) > 0
                simulated.append(cosine(x))
        area = root.parent / "morphology"
        fit, y, extra = inputs(book, area, d, variant)
        test = (
            book.series.eq("epigenetic").to_numpy()
            if d == "osteo" and variant != "development"
            else fit.copy()
        )
        assert not np.isfinite(y[~fit]).any() and np.isfinite(y[fit]).all()
        if test.sum() < 5 or len(set(book.family[fit])) < 3:
            return None
        return cls(
            d, area, variant, panel, book, fit, y, test, extra, data, image, simulated
        )

    def predict(self, fraction=1.0, trial=0, drop=False):
        q = np.flatnonzero(self.test)
        fit = self.available
        y = self.y
        a = self.panel
        out = np.full((len(self.methods), len(y), y.shape[1]), np.nan)
        n = np.zeros(len(y), int)
        families = np.zeros(len(y), int)
        near = np.full(len(y), -1, int)
        for train, held in a.folds(fit, q, fraction, trial, drop):
            assert not (set(a.group[train]) & set(a.group[held]))
            for i in held:
                n[i] = len(train)
                near[i] = a.closest(train, i)
                families[i] = len(set(a.group[train]))
            for j, (expr, feat) in enumerate(self.levels):
                w = weights(
                    a.matrices[0],
                    expr,
                    feat,
                    train,
                    held,
                    self.image,
                    None if self.simulated is None else self.simulated[j],
                )
                assert w.shape == (len(self.methods), len(held), len(train))
                if len(self.levels) == 1:
                    out[:, held, :] = w @ y[train]
                else:
                    out[:, held, j] = w @ y[train, j]
        assert np.isfinite(out[:, q]).all() and (near[q] >= 0).all()
        frame = self.table.loc[
            self.test, ["key", "number", "name", "family", "quality"]
        ].copy()
        frame["n_fit"] = n[q]
        frame["n_families"] = families[q]
        frame["nearest"] = a.keys[near[q]]
        frame["similarity"] = a.matrices[0][q, near[q]]
        return out[:, q, :], frame

    def order(self, fraction=1.0, trial=0, drop=False):
        pred, frame = self.predict(fraction, trial, drop)
        scores, um = target(self.disease, pred)
        rules = {rule: (scores[i], um[i]) for i, rule in enumerate(self.methods)}
        if fraction == 1.0 and not drop:
            rules.update(self.extra)
        result = []
        for i, (rule, (v, ds)) in enumerate(rules.items()):
            rec = frame.copy()
            if i < len(self.methods):
                rec[OUTCOMES[self.disease]] = pred[i]
            rec["score"] = [float(f"{a:.12g}") for a in v]
            rec["um"] = ds
            rec["rule"] = rule
            rec["variant"] = "omit_nearest" if drop else self.variant
            rec = rec.sort_values(["score", "key"], ascending=[False, True])
            rec["rank"] = np.arange(len(rec)) + 1
            rec["selected"] = rec["rank"] <= 5
            if fraction == 1.0:
                rec["id"] = [
                    intervention(self.disease, r) for r in rec.to_dict("records")
                ]
            else:
                rec = rec[
                    [
                        "key",
                        "family",
                        "n_fit",
                        "n_families",
                        "score",
                        "rule",
                        "um",
                        "rank",
                        "selected",
                    ]
                ]
                rec["fraction"] = fraction
                rec["trial"] = trial
            result.append(rec)
        return pd.concat(result, ignore_index=True)


def register(d, root, table, write):
    path = root.parents[1] / "rounds" / ROUND
    if write:
        path.mkdir(parents=True, exist_ok=True)
    picks = {
        NAMES[k]: g.id.tolist()
        for k, g in table[table.selected].groupby("rule", sort=False)
    }
    assert all(len(set(p)) == len(p) == 5 for p in picks.values())
    title, endpoint = TOPICS[d]
    as_json(
        path / "round.json",
        {
            "title": title,
            "endpoint": endpoint,
            "design": "Retrospective comparison using 24-hour LINCS profiles. Complete chemical families are held out for prediction. The original endpoint measurements are known.",
            "source": "research/treatment/lincs/PROTOCOL.md",
        },
        write,
    )
    as_json(path / "picks.json", picks, write)


def run(d, root, write):
    main = Experiment.build(d, root)
    table = main.order()
    register(d, root, table, write)
    tables = [table, main.order(drop=True)]
    variants = ["nine", "close", "connectivity", "expanded", "images"]
    if d == "osteo":
        variants.append("development")
    if d == "alz":
        variants.append("no_p38")
    for v in variants:
        other = Experiment.build(d, root, v)
        if other is not None:
            tables.append(other.order())
        else:
            print("Too few eligible parents", d, v)
    x = pd.concat(tables, ignore_index=True)
    write_or_check(root / "predictions.csv", x, write)
    print("Predictions", d, x.groupby("variant").key.nunique().to_dict(), flush=True)
    rows = [main.order(f, i) for f in (0.25, 0.5) for i in range(20)]
    write_or_check(
        root / "subsamples.csv.gz", pd.concat(rows, ignore_index=True), write
    )
    print("Verified", d, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for d, root in paths().items():
        run(d, root, args.write)
