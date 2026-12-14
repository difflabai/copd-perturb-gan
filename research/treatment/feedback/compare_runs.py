"""Audit one standalone rerun per example population, with no target observations."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from membership import TASKS, directory, round_dir, save
from choose import CONTROL, tag
from controller import retrieve
from fitness import compare, held, initial, sources
from propose import DRAW, SEEDS, check
from standalone import fingerprint


def audit(d, seed, root, write):
    work = directory(d) / "standalone"
    path = work / f"reference-{seed}.json"
    groups = sources(d, "full")
    start, ix, *_ = initial(groups["initial"], seed)
    elite = start[ix]
    v = retrieve(d, seed, elite)
    if root is not None:
        e = np.array(json.loads((root / f"{d}-{seed}.json").read_text()))
        np.testing.assert_array_equal(e, elite)
        a = check(
            np.load(root / f"standalone-{d}-{seed}.npy", allow_pickle=False), DRAW
        )
        doc = {
            "target": d,
            "population": seed,
            "examples_sha256": fingerprint(e),
            "examples": e.tolist(),
            "draws_sha256": fingerprint(a),
            "draws": a.tolist(),
        }
        save(path, doc, write)
    data = json.loads(path.read_text())
    np.testing.assert_array_equal(elite, data["examples"])
    w = check(data["draws"], DRAW)
    if (
        data["examples_sha256"] != fingerprint(elite)
        or data["draws_sha256"] != fingerprint(w)
        or (data["target"], data["population"]) != (d, seed)
    ):
        raise ValueError("Independent hash")
    target = held(d)

    def choose(vals):
        candidates, order, sets = compare(groups["selection"], vals)
        win = order[0]
        best = candidates[win]
        return {
            "index": win,
            "sets": sets,
            "net": best["net"],
            "hits": best["hits"],
            "ids": target.ids[target.order(vals[win])].tolist(),
        }

    left = choose(v)
    right = choose(w)
    old = json.loads((round_dir(d) / "picks.json").read_text())[tag(CONTROL, seed)]
    if left["ids"] != old or target.y is not None:
        raise ValueError("Primary changed")
    save(work / f"picks-{seed}.json", {"registered": left, "standalone": right}, write)
    return {
        "study": d,
        "population": seed,
        "equal": np.array_equal(v, w),
        "same_vectors": int((v == w).all(1).sum()),
        "max_difference": abs(v - w).max(),
        "settings_hash": fingerprint(v),
        "reference_hash": fingerprint(w),
        "primary_sets": left["sets"],
        "reference_sets": right["sets"],
        "primary_net": left["net"],
        "reference_net": right["net"],
        "shared": len(set(old) & set(right["ids"])),
        "same_order": old == right["ids"],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--raw", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for d in TASKS:
        result = pd.DataFrame([audit(d, s, args.raw, args.write) for s in SEEDS])
        save(directory(d) / "standalone/stability.csv", result, args.write)
        print(
            result[
                [
                    "study",
                    "population",
                    "equal",
                    "max_difference",
                    "shared",
                    "same_order",
                ]
            ].to_string(index=False)
        )
