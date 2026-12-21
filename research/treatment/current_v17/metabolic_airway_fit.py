"""Recheck the 72 smoking-group fits against the current wheel. Keep deposits intact."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import active_train as train
    import airway_fit as fit
    from active_train import ARMS, active, label_fit
    from airway_fit import a
    from context_data import HERE, publish, stamp
require_local(train, label_fit, fit, a, active)
P = HERE / "metabolic" / "airway"


def matches(g, n, size, seed, archive):
    if (
        archive["arm"].item() != a.ARM
        or archive["seed"].item() != seed
        or archive["release"].item() != active.TRAINED
        or archive["wheel_sha256"].item() != active.TRAINED_WHEEL
    ):
        raise ValueError("Unexpected checkpoint")
    return {
        "study": a.SITES[g],
        "stratum": a.GROUPS[g],
        "group": g,
        "fold": n,
        "size": size,
        "seed": seed,
        "reference": active.TRAINED,
        "release": active.RELEASE,
        "wheel": active.WHEEL_SHA256,
        "checkpoint": stamp(fit.path(g, n, size, seed)),
        "training": archive["training_sha256"].item(),
        "fields": len(archive) - 6,
    }


def receipt(g):
    fit.lock()
    rows = []
    for i, n, size, seed in fit.jobs():
        if g != i:
            continue
        status, arch = fit.model(g, n, size, seed)
        if status != "completed":
            raise ValueError("Incomplete model")
        rows.append(matches(g, n, size, seed, arch))
    if len(rows) != 12:
        raise ValueError("Incomplete set")
    return rows


def path(g):
    return P / f"group{g}.json"


def run(g, folder, wheel, check):
    old = receipt(g)
    if folder is None:
        if not check or json.loads(path(g).read_bytes()) != old:
            raise ValueError("Supply training data or a valid receipt")
        return
    active.audit(wheel)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    payload = a.cache(folder, g)
    rows = []
    for i, n, size, seed in fit.jobs():
        if i != g:
            continue
        sp, *_ = a.build(payload, g, n, size)
        status, arch = fit.model(g, n, size, seed)
        record = matches(g, n, size, seed, arch)
        if status != "completed" or sp.signature() != record["training"]:
            raise ValueError("Training order changed")
        with patch.object(label_fit, "configuration", active.configuration):
            model = label_fit.fit(sp, seed, *ARMS[a.ARM])
        fields = train.compare(model, arch)
        if fields != record["fields"]:
            raise ValueError("Different archive fields")
        rows.append(record)
        print(sp.name, seed, "completed", fields, flush=True)
    if rows != old:
        raise ValueError("Replay differs")
    publish(path(g), rows, check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--folder", type=Path)
    cli.add_argument("--wheel", type=Path)
    cli.add_argument("--group", type=int, nargs="+", choices=range(len(a.GROUPS)))
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if bool(args.wheel) != bool(args.folder):
        cli.error("Supply both wheel and input cache")
    for g in args.group or range(len(a.GROUPS)):
        run(g, args.folder, args.wheel, args.check)
