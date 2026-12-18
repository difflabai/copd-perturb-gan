"""Run the pinned Google model once per distinct drug, amount and context."""

import argparse
import json
import sys

import numpy as np
import pandas as pd

from common import HERE, PINS, load, publish, scope
from gemma_inputs import LEVEL, OUT, prompts, roster


def run(d, device, write):
    sys.path.insert(0, str(HERE.parent / "mechanisms"))
    import represent as r
    from cohort import chemistry

    panel = prompts(d)
    publish(OUT / d / "prompts.csv", panel, True)
    z = chemistry().loc[panel.key].reset_index()
    if not (
        z.id.eq(z.parent).all()
        and z.id.equals(panel.key)
        and z.inchiKey.equals(panel.inchikey)
        and z.name.str.lower().equals(panel.name)
        and z.canonicalSmiles.fillna("").ne("").all()
    ):
        raise ValueError("Parent or chemistry drift")
    panel["smiles"] = z.canonicalSmiles
    panel["key"] = panel.id
    f = OUT / d
    env = json.loads((scope(d) / "mechanisms/inference.json").read_text())["model"]
    net = r.load_model(device)
    if env != r.environment(net, device):
        raise ValueError("Inference environment")
    print(d, len(panel), env, flush=True)
    result = list(r.vectors(r.entries(d, panel), net, device, d))
    t = pd.DataFrame([rec for rec, _ in result])
    bits = np.stack([v for _, v in result])
    order = {s: r.ordered(t, panel, s) for s in r.STATES}
    if (
        not t["hash"].is_unique
        or not t.token_sha.is_unique
        or t.tokens.min() <= t.prefix.max()
        or t.groupby("key").size().ne(2).any()
    ):
        raise ValueError("Repeated or invalid prompt")
    np.testing.assert_array_equal(*[bits[i, 0] for i in order.values()])
    old = load(scope(d) / "mechanisms/prompts.csv")
    both = t[t["key"].str.endswith("@10") | t["key"].eq("blank")].copy()
    both["key"] = both.key.str.replace("@10", "", regex=False)
    overlap = both.merge(
        old, on=["state", "key"], validate="1:1", suffixes=["", "_old"]
    )
    if len(overlap) < 2 or not (
        overlap["hash"].equals(overlap.hash_old)
        and overlap.token_sha.equals(overlap.token_sha_old)
    ):
        raise ValueError("Old 10 µM prompt changed")
    t["bits"] = [r.tensor_digest(v) for v in bits]
    publish(f / "inputs.csv", t, not write)
    arrays = {
        "id": panel.id.to_numpy(dtype=str),
        "prefix": bits[order["direct"][1:], 0],
        **{s: bits[i[1:], 1] for s, i in order.items()},
    }
    # Preserve the exact bfloat16 bits. No model weights or raw prompts.
    r.pack(f / "states.npz", arrays, write)
    old_keys = set(r.loaded(d).key)
    tasks = roster(d)
    summary = {}
    for group, a in tasks.groupby("comparison"):
        tab = a.merge(prompts(d)[LEVEL + ["id"]], on=LEVEL, validate="1:1")
        if len(tab) != len(a):
            raise ValueError("Missing prompt")
        summary[group] = {
            "drugs": a.key.nunique(),
            "amounts": len(a),
            "missing_at_fixed_ten": len(set(a.key) - old_keys),
        }
        if len(a) == a.key.nunique():
            continue
        last = tab.sort_values(["key", "pert_dose"])
        if not last.groupby("key").size().eq(2).all():
            raise ValueError("Pair integrity")
        idx = pd.Index(arrays["id"]).get_indexer(last.id)
        if idx.min() < 0:
            raise ValueError("Prompt mapping")
        for s in ["prefix", *r.STATES]:
            delta = arrays[s][idx[::2]] != arrays[s][idx[1::2]]
            summary[group]["changed_" + s] = int(delta.any(axis=1).sum())
    stamp = {
        "model": env,
        "results": summary,
        "prompts": len(t),
        "different_prompts": t.token_sha.nunique(),
        "matched_legacy_including_blanks": len(overlap),
        "state_hashes": {s: r.tensor_digest(a) for s, a in arrays.items() if s != "id"},
    }
    publish(f / "inference.json", stamp, not write)
    print(d, "ready", summary, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    run(args.disease, args.device, args.write)
