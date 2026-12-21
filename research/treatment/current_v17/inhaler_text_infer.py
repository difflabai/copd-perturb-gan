"""Probe the same five exact inhaler inputs with alternate, chemically equivalent SMILES."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_rank as rank
    import notation_panel as note
    from inhaler_bone_rank import HERE, inf, panel, publish, read, stamp
require_local(rank, panel, inf, note, rank.r, rank.r.daily)
f, bf = inf.f, inf.bf
BONE = panel.D == "osteo"
TYPES = ("formation", "breakdown") if BONE else ("lung",)
P = HERE / "inhaler_text"
FILES = [
    HERE / k
    for k in [
        "INHALER_TEXT_PLAN.md",
        "inhaler_text_infer.py",
        "notation_panel.py",
        "inhaler_bone_infer.py",
        "inhaler_bone_rank.py",
        "second_gene_rank.py",
        "second_gene.py",
        "everyday_rank.py",
        "blood_first.py",
    ]
] + [rank.LOCK, rank.RECEIPT]
DATA = P / "panel.csv"
PREP = P / "inputs.json"
RECEIPT = P / "predictions.json"


def make(model):
    tok = note.vocab(model)

    def size(s):
        return len(
            tok.encode(
                "Drug SMILES: " + s + "\nConcentration:", add_special_tokens=False
            )
        )

    x = panel.frozen()
    base = x[(x.nm == 1000) & (x.label == "named")]
    out = []
    for t in base.itertuples(index=False):
        s = t.smiles
        if note.rdkit.__version__ != "2025.09.6" or note.identity(s) != (s, t.inchikey):
            raise ValueError("Review exact structure")
        mol = note.Chem.MolFromSmiles(s)
        z = {
            note.Chem.MolToSmiles(mol, rootedAtAtom=i) for i in range(mol.GetNumAtoms())
        }
        z.update(
            note.Chem.MolToRandomSmilesVect(
                mol, 256, randomSeed=20261221, isomericSmiles=True
            )
        )
        z.discard(s)
        n = size(s)
        forms = sorted(
            (s1 for s1 in z if note.identity(s1) == (s, t.inchikey)),
            key=lambda q: (abs(size(q) - n), note.key(t.key, q)),
        )[:6]
        if len(forms) != 6:
            raise ValueError("Need six ways to write each molecule")
        for i, q in enumerate([s, *forms]):
            out.append(
                {
                    "key": t.key if not i else t.key + "_v" + str(i),
                    "version": i,
                    "parent": t.key,
                    "form": t.form,
                    "molecule": t.molecule,
                    "name": t.name,
                    "um": t.um,
                    "smiles": q,
                    "inchikey": t.inchikey,
                    "tokens": size(q),
                }
            )
    v = pd.DataFrame(out)
    verify_panel(v, x)
    return v


def verify_panel(v, x):
    base = x[(x.nm == 1000) & (x.label == "named")].set_index(
        "key", verify_integrity=True
    )
    if (
        len(v) != 35
        or not v.key.is_unique
        or not v.smiles.is_unique
        or set(v.parent) != set(base.index)
        or v.inchikey.nunique() != 5
    ):
        raise ValueError("Incomplete panel")
    for key, g in v.groupby("parent"):
        a = base.loc[key]
        if (
            list(g.version) != list(range(7))
            or g.smiles.iloc[0] != a.smiles
            or g.key.iloc[0] != key
        ):
            raise ValueError("Wrong reference")
        for q in g.itertuples(index=False):
            if note.identity(q.smiles) != (a.smiles, a.inchikey) or (
                q.inchikey,
                q.name,
                q.um,
                q.form,
                q.molecule,
            ) != (a.inchikey, a["name"], 1, a.form, a.molecule):
                raise ValueError("Changed chemical input")


def inputs():
    return {str(k.relative_to(HERE)): stamp(k) for k in [*FILES, DATA]}


def bases():
    x = read(DATA)
    verify_panel(x, panel.frozen())
    if json.loads(PREP.read_bytes()) != inputs():
        raise ValueError("Different inputs")
    if BONE:
        origin, t, d = inf.frozen()
        tk = ["blank", *origin.key]
        old = {s: d[s]["generated"] for s in TYPES}
        tissues = {s: t[s]["generated"].to_numpy(float) for s in TYPES}
        genes = {s: list(t[s].index) for s in TYPES}
    else:
        tk, b, d = inf.frozen()
        old = {"lung": d["generated"]}
        tissues = {"lung": b.generated.to_numpy(float)}
        genes = {"lung": list(b.gene)}
    env = json.loads(rank.RECEIPT.read_bytes())["environment"]
    originals = {
        s: {k: old[s][tk.index(k)] for k in ["blank", *x.parent.unique()]}
        for s in TYPES
    }
    return x, tissues, genes, originals, env


def text(model, x):
    if BONE:
        with local_imports():
            sys.path.insert(0, str(inf.b.cf.CODE))
            v = [
                (s, k, h, a)
                for s in TYPES
                for state, k, h, a in inf.b.cf.prompts(x, inf.b.F / s, model)
                if state == "generated"
            ]
    else:
        v = [
            ("lung", k, h, a)
            for state, k, h, a in f.f.cf.prompts(x, panel.cd.OUT, model)
            if state == "generated"
        ]
    if [(s, k) for s, k, h, a in v] != [
        (s, k) for s in TYPES for k in ["blank", *x.key]
    ] or len({p[2] for p in v}) != len(v):
        raise ValueError("Changed prompt order")
    table = read(panel.P / "diagnostics.csv")
    if not BONE:
        table["tissue"] = "lung"
    prior = (
        table[table.state == "generated"]
        .set_index(["tissue", "key"], verify_integrity=True)
        .prompt_hash.to_dict()
    )
    if any(prior.get((s, k), h) != h for s, k, h, a in v):
        raise ValueError("Changed canonical prompt")
    return v


def validate(s, a, stats, x, genes, originals):
    f.verify(a, stats, ["blank", *x.key], genes[s])
    if (
        len(stats) != 36
        or not stats.confirmed.all()
        or stats.prompt_hash.nunique() != 36
    ):
        raise ValueError("Missing duplicate check")
    for j, k in enumerate(stats.key):
        if k in originals[s]:
            np.testing.assert_array_equal(a[j], originals[s][k])
    return bf.data_hash(a)


def checked():
    x, t, genes, originals, env = bases()
    info = json.loads(RECEIPT.read_bytes())
    stats = read(P / "diagnostics.csv")
    if (
        info["sources"] != inputs()
        or info["env"] != env
        or info["stats"] != stamp(P / "diagnostics.csv")
        or len(stats) != len(TYPES) * 36
        or stats.prompt_hash.nunique() != len(stats)
    ):
        raise ValueError("Changed experiment")
    result = x.copy()
    for s in TYPES:
        with np.load(P / (s + ".npz"), allow_pickle=False) as z:
            a = z["vectors"]
        if (
            validate(s, a, stats[stats.tissue == s], x, genes, originals)
            != info["digests"][s]
        ):
            raise ValueError("Changed scores")
        v = rank.r.by_position(a.astype(float))["balanced"]
        result[s] = (-1 if s == "formation" else 1) * rank.r.daily.cosine(v, t[s])
    result["score"] = result[list(TYPES)].mean(axis=1)
    original = read(panel.P / "scores.csv").set_index("key", verify_integrity=True)
    b = result[result.version == 0]
    np.testing.assert_allclose(
        b.score, original.loc[b.parent, rank.MAIN], rtol=1e-12, atol=1e-14
    )
    return result


@torch.inference_mode()
def run(model, wheel, device, check, prepare):
    if not model:
        if not check or prepare or wheel:
            raise ValueError("Supply a snapshot")
        checked()
        return
    panel.active.audit(wheel)
    inf.active_receipts.run(True, None)
    if prepare:
        publish(DATA, make(model), check)
        publish(PREP, inputs(), check)
    x, _t, genes, originals, env = bases()
    prompts = text(model, x)
    print(len(prompts), stamp(DATA), flush=True)
    if prepare:
        return
    tok, net, actual = bf.load(model, device)
    if env != actual:
        raise ValueError("Wrong model or environment")
    rows = []
    digests = {}
    for s in TYPES:
        batch = [p for p in prompts if p[0] == s]
        vocab = bf.sign_vocab(tok, genes[s], batch[0][-1])
        vectors = []
        for i, (_, k, h, content) in enumerate(batch):
            a, info = f.infer(net, tok, content, vocab, device)
            b, more = f.infer(net, tok, content, vocab, device)
            np.testing.assert_array_equal(a, b)
            if info != more:
                raise ValueError("Different repeats")
            if k in originals[s]:
                np.testing.assert_array_equal(a, originals[s][k])
            vectors.append(a)
            rows.append(dict(tissue=s, key=k, prompt_hash=h, confirmed=True, **info))
            if i % 3 == 0:
                print(s, i, k, flush=True)
        a = np.stack(vectors)
        digests[s] = validate(
            s, a, pd.DataFrame(rows[-len(batch) :]), x, genes, originals
        )
        path = P / (s + ".npz")
        if check:
            with np.load(path, allow_pickle=False) as z:
                np.testing.assert_array_equal(z["vectors"], a)
        else:
            np.savez_compressed(path, vectors=a)
    publish(P / "diagnostics.csv", pd.DataFrame(rows), check)
    publish(
        RECEIPT,
        {
            "digests": digests,
            "sources": inputs(),
            "stats": stamp(P / "diagnostics.csv"),
            "env": env,
        },
        check,
    )
    checked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path, nargs="?")
    cli.add_argument("--wheel", type=Path)
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--prepare", action="store_true")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
