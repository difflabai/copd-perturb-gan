"""Summarize the already committed ten-compound regression diagnostics."""

import argparse
import json

import pandas as pd

# isort: off
from within_data import TASKS, read, save, folder, rounds
from within_choose import EARLY, hash_file
from refit_lists import REDUCTIONS, SIZES, here
from adjudicate_feedback import compare, signature


def evaluate(t, lists):
    wanted = {name + " / " + suffix for name in SIZES for suffix in REDUCTIONS.values()}
    if set(lists) != {EARLY} | wanted or not t.index.is_unique:
        raise ValueError("Unexpected comparison set")
    for keys in lists.values():
        if len(keys) != 10 or len(set(keys)) != 10 or not set(keys) <= set(t.index):
            raise ValueError("Invalid list")
    output = []
    for name, ids in lists.items():
        group = SIZES[0] if name == EARLY else name.partition(" / ")[0]
        for n in (5, 10):
            q = t.loc[ids[:n]]
            row = {
                "method": name,
                "n": n,
                "hits": q.outcome.eq("pass").sum(),
                "upper": q.outcome.ne("fail").sum(),
                "warnings": q.warning.sum(),
                "families": len(signature(q)),
            }
            for tag, baseline in [
                ("original", "Ridge / all forecasts"),
                ("matched_full", group + " / all forecasts"),
                ("simple", group + " / no neural forecasts"),
                ("early", EARLY),
            ]:
                b = t.loc[lists[baseline][:n]]
                comp = compare(q, b)
                row[tag + "_shared"] = comp["shared"]
                row[tag + "_min_after_one"] = comp["min_after_one"]
                row[tag + "_tail"] = comp["paired_tail"]
                if tag == "simple":
                    row["passes"] = bool(
                        n == 10
                        and name != EARLY
                        and comp["lower_delta"] >= 1
                        and comp["min_after_one"] > 0
                        and row["families"] >= 2
                        and row["warnings"] <= b.warning.sum()
                    )
            if "bound_low_both" in q:
                row["low_hits"] = q.bound_low_both.eq("pass").sum()
            if "all_three" in q:
                row["all_three"] = q.all_three.sum()
            output.append(row)
    return pd.DataFrame(output)


def run(d, write):
    dst, root = here(d), folder(d)
    expected = json.loads((root / "refits.json").read_text())
    if expected != {
        p.name: hash_file(p)
        for p in (
            dst / "picks.json",
            dst / "round.json",
            root / "refits.csv",
            root / "INPUTS.md",
        )
    }:
        raise ValueError("Selections, weights or design have changed")
    obs = read(rounds(d) / "outcomes.csv").sort_values("id")
    t = read(root.parent / "measured.csv").set_index("id", verify_integrity=True)
    if not obs.set_index("id").outcome.equals(t.outcome.sort_index()):
        raise ValueError("Outcome mismatch")
    result = evaluate(t, json.loads((dst / "picks.json").read_text()))
    save(dst / "outcomes.csv", obs, write)
    save(root / "refit_results.csv", result, write)
    print(
        d,
        result[result.n.eq(10)][
            ["method", "hits", "upper", "warnings", "families", "passes"]
        ].to_string(index=False),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for study in TASKS:
        run(study, args.write)
