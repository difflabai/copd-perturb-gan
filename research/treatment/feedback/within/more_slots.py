"""Post hoc coverage diagnostic. Lock a ten-slot budget without any refit."""

import argparse
import json

import numpy as np

# isort: off
from within_data import folder, rounds, batch, metadata, save, read, TASKS, TEST, K
from within_choose import EARLY, RIDGE, W, TITLE, END, information, required, hash_file


def extra_round(d):
    return rounds(d).parent / "2026-12-13-coverage"


def union(first, other):
    if (
        len(first) != 10
        or len(set(first)) != 10
        or len(other) != 5
        or len(set(other)) != 5
    ):
        raise ValueError("Slot count")
    return list(dict.fromkeys([*first[:K], *other, *first[K:]]))[:10]


def extend(d, write):
    root = folder(d)
    if information(d, required()) != json.loads((root / "lock.json").read_text()):
        raise ValueError("Earlier Nominations")
    q = batch(d, TEST)
    if q.y is not None:
        raise ValueError("No later label allowed")
    old = json.loads((rounds(d) / "picks.json").read_text())
    settings = read(root / "settings.csv").set_index("method", verify_integrity=True)

    def static(label):
        w = settings.loc[label, W].to_numpy(float)
        if w[-1] != 0:
            raise ValueError("Dynamic comparator")
        scores = q.x @ w[:-1]
        ix = np.argsort(-scores, kind="stable")[:10]
        chosen = q.ids[ix].tolist()
        if old[label] != chosen[:K]:
            raise ValueError("Earlier selection changed")
        return chosen

    first = static(RIDGE)
    direct = static(EARLY)
    labels = metadata(d)
    raw = (
        labels[labels.split.eq(TEST)]
        .sort_values(["initial_value", "inchi"], ascending=[False, True])
        .id[:10]
        .tolist()
    )
    if direct != raw:
        raise ValueError("Saturated early comparator")
    result = {RIDGE: first, EARLY: direct}
    for method, ids in old.items():
        if method != RIDGE:
            result["Ridge + " + method] = union(first, ids)
    if not all(
        len(ids) == len(set(ids)) == 10 and set(ids) <= set(q.ids)
        for ids in result.values()
    ):
        raise ValueError("Unexpected parent")
    e = extra_round(d)
    save(e / "picks.json", result, write)
    save(
        e / "round.json",
        {
            "title": f"{TITLE[d]} · Five more measurements",
            "endpoint": END[d],
            "design": "Exploratory after seeing the five-slot results. Add a second list to the first five regression choices. Skip duplicates and fill to ten from the regression list. Same historical outcomes.",
            "source": "research/treatment/feedback/within/COVERAGE.md",
        },
        write,
    )
    save(
        root / "additional.json",
        {k: hash_file(e / k) for k in ("picks.json", "round.json")},
        write,
    )
    print(d, len(result), "lists", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for study in TASKS:
        extend(study, args.write)
