"""Join historical follow-up outcomes after all three lists are committed."""

import argparse
import json
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

# isort: off
from membership import TASKS, directory, panel, place, read, round_dir, save
from choose import CONTROL, EARLY, ELITE, FRESH, NOSTATE, NORMAL, PRIMARY_NAME, tag
from fitness import rewards
from propose import SEEDS


def targets(d):
    a = panel(d)
    t = a.loc[
        a.role.eq("target"), ["id", "study", "inchi", "group", "initial_value"]
    ].set_index("id", verify_integrity=True)
    observed = read(place(d) / "function/measured.csv")
    q = observed.set_index("id", verify_integrity=True).loc[t.index].copy()
    if not q.eligible.all() or not t.inchi.equals(q.inchi):
        raise ValueError("Panel mismatch")
    cols = ["compound", "number", "um", "outcome", "warning"]
    if d == "copd":
        x = observed[observed.um.eq(0.5)].set_index("inchi")
        np.testing.assert_allclose(
            t.initial_value, x.loc[t.inchi, "z"], rtol=0, atol=1e-14
        )
        if not q.um.eq(5.0).all():
            raise ValueError("Wrong anchor")
        cols += ["z"]
    elif d == "osteo":
        np.testing.assert_allclose(t.initial_value, q.mts0, rtol=0, atol=1e-14)
        q["alp"] = pd.to_numeric(q.alp.replace("", np.nan), errors="raise")
        q["day14_unknown"] = q.alp.isna() & q.mts14.ge(0.8)
        q["day14"] = q.alp.ge(1.0) & q.mts14.ge(0.8)
        cols += [
            "alp",
            "mts0",
            "mts14",
            "bound_low",
            "bound_low_both",
            "day14",
            "day14_unknown",
        ]
    elif d == "alz":
        cols += ["neurons", "available", "n_pass", "all_three", "interaction"]
    t = t.join(q[cols], validate="1:1")
    if d == "osteo":
        # The epigenetic panel lacks per-parent concentrations.
        t = t.rename(columns={"um": "prompt_um"})
    t["reward"] = rewards(t)
    return t


def signature(z):
    return Counter(z.loc[z.outcome.eq("pass"), "group"])


def compare(w, v):
    pos = signature(w)
    other = signature(v)
    families = sorted(set(pos) | set(other))
    delta = sum(pos.values()) - sum(other.values())
    deleted = [delta - pos[k] + other[k] for k in families]
    # Exact paired sign randomization in the observed hit families, counting
    # unresolved slots as zero. Descriptive only. No multiplicity adjustment.
    count = Counter({0: 1})
    for k in families:
        difference = pos[k] - other[k]
        nxt = Counter()
        for value, n in count.items():
            nxt[value + difference] += n
            nxt[value - difference] += n
        count = nxt
    symmetric = sum(n for v0, n in count.items() if abs(v0) >= abs(delta)) / sum(
        count.values()
    )
    return {
        "shared": len(w.index.intersection(v.index)),
        "shared_families": len(set(w.group) & set(v.group)),
        "delta": delta,
        "lower_delta": delta - int(v.outcome.eq("unknown").sum()),
        "upper_delta": delta + int(w.outcome.eq("unknown").sum()),
        "min_after_one": min(deleted, default=delta),
        "max_after_one": max(deleted, default=delta),
        "paired_tail": symmetric,
    }


def score(t, picks):
    if EARLY not in picks or not t.index.is_unique:
        raise ValueError("Missing comparator")
    npositive = t.outcome.eq("pass").sum()
    stats = []
    choices = []
    for name, ids in picks.items():
        if len(ids) != 5 or len(set(ids)) != 5 or not set(ids) <= set(t.index):
            raise ValueError("Invalid list")
        q = t.loc[ids].copy()
        choices.append(q.reset_index().assign(method=name, rank=range(1, 6)))
        hit = q.outcome.eq("pass")
        n = int(hit.sum())
        info = {
            "method": name,
            "hits": n,
            "upper": n + int(q.outcome.eq("unknown").sum()),
            "families": q.loc[hit, "group"].nunique(),
            "warning": int(q.warning.sum()),
            "net": q.reward.sum(),
            "shared_with_initial": len(set(ids) & set(picks[EARLY])),
            "success": " | ".join(q.index[hit]),
            "flags": " | ".join(q.index[q.warning]),
            "random_expected": 5 * npositive / len(t),
            "random_tail": hypergeom.sf(n - 1, len(t), npositive, 5),
        }
        for col in (
            "bound_low",
            "bound_low_both",
            "all_three",
            "day14",
            "day14_unknown",
            "neurons",
            "interaction",
        ):
            if col in q:
                info[col] = int(
                    (q[col].eq("pass") if col.startswith("bound_") else q[col]).sum()
                )
        stats.append(info)
    comparisons = [
        dict(first=w, second=v, **compare(t.loc[picks[w]], t.loc[picks[v]]))
        for w, v in combinations(picks, 2)
    ]
    return (
        pd.DataFrame(stats),
        pd.concat(choices, ignore_index=True),
        pd.DataFrame(comparisons),
    )


def rules(a):
    m = a.set_index("method", verify_integrity=True)
    k = PRIMARY_NAME
    r = tag(k, SEEDS[1])
    reference = [EARLY] + [tag(v, SEEDS[1]) for v in (ELITE, FRESH, NORMAL)]
    all_primary = {k, r, NOSTATE, tag(NOSTATE, SEEDS[1])} <= set(m.index)
    first = (
        k in m.index
        and m.loc[k, "hits"] > m.drop(k).upper.max()
        and m.loc[k, "families"] >= 2
        and m.loc[k, "warning"] == 0
    )
    second = r in m.index and m.loc[r, "hits"] > m.loc[reference, "upper"].max()
    state = all_primary and all(
        m.loc[tag(k, s), "hits"] > m.loc[tag(NOSTATE, s), "upper"] for s in SEEDS
    )
    return {
        "primary_available": k in m.index,
        "replication_available": r in m.index,
        "controller_available": CONTROL in m.index,
        "primary_win": bool(first),
        "repeat_win": bool(second),
        "qualify": bool(first and second),
        "credit_generated_states": bool(first and second and state),
    }


def run(d, write):
    e = round_dir(d)
    picks = json.loads((e / "picks.json").read_text())
    t = targets(d)
    stats, choices, pairs = score(t, picks)
    base = directory(d)
    save(base / "measured.csv", t.reset_index(), write)
    save(base / "yield.csv", stats, write)
    save(base / "picks.csv", choices, write)
    save(base / "pairs.csv", pairs, write)
    summary = dict(
        candidates=len(t),
        families=t.group.nunique(),
        pass_count=int(t.outcome.eq("pass").sum()),
        success_families=len(signature(t)),
        warnings=int(t.warning.sum()),
        unknown=int(t.outcome.eq("unknown").sum()),
        **rules(stats),
    )
    save(base / "decision.json", summary, write)
    save(
        e / "outcomes.csv", t.reset_index()[["id", "outcome"]].sort_values("id"), write
    )
    print(d, summary)
    print(
        stats[["method", "hits", "upper", "warning", "families"]].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for d in TASKS:
        run(d, args.write)
