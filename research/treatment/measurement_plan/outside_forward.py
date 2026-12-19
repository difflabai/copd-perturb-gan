"""Recompute the two disease contexts from exact, identity-checked study materials."""

import argparse
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import gemma_features as gf
from common import HERE, PINS, load, publish, scope
from outside_inputs import LEVEL, OUT, panel


def prompts(d):
    t = panel(d)
    roster = load(OUT / "eligibility.csv")
    available = roster[roster.status.eq("eligible")]
    info = ["key", "name", "inchikey", "smiles", "family"]
    x = t[LEVEL].merge(available[info], on="key", how="left", validate="m:1")
    if (
        not t[info].equals(x[info])
        or not available.name.is_unique
        or not available.inchikey.is_unique
    ):
        raise ValueError("Compound map")
    from rdkit import Chem, rdBase

    with rdBase.BlockLogs():
        for r in x.drop_duplicates("key").itertuples():
            mol = Chem.MolFromSmiles(r.smiles)
            if mol is None or Chem.MolToInchiKey(mol) != r.inchikey:
                raise ValueError("Unverified structure")
    x["um"] = x.pert_dose.map(lambda n: np.format_float_positional(n, trim="-"))
    x["id"] = x.key + "@" + x.um
    if (
        x.isna().any().any()
        or x.duplicated(["name", "um"]).any()
        or not x.um.astype(float).equals(x.pert_dose.astype(float))
        or not x.id.is_unique
        or not x[LEVEL].equals(t[LEVEL])
        or not x.name.str.strip().str.lower().equals(x.name)
        or x.name.str.contains(r"[\r\n<>]").any()
    ):
        raise ValueError("Ambiguous prompt")
    return x


def generate(d, cache, device, check=False, prepare=False):
    sys.path.insert(0, str(HERE.parent / "mechanisms"))
    import represent as r

    forward = sys.modules["forward"]

    root = OUT / d
    panel = prompts(d)
    publish(root / "prompts.csv", panel, check or not prepare)
    panel["key"] = panel.id
    expected = json.loads((scope(d) / "mechanisms/inference.json").read_text())["model"]
    if prepare:
        inputs = pd.DataFrame([record for record, _ in r.entries(d, panel)])
    else:
        model = r.load_model(device)
        if r.environment(model, device) != expected:
            raise ValueError("Unexpected environment")
        with patch.object(forward, "cache", return_value=cache):
            results = list(r.vectors(r.entries(d, panel), model, device, d))
        inputs = pd.DataFrame([rec for rec, _ in results])
    if (
        len(inputs) != 2 * (len(panel) + 1)
        or not inputs["hash"].is_unique
        or not inputs.token_sha.is_unique
        or inputs.tokens.min() <= inputs.prefix.max()
        or not inputs.groupby("key").size().eq(2).all()
    ):
        raise ValueError("Missing, repeated or invalid prompt")
    order = {s: r.ordered(inputs, panel, s) for s in r.STATES}
    # Compare blank controls in each context with the actual run from the expansion.
    old = load(HERE / "expanded" / d / "inputs.csv")
    blank = old.loc[old.key.eq("blank")].reset_index(drop=True)
    a = inputs.loc[inputs.key.eq("blank")].reset_index(drop=True)
    if not a.equals(blank[list(a)]) or set(old.token_sha) & set(
        inputs[inputs.key.ne("blank")].token_sha
    ):
        raise ValueError("Changed context or reused prompt")
    publish(root / "tokens.csv", inputs, check or not prepare)
    if prepare:
        print(d, len(inputs), "tokenized")
        return
    bits = np.stack([v for _, v in results])
    np.testing.assert_array_equal(*[bits[i, 0] for i in order.values()])
    hashes = pd.Series([r.tensor_digest(v) for v in bits])
    if not hashes[inputs.key.eq("blank")].reset_index(drop=True).equals(blank.bits):
        raise ValueError("New blank inference differs")
    arrays = {
        "id": panel.id.to_numpy(dtype=str),
        "prefix": bits[order["direct"][1:], 0],
        **{s: bits[ix[1:], 1] for s, ix in order.items()},
    }
    r.pack(root / "states.npz", arrays, not check)
    record = {
        "model": expected,
        "prompts": len(inputs),
        "different_prompts": inputs.token_sha.nunique(),
        "state_hashes": {k: r.tensor_digest(v) for k, v in arrays.items() if k != "id"},
        "blank": blank.set_index("state").bits.to_dict(),
    }
    publish(root / "inference.json", record, check)
    states(d)
    print(d, len(panel), "verified states per representation", flush=True)


def states(d):
    publish(OUT / d / "prompts.csv", prompts(d), True)
    with patch.multiple(gf, OUT=OUT, prompts=prompts):
        return gf.directions(d, panel(d))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("cache", type=Path)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--device", default="cuda:0")
    args = p.parse_args()
    generate(args.disease, args.cache, args.device, args.check, args.prepare)
