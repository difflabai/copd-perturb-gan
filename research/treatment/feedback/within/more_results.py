"""Join the separate recorded ten-compound lists to the already known results."""

import argparse
import json

import pandas as pd

# isort: off
from within_data import folder, rounds, TASKS, read, save
from within_choose import hash_file, RIDGE, EARLY
from more_slots import extra_round
from adjudicate_feedback import compare, signature


def evaluate(t, sets):
    if not t.index.is_unique or len(t) < 10:
        raise ValueError("Wrong target pool")
    records = []
    for name, ids in sets.items():
        if len(ids) != 10 or len(set(ids)) != 10 or not set(ids) <= set(t.index):
            raise ValueError("Invalid list")
        if name not in (RIDGE, EARLY) and ids[:5] != sets[RIDGE][:5]:
            raise ValueError("Changed anchor")
        for n in range(5, 11):
            q = t.loc[ids[:n]]
            r = t.loc[sets[RIDGE][:n]]
            s = t.loc[sets[EARLY][:n]]
            extra = q.iloc[5:]
            row = {
                "method": name,
                "n": n,
                "hits": q.outcome.eq("pass").sum(),
                "upper": q.outcome.ne("fail").sum(),
                "warnings": q.warning.sum(),
                "families": len(signature(q)),
                "later_hits": extra.outcome.eq("pass").sum(),
                "later_warnings": extra.warning.sum(),
                "new_hit_families": len(
                    signature(q).keys() - signature(q.iloc[:5]).keys()
                ),
                "min_delta_ridge": compare(q, r)["min_after_one"],
                "min_delta_early": compare(q, s)["min_after_one"],
                "shared_ridge": len(set(q.index) & set(r.index)),
                "shared_early": len(set(q.index) & set(s.index)),
            }
            if "bound_low_both" in q:
                row["low_hits"] = q.bound_low_both.eq("pass").sum()
            if "all_three" in q:
                row["all_three"] = q.all_three.sum()
            records.append(row)
    return pd.DataFrame(records)


def run(d, write):
    e = extra_round(d)
    root = folder(d)
    if json.loads((root / "additional.json").read_text()) != {
        k: hash_file(e / k) for k in ("picks.json", "round.json")
    }:
        raise ValueError("Nominations changed")
    sets = json.loads((e / "picks.json").read_text())
    obs = read(rounds(d) / "outcomes.csv").sort_values("id")
    t = read(root.parent / "measured.csv").set_index("id", verify_integrity=True)
    if not obs.set_index("id").outcome.equals(t.outcome.sort_index()):
        raise ValueError("Outcome mismatch")
    x = evaluate(t, sets)
    save(e / "outcomes.csv", obs, write)
    save(root / "coverage.csv", x, write)
    print(
        d,
        x[x.n.eq(10)][["method", "hits", "families", "warnings"]].to_string(
            index=False
        ),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for k in TASKS:
        run(k, args.write)
