"""Rank the original COPD trial panels from locked models. No outcomes are read."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from generate import REVISION, SEEDS, batches
from score import decode, decoder

import lung_data as ld
import lung_fit as lf
import lung_score as ls

BASE = ls.TARGETS.parent
OUT = ld.ROOT / "forecasts"
ROOT = BASE.parents[1] / "rounds"
PROGRAM = "programs"
DRUG = "molecules"
PANELS = [PROGRAM, DRUG]
CAP = 1024
PARENT = ["parent", "trial"]
RULE = "lung_" + ls.PRIMARY
COMP = "lung_direct"
COUNT = {PROGRAM: 21, DRUG: 14}
SLOTS = {PROGRAM: 5, DRUG: 4}
PLANS = {s: ROOT / f"2026-12-19-lung-{s}" for s in PANELS}
MODEL_LOCK = "3e6ddf00df6671e0f02272df0ab5580b051c8563"
PINS = {
    "draws/direct-127.json": "21bf56194d6c178c4d2de72ecc3a80270c6d900e5c82c8e73591edf03c4e925d",
    "draws/direct-293.json": "a914930c3bf2a7d2788c88f908e8d4ac3cf2acffe6aaf71b7deb1ad843ed1cac",
    "draws/direct-61.json": "c628b332ab19acecf99522e8e731b676b80b649caf8df6479b5ca2a00d9dd9c9",
    "profiles.csv.gz": "7a9c372a41c2f131f3fb7a8c5fbaa3731d2cd1c6c740bd95c6e4deb2ba2bb289",
    "panel.json": "498e3412fb9eacb21638abc3fd0d2f0079b53380c5f82211a33dbe6ce8c2b8e2",
    "batches.csv": "6f558ebd4f9801dc35bd42edec83c3640e15ca6606765660819135cb91428941",
    "genes.csv": "fa272b0fb1eb69939b68ede3ec7fc82544c979665178f06b9db5b3dd5e1ececd",
    "targets.csv": "01f3b3bd5f588091ef2abae029ae33107e1c9e37ab4adbd4e0c2144136259d86",
    "rna.csv": "e4d852bde9b7000739070ea1a13123ea13b19a88783707920f44707de2b5ee5b",
    "../transfer/scores.csv": "ba692f8979502993b512e103defb6b5d8791fa6d9a91fa39ee942d2422c64b3b",
    "alveolar_scores.csv": "237edf75a1d923e66f0b22057a811257c42f22e64b635eb693f8aae4e316b2b9",
}
LABELS = {
    RULE: "Whole lung · ParticleGAN 21, shared",
    "lung_v17-mixed": "Whole lung · ParticleGAN 17, shared",
    "lung_v21-separate": "Whole lung · ParticleGAN 21, separate",
    "lung_v17-separate": "Whole lung · ParticleGAN 17, separate",
    COMP: "Whole lung · measured",
    "lung_empirical": "Whole lung · measured in eight dimensions",
}
PREVIOUS = {
    "direct": "Airway · measured",
    "conditional": "Airway · joint",
    "separate": "Airway · separate",
    "empirical": "Airway · reconstruction",
    "enrolled": "Enrollment",
    "other": "Other indications",
    "popularity": "Target popularity",
    "abundance": "Reference abundance",
}
AT2 = {
    f"at2_{k}": label.replace("Airway", "Alveolar")
    for k, label in list(PREVIOUS.items())[:4]
}
NETS = {
    "cell_separate": "CellGemma · separate state",
    "cell_conditional": "CellGemma · joint state",
    "cell_direct": "CellGemma · measured state",
    "fusion": "ParticleGAN with CellGemma, ChemBERTa and tau network",
    "measured_mix": "Measured state with the same networks",
    "joint_mix": "Joint state with the same networks",
    "reference_mix": "Reference state with the same networks",
    "prefix_mix": "Before cell profile with the same networks",
    "chem_only": "ChemBERTa and tau network",
    "omit_tau": "Separate state with ChemBERTa only",
    "omit_bert": "Separate state with tau network only",
    "fingerprint": "Morgan similarity",
    "action": "Same target and action",
    "target": "Shared mechanism target",
    "chemberta": "ChemBERTa",
    "assay": "Tau and viability network",
    "cg_separate": "CellGemma features · separate",
    "cg_conditional": "CellGemma features · joint",
    "cg_direct": "CellGemma features · measured",
    "cg_reference": "CellGemma features · reference",
    "prefix": "CellGemma features · before profile",
}


def methods(panel):
    code = (
        LABELS
        if panel == PROGRAM
        else {k: v + " + CellGemma" for k, v in LABELS.items()}
    )
    return {**code, **PREVIOUS, **AT2, **(NETS if panel == DRUG else {})}


def load(f):
    return pd.read_csv(f, keep_default_na=False, float_precision="round_trip")


def check_prior():
    if any(ld.sha(BASE / key) != v for key, v in PINS.items()):
        raise ValueError("Prior drugs, decoder outputs or inputs changed")


def reconstruction(folder):
    methods = lf.lock()
    if methods != lf.ARMS:
        raise ValueError("Models not complete")
    names = ld.cache(folder, ld.STUDY)["genes"]
    frames = []
    for *_args, genes in ls.project(folder, methods):
        z = pd.DataFrame(
            {
                "lung_" + m: v
                for (m, n), v in genes.items()
                if n in (0, ls.FINAL) and m != ls.POOL
            },
            index=names,
        )
        if (
            set(z) != set(LABELS)
            or not z.index.is_unique
            or not np.isfinite(z).all().all()
        ):
            raise ValueError("Incomplete predictions")
        frames.append(z)
    # Average forecasts over seeds and folds before applying either ranking rule.
    return sum(frames) / len(frames)


def predictions(t):
    genes = load(ls.TARGETS)
    hit = t.reindex(genes.gene)
    x = genes[PARENT + ["gene"]].reset_index(drop=True)
    if x.duplicated().any():
        raise ValueError("Repeated mapping")
    x["available"] = genes.gene.isin(t.index)
    x[list(t)] = hit.fillna(0).to_numpy()
    return x


def rank_targets(g):
    cols = list(LABELS)
    z = g[PARENT].copy()
    z[cols] = g[cols].abs()
    z["available"] = g.available
    return z.groupby(PARENT, as_index=False, sort=False).max()


def cosine(v, projection):
    size = np.linalg.norm(v)
    den = np.linalg.norm(projection, axis=0)
    if (den <= 1e-12).any() or not np.isfinite(den).all() or not np.isfinite(size):
        raise ValueError("Empty or non-finite disease contrast")
    return np.zeros(len(den)) if size == 0 else -(v @ projection) / (size * den)


@torch.inference_mode()
def replay(t, model):
    if (
        model.name != REVISION
        or model.name != "6212145e0131d3744171739ea5232afc6aaa7c76"
    ):
        raise ValueError("Wrong Google revision")
    net = decoder(model)
    prompts = load(BASE / "batches.csv").set_index("file", verify_integrity=True)
    panel = json.loads((BASE / "panel.json").read_text())
    keys = {r["name"] + "@" + r["um"]: r["key"] for r in panel}
    if len(keys) != COUNT[DRUG] or any(r["um"] != "1" for r in panel):
        raise ValueError("Changed drug panel")
    original = load(BASE / "rna.csv")
    out = []
    for file, cfg, _, baseline in batches(BASE, model, cap=CAP):
        if cfg["profile"] != "direct":
            continue
        meta = json.loads((BASE / "draws" / file).read_text())
        if (
            meta["config"] != cfg
            or cfg["prompt_sha256"] != prompts.loc[file, "sha256"]
            or set(cfg["keys"]) != set(keys) | {"blank1", "blank2"}
        ):
            raise ValueError("Mismatch in draw")
        seed = cfg["seed"]
        matched = baseline.index.intersection(t.index)
        if not matched.is_unique or len(matched) < 5000:
            raise ValueError("Insufficient coverage")
        take = baseline.index.get_indexer(matched)
        a = t.loc[matched].to_numpy()
        decoded = {}
        for key, row in zip(cfg["keys"], meta["rows"], strict=True):
            pred, num, n = decode(row, baseline, net)
            parent = keys.get(key, key)
            ref = original[
                original.state.eq("direct")
                & original.seed.eq(seed)
                & original.parent.eq(parent)
            ]
            if (
                num != ref.mentions.item()
                or n != ref.unique.item()
                or n == 0
                or row["tokens"] != ref.tokens.item()
                or not 0 < row["tokens"] <= CAP
                or row["truncated"] != (row["tokens"] == CAP)
            ):
                raise ValueError("Changed response")
            decoded[parent] = pred, ref
        blank = (decoded["blank1"][0] + decoded["blank2"][0]) / 2
        for parent, (v, ref) in decoded.items():
            w = v - blank
            np.testing.assert_allclose(
                np.linalg.norm(w), ref.residual_norm.item(), rtol=2e-5, atol=1e-7
            )
            if parent.startswith("blank"):
                continue
            out.append(
                {
                    "parent": parent,
                    "seed": seed,
                    "shared": len(matched),
                    "nonzero": np.count_nonzero(w[take]),
                    "tokens": ref.tokens.item(),
                    "capped": ref.capped.item(),
                    "cell_direct": ref.cosine.item(),
                    **dict(zip(t.columns, cosine(w[take], a), strict=True)),
                }
            )
    x = pd.DataFrame(out)
    if (
        len(x) != COUNT[DRUG] * len(SEEDS)
        or x.duplicated(["parent", "seed"]).any()
        or set(x.seed) != set(SEEDS)
    ):
        raise ValueError("Incomplete drug ranking")
    return x


def merge(base, values, keys):
    out = base.merge(values, how="inner", on=keys, validate="1:1")
    if len(out) != len(base):
        raise ValueError("Unmatched drug")
    return out


def ranks(panel, g, z):
    p = panel == PROGRAM
    cols = ["parent", "trial", "name", "genes", *PREVIOUS]
    small = BASE.parent / "transfer" / "scores.csv"
    rows = load(BASE / "targets.csv")[cols] if p else load(small)[cols + list(NETS)]
    prev = load(BASE / "alveolar_scores.csv")
    rows = merge(rows, prev[PARENT + list(AT2)], PARENT)
    if p:
        rows = merge(rows, rank_targets(g), PARENT)
    else:
        means = z.groupby("parent", as_index=False)[[*LABELS, "cell_direct"]].mean()
        rows = merge(rows, means.rename(columns={"cell_direct": "check"}), ["parent"])
        np.testing.assert_allclose(
            rows.pop("check"), rows.cell_direct, atol=1e-12, rtol=0
        )
        rows = merge(rows, rank_targets(g)[PARENT + ["available"]], PARENT)
    if (
        len(rows) != COUNT[panel]
        or not rows.parent.is_unique
        or not rows.trial.is_unique
        or not np.isfinite(rows[list(methods(panel))]).all().all()
    ):
        raise ValueError("Unexpected roster or predictions")
    return rows


def order(t, key, k):
    return list(t.sort_values([key, "parent"], ascending=[False, True]).parent.head(k))


def lists(panel, t):
    return {label: order(t, key, SLOTS[panel]) for key, label in methods(panel).items()}


def save(name, t, check):
    ld.save(
        OUT / (name + ".csv"),
        t.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode(),
        check,
    )


def lock():
    files = [
        ld.ROOT / "lock.json",
        ls.HERE / "lung_score.py",
        ls.HERE / "lung_drugs.py",
        ls.HERE / "LUNG_PLAN.md",
        BASE.parent / "generate.py",
        BASE.parent / "score.py",
        BASE / "PROTOCOL.md",
        BASE / "SCORING.md",
        *[OUT / (k + ".csv") for k in ("targets", "draws", "decoder", *PANELS)],
        *[PLANS[s] / k for s in PANELS for k in ("round.json", "picks.json")],
    ]
    return {
        "revision": REVISION,
        "models": MODEL_LOCK,
        "inputs": PINS,
        "hashes": {str(f.relative_to(BASE.parents[1])): ld.sha(f) for f in files},
    }


def frozen():
    check_prior()
    if json.loads((OUT / "lock.json").read_text()) != lock():
        raise ValueError("Forecasts changed")
    frames = {}
    for panel in PANELS:
        t = load(OUT / (panel + ".csv"))
        if lists(panel, t) != json.loads((PLANS[panel] / "picks.json").read_text()):
            raise ValueError("Changed picks")
        frames[panel] = t
    return frames, load(OUT / "draws.csv")


def run(folder, model, check):
    check_prior()
    t = reconstruction(folder)
    g = predictions(t)
    z = replay(t, model)
    save("targets", g, check)
    save("draws", z, check)
    save(
        "decoder",
        pd.DataFrame(
            [
                {"file": p.name, "sha256": ld.sha(p)}
                for p in sorted((model / "decoders/tahoe").glob("*"))
                if p.is_file()
            ]
        ),
        check,
    )
    for panel in PANELS:
        rows = ranks(panel, g, z)
        save(panel, rows, check)
        title = (
            "mapped targets" if panel == PROGRAM else "drug predictions from CellGemma"
        )
        info = {
            "title": "COPD · whole lung and " + title,
            "endpoint": "A prespecified trial outcome favored the medicine over placebo at nominal P below 0.05 or with a 95% interval excluding no effect.",
            "design": f"Retrospective check on the same {len(rows)} known trials. No additional patients or independent treatment test. The lists break ties by drug ID.",
            "source": "research/treatment/current_v17/LUNG_PLAN.md",
        }
        ld.save(PLANS[panel] / "round.json", ld.encode(info), check)
        ld.save(
            PLANS[panel] / "picks.json",
            (json.dumps(lists(panel, rows), indent=2) + "\n").encode(),
            check,
        )
        print(
            panel,
            len(rows),
            "programs",
            len(methods(panel)),
            "rules",
            SLOTS[panel],
            "slots",
        )
    ld.save(OUT / "lock.json", ld.encode(lock()), check)
    frozen()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("model", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.folder, a.model, a.check)
