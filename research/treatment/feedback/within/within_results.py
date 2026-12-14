"""Adjudicate locked within-assay choices. Do not select a winner on the test set."""

import argparse
import json

import numpy as np
import pandas as pd

# isort: off
from within_data import K, SEEDS, TASKS, TEST, folder, rounds, read, save, metadata
from within_choose import (
    FIXED,
    SAMPLED,
    CROSS,
    SLOTS,
    EARLY,
    information,
    required,
    tag,
)
from adjudicate_feedback import targets, score, compare


def locked(d):
    root = folder(d)
    lock = json.loads((root / "lock.json").read_text())
    if lock != information(d, required()):
        raise ValueError("Study inputs or decisions changed after nomination")
    picks = json.loads((rounds(d) / "picks.json").read_text())
    if set(picks) != set(read(root / "settings.csv").method):
        raise ValueError("Missing setting")
    return picks, read(root / "nominations.csv.gz")


def all_proposals(t, nominees, picks):
    rows = []
    distributions = []
    for name, g in nominees.groupby("method", sort=False):
        if (
            name not in picks
            or len(g) not in (1, 20, 24)
            or g.chosen.dtype != bool
            or g.chosen.sum() != 1
        ):
            raise ValueError("Invalid population")
        if not np.array_equal(g["index"], np.arange(len(g))):
            raise ValueError("Missing proposal")
        if g.loc[g.chosen, SLOTS].values.tolist() != [picks[name]]:
            raise ValueError("Selected list differs")
        local = []
        for _, item in g.iterrows():
            ids = item[SLOTS].tolist()
            if len(set(ids)) != K or not set(ids) <= set(t.index):
                raise ValueError("Invalid choice")
            x = t.loc[ids]
            a = {
                "method": name,
                "index": int(item["index"]),
                "chosen": bool(item.chosen),
                "hits": int(x.outcome.eq("pass").sum()),
                "warnings": int(x.warning.sum()),
                "unknown": int(x.outcome.eq("unknown").sum()),
                "net": int(x.reward.sum()),
            }
            local.append(a)
        rows.extend(local)
        counts = pd.DataFrame(local)
        chosen = counts[counts.chosen].iloc[0]
        doc = {"method": name, "proposals": len(counts)}
        for col in ("hits", "warnings", "unknown", "net"):
            y = counts[col]
            doc.update(
                {
                    col + "_selected": int(chosen[col]),
                    col + "_mean": y.mean(),
                    col + "_min": int(y.min()),
                    col + "_max": int(y.max()),
                    col + "_higher": int(y.gt(chosen[col]).sum()),
                    col + "_equal": int(y.eq(chosen[col]).sum()),
                }
            )
        distributions.append(doc)
    return pd.DataFrame(rows), pd.DataFrame(distributions)


def decisions(t, picks, stats):
    table = stats.set_index("method", verify_integrity=True)
    controls = [*FIXED, *[tag(key, s) for s in SEEDS for key in SAMPLED]]
    best = int(table.loc[controls, "upper"].max())
    out = {"control_max_possible": best, "controls": controls, "methods": {}}
    for label, other in CROSS.items():
        checks = []
        for seed in SEEDS:
            key = tag(label, seed)
            prior = "Other assays, " + tag(other, seed)
            item = {
                "seed": seed,
                "fit": key in table.index,
                "other_fit": prior in table.index,
                "qualifies": False,
                "beats_other": False,
            }
            if key in table.index:
                a = table.loc[key]
                worst = compare(t.loc[picks[key]], t.loc[picks[EARLY]])["min_after_one"]
                item.update(
                    hits=int(a.hits),
                    max_unknown_hits=int(a.upper),
                    warning=int(a.warning),
                    families=int(a.families),
                    min_advantage_after_one_family=int(worst),
                    qualifies=bool(
                        a.hits > best
                        and a.warning == 0
                        and a.families >= 2
                        and worst > 0
                    ),
                )
                if prior in table.index:
                    item.update(
                        other_upper=int(table.loc[prior, "upper"]),
                        beats_other=bool(a.hits > table.loc[prior, "upper"]),
                    )
            checks.append(item)
        passed = all(r["qualifies"] for r in checks)
        out["methods"][label] = {
            "populations": checks,
            "replicate": passed,
            "matching_helped": passed and all(r["beats_other"] for r in checks),
        }
    return out


def run(d, write):
    picks, nominees = locked(d)
    t = targets(d)
    q = metadata(d)
    r = q[q.split.eq(TEST)].set_index("id", verify_integrity=True)
    if len(t) != len(r) or not t[["group", "inchi"]].equals(
        r.loc[t.index, ["group", "inchi"]]
    ):
        raise ValueError("Historical panel changed")
    stats, choices, pairs = score(t, picks)
    individual, averages = all_proposals(t, nominees, picks)
    decision = decisions(t, picks, stats)
    for filename, a in [
        ("yield.csv", stats),
        ("picks.csv", choices),
        ("pairs.csv", pairs),
        ("proposals.csv.gz", individual),
        ("distributions.csv", averages),
        ("decision.json", decision),
    ]:
        save(folder(d) / filename, a, write)
    save(
        rounds(d) / "outcomes.csv",
        t.reset_index()[["id", "outcome"]].sort_values("id"),
        write,
    )
    print(
        d,
        stats[["method", "hits", "warning", "upper", "families"]].to_string(
            index=False
        ),
        flush=True,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    for d in TASKS:
        run(d, args.write)
