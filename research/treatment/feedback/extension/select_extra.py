"""Apply fixed policies and repeat the matched comparisons before loading test labels."""

import argparse
import hashlib

import numpy as np
import pandas as pd
from rdkit import Chem

# isort: off
from refit import HERE, COLS, TASKS, directory, home, inventory, read, save
from fitness import Batch, W, bits_kernel, FINGERPRINT, source_reward
from choose import EARLY, CONTROL, PRIMARY_NAME, LINK, NOSTATE, NOEARLY, tag
from propose import SEEDS
from robustness import (
    RUNS,
    REMOVED,
    NORMAL,
    FRESH,
    ELITE,
    controller_weights,
    modify,
    orders,
)

SLOTS = [f"slot_{i}" for i in range(1, 6)]
REPEAT = [NORMAL, FRESH, ELITE]


def get_batch(q, d, source=None):
    if not q.study.eq(d).all() or (source == d):
        raise ValueError("Mixed target labels")
    t = q.sort_values("inchi")
    ids = t.id.to_numpy()
    f = read(home(d) / "signals.csv.gz").set_index("id", verify_integrity=True).loc[ids]
    np.testing.assert_array_equal(t.inchi, f.inchi)
    x = f[COLS].to_numpy(float)
    np.testing.assert_array_equal(x[:, 14], t.early)
    fp = bits_kernel(
        np.stack(
            [FINGERPRINT.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in t.parent]
        )
    )
    y = None if source is None else source_reward(d, source, ids)
    return Batch(d, ids, t.inchi.to_numpy(), x, fp, y)


def sets(t, d):
    q = t[t.study.eq(d)]
    extra = q[~q.use]
    sel = {
        "added": extra,
        "outside_assay": extra[~extra.tau],
        "added_prism": extra[extra.primary.gt(0)],
        "original_prism": q[q.use & q.primary.gt(0)],
    }
    if d == "osteo":
        for name, part in [
            ("added", extra),
            ("outside_assay", extra[~extra.tau]),
            ("original", q[q.use]),
        ]:
            sel[name + "_initial_ok"] = part[part.initial_value.ge(0.8)]
    if min(map(len, sel.values())) < 5:
        raise ValueError("Unavailable search")
    a, b = (
        [get_batch(t[t.study.eq(k) & t[d].eq(stage)], k, d) for k in TASKS if k != d]
        for stage in ["initial", "selection"]
    )
    families = set(t.loc[t[d].isin(["initial", "selection"]), "group"])
    if any(families & set(w.group) for w in sel.values()):
        raise ValueError("Shared family")
    return a, b, {k: get_batch(z, d) for k, z in sel.items()}


def weights(a, b, t):
    fm = t.drop_duplicates("inchi").set_index("inchi").group
    if t.groupby("inchi").group.nunique().max() != 1:
        raise ValueError("Conflicting families")
    for mode in REMOVED:
        groups = [
            controller_weights(a, b, mode, s, fm) for s in np.array_split(RUNS, 32)
        ]
        for k in REPEAT:
            yield mode, k, RUNS, np.concatenate([q[k] for q in groups], axis=0)


def fixed(d):
    rule = read(directory(d) / "settings.csv").set_index(
        "method", verify_integrity=True
    )
    eligible = [EARLY, LINK] + [
        tag(k, s) for s in SEEDS for k in (CONTROL, PRIMARY_NAME, NOSTATE, NOEARLY)
    ]
    for k in eligible:
        if k in rule.index:
            mode = rule.loc[k, "mode"]
            yield (
                ("no_initial" if mode == "no_early" else mode),
                k,
                [-1],
                rule.loc[[k], W].to_numpy(float),
            )


def decide(t, d, write):
    a, b, cases = sets(t, d)
    keys = []
    for k, p in cases.items():
        keys.append(
            pd.DataFrame(
                {
                    "cohort": k,
                    "index": np.arange(len(p.ids)),
                    "id": p.ids,
                    "inchi": p.keys,
                }
            )
        )
        if p.y is not None:
            raise ValueError("Unexpected outcome")
    save(home(d) / "index.csv", pd.concat(keys, ignore_index=True), write)
    choices = []
    from itertools import chain

    for mode, k, seeds, z in chain(fixed(d), weights(a, b, t)):
        for group, tgt in cases.items():
            ids = orders(modify(tgt, mode), z)
            choices.append(
                pd.DataFrame(
                    dict(
                        cohort=group,
                        mode=mode,
                        method=k,
                        population=seeds,
                        **{field: ids[:, j] for j, field in enumerate(SLOTS)},
                    )
                )
            )
    movement = pd.concat(choices, ignore_index=True)
    if movement.duplicated(["cohort", "mode", "method", "population"]).any():
        raise ValueError("Duplicate policies")
    save(home(d) / "choices.csv.gz", movement, write)
    print(d, len(movement), {k: len(p.ids) for k, p in cases.items()}, flush=True)
    names = ["signals.csv.gz", "training.csv", "index.csv", "choices.csv.gz"]
    save(
        home(d) / "lock.json",
        {k: hashlib.sha256((home(d) / k).read_bytes()).hexdigest() for k in names},
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    frame = inventory().merge(
        read(HERE / "coverage.csv"),
        on=["study", "id", "inchi", "use"],
        validate="1:1",
        how="left",
    )
    if frame.primary.isna().any():
        raise ValueError("Coverage mismatch")
    for d in TASKS:
        decide(frame, d, args.write)
