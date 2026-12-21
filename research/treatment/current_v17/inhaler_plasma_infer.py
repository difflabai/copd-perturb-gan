"""Run the frozen drug prompts with paired decimal and scientific concentration strings."""

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_trial as trial
    import inhaler_text_infer as text
    from inhaler_text_infer import (
        BONE,
        HERE,
        TYPES,
        bf,
        f,
        inf,
        panel,
        publish,
        rank,
        read,
        stamp,
    )
require_local(text, trial, panel, rank, inf, f, bf)
P = HERE / "inhaler_plasma"
DATA = P / "panel.csv"
PREP = P / "inputs.json"
RECEIPT = P / "predictions.json"
FILES = [
    HERE / "INHALER_PLASMA_PLAN.md",
    HERE / "inhaler_plasma_infer.py",
    text.PREP,
    text.RECEIPT,
    trial.INFO,
    rank.LOCK,
]
N = 91


def notation(v):
    s = Decimal(f"{v:.3g}")
    return format(s, "f"), format(s, "e")


def make():
    src = read(text.DATA)
    text.verify_panel(src, panel.frozen())
    exp = trial.checked()["exposure"]
    out = []
    for r in src.itertuples(index=False):
        amounts = exp[exp.id == r.molecule]
        if len(amounts) != (2 if r.molecule == panel.FP else 1):
            raise ValueError("Doses")
        levels = [
            ("blood", a.steroid_mcg, a.peak_total_plasma_nm)
            for a in amounts.itertuples()
        ]
        if r.form == "main" and r.version == 0:
            levels.append(("fixed", 0, 1))
        for source, dose, nm in levels:
            for label, literal in zip(
                ["decimal", "scientific"], notation(nm / 1000), strict=True
            ):
                # Prefix keeps text unchanged in a CSV round trip.
                out.append(
                    {
                        "key": f"{r.key}_{dose}_{label}",
                        "molecule": r.molecule,
                        "form": r.form,
                        "name": r.name,
                        "smiles": r.smiles,
                        "inchikey": r.inchikey,
                        "parent": r.parent,
                        "version": r.version,
                        "base": r.key,
                        "source": source,
                        "mcg": dose,
                        "style": label,
                        "um": float(literal),
                        "entry": literal + " uM",
                    }
                )
    x = pd.DataFrame(out)
    if (
        len(x) != N - 1
        or not x.key.is_unique
        or x.duplicated(["smiles", "entry"]).any()
    ):
        raise ValueError("Duplicate key or concentration")
    for _, g in x.groupby(["base", "mcg"]):
        if (
            len(g) != 2
            or g.entry.nunique() != 2
            or len({Decimal(k.split()[0]) for k in g.entry}) != 1
        ):
            raise ValueError("Numerical mismatch")
    return x


def inputs():
    return {str(k.relative_to(HERE)): stamp(k) for k in [DATA, *FILES]}


def bases():
    v, t, genes, originals, env = text.bases()
    publish(DATA, make(), True)
    if json.loads(PREP.read_bytes()) != inputs():
        raise ValueError("Changed inputs")
    x = read(DATA)
    ref = panel.frozen()
    refs = ref[(ref.nm == 1) & (ref.label == "named") & (ref.form == "main")].set_index(
        "molecule", verify_integrity=True
    )
    if BONE:
        origin, _, raw = inf.frozen()
        keys = ["blank", *origin.key]
        a = {k: raw[k]["generated"] for k in TYPES}
    else:
        keys, _, raw = inf.frozen()
        a = {"lung": raw["generated"]}
    checks = {k: {"blank": originals[k]["blank"]} for k in TYPES}
    for r in x[(x.source == "fixed") & (x["style"] == "decimal")].itertuples():
        # The original 1 nM decimal prompt serves as an exact control.
        ix = keys.index(refs.at[r.molecule, "key"])
        for k in TYPES:
            checks[k][r.key] = a[k][ix]
    return x, v, t, genes, checks, env


def prompts(model, x, v):
    old = text.text(model, v)
    rows = read(text.P / "diagnostics.csv")
    refs = rows.set_index(["tissue", "key"], verify_integrity=True).prompt_hash
    base = {}
    for s, k, h, a in old:
        if refs.at[s, k] != h or hashlib.sha256(a.encode()).hexdigest() != h:
            raise ValueError("Changed previous prompt")
        base[s, k] = (h, a)
    one = read(panel.P / "diagnostics.csv")
    if not BONE:
        one["tissue"] = "lung"
    one = (
        one[one.state == "generated"]
        .set_index(["tissue", "key"], verify_integrity=True)
        .prompt_hash
    )
    all_rows = []
    for s in TYPES:
        all_rows.append((s, "blank", *base[s, "blank"]))
        for q in x.itertuples():
            _, a = base[s, q.base]
            prefix = f"Drug name: {q.name}\nDrug SMILES: {q.smiles}\nConcentration: "
            start = prefix + "1 uM"
            if a.count(start) != 1:
                raise ValueError("Unclear dose")
            draft = a.replace(start, prefix + q.entry)
            h = hashlib.sha256(draft.encode()).hexdigest()
            if (
                q.source == "fixed"
                and q.entry == "0.001 uM"
                and h != one.at[s, q.molecule + "_main_1_named"]
            ):
                raise ValueError("Incorrect format control")
            all_rows.append((s, q.key, h, draft))
    if len({p[2] for p in all_rows}) != len(TYPES) * N:
        raise ValueError("Duplicate prompt")
    return all_rows


def validate(s, a, stats, x, genes, originals):
    f.verify(a, stats, ["blank", *x.key], genes[s])
    if (
        len(stats) != N
        or not stats.confirmed.all()
        or stats.prompt_hash.nunique() != N
        or len(originals[s]) != 4
    ):
        raise ValueError("Missing confirmation")
    for j, k in enumerate(stats.key):
        if k in originals[s]:
            np.testing.assert_array_equal(a[j], originals[s][k])
    return bf.data_hash(a)


def checked():
    x, _v, t, genes, originals, env = bases()
    info = json.loads(RECEIPT.read_bytes())
    stats = read(P / "diagnostics.csv")
    if (
        info["sources"] != inputs()
        or info["env"] != env
        or info["stats"] != stamp(P / "diagnostics.csv")
        or len(stats) != len(TYPES) * N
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
        vec = rank.r.by_position(a.astype(float))["balanced"]
        result[s] = (-1 if s == "formation" else 1) * rank.r.daily.cosine(vec, t[s])
    result["score"] = result[list(TYPES)].mean(axis=1)
    baseline = read(panel.P / "scores.csv").set_index("key", verify_integrity=True)
    b = result[(result.source == "fixed") & (result["style"] == "decimal")]
    np.testing.assert_allclose(
        b.score,
        baseline.loc[b.molecule + "_main_1_named", rank.MAIN],
        rtol=1e-12,
        atol=1e-14,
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
        publish(DATA, make(), check)
        publish(PREP, inputs(), check)
    x, v, _t, genes, originals, env = bases()
    batch_all = prompts(model, x, v)
    print(len(batch_all), stamp(DATA), flush=True)
    if prepare:
        return
    tok, net, actual = bf.load(model, device)
    if env != actual:
        raise ValueError("Wrong model or environment")
    rows = []
    digests = {}
    for s in TYPES:
        batch = [p for p in batch_all if p[0] == s]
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
