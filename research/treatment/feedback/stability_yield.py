"""Compare both committed choices, preserving the original controller settings."""

import argparse
import json

import pandas as pd

# isort: off
from membership import TASKS, directory, read, round_dir, save
from choose import CONTROL, tag
from propose import SEEDS


def resolve(data, ids):
    if len(ids) != 5 or len(set(ids)) != 5:
        raise ValueError("Invalid policy")
    q = data.loc[ids]
    hit = q.outcome.eq("pass")
    return {
        "hits": int(hit.sum()),
        "families": q.loc[hit, "group"].nunique(),
        "warnings": int(q.warning.sum()),
        "unknown": int(q.outcome.eq("unknown").sum()),
        "net": int(q.reward.sum()),
    }


def review(d, write):
    w = directory(d)
    a = read(w / "measured.csv").set_index("id", verify_integrity=True)
    stats = read(w / "yield.csv").set_index("method", verify_integrity=True)
    lock = json.loads((round_dir(d) / "picks.json").read_text())
    rows = []
    for seed in SEEDS:
        original = tag(CONTROL, seed)
        ref = stats.loc[original]
        raw = json.loads((w / f"standalone/picks-{seed}.json").read_text())
        left, right = (raw[k]["ids"] for k in ("registered", "standalone"))
        if left != lock[original]:
            raise ValueError("Registered choices changed")
        u, v = resolve(a, left), resolve(a, right)
        if (
            any(
                u[k] != ref[m]
                for k, m in (
                    ("warnings", "warning"),
                    ("hits", "hits"),
                    ("net", "net"),
                    ("families", "families"),
                )
            )
            or u["unknown"] != ref.upper - ref.hits
        ):
            raise ValueError("Primary yield mismatch")
        rows.append(
            dict(
                study=d,
                population=seed,
                shared=len(set(left) & set(right)),
                **{"registered_" + k: z for k, z in u.items()},
                **{"standalone_" + k: z for k, z in v.items()},
            )
        )
    out = pd.DataFrame(rows)
    save(w / "standalone/yield.csv", out, write)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    print(
        pd.concat([review(d, args.write) for d in TASKS], ignore_index=True).to_string(
            index=False
        )
    )
