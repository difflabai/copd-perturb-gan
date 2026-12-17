"""Report both donors, ranking uncertainty, and gaps in later measurements."""

import argparse
import json
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from pairs import LARGER, RETEST
from rankings import BASE, DONORS, LEVEL, OBS, PLUS, PRIME, SEED, TOP
from source import HERE, ROOT, ROUND, emit, entries, read, stamp

sys.path.insert(0, str(ROOT / "wider_tests"))
import evaluate as shared


def labels(old=False):
    m = (
        read("../wider_tests/compounds.csv")[["key", "code"]].rename(
            columns={"code": "entry"}
        )
        if old
        else read("identity.csv")
        .query("used")[["key", "name"]]
        .rename(columns={"name": "entry"})
    )
    if not m.key.is_unique or not m.entry.is_unique:
        raise ValueError("Repeated label")
    t = m.merge(entries()[["entry", *DONORS]], on="entry", validate="1:1")
    z = read("../growth/observed.csv", na_values=[""])
    t = t.merge(z[["entry", RETEST, LARGER]], on="entry", how="left", validate="1:1")
    for k in [RETEST, LARGER]:
        t[k] = t[k].map({True: 1.0, False: 0.0, "True": 1.0, "False": 0.0})
    t["both"] = t[DONORS].min(axis=1).gt(LEVEL)
    if len(t) != (691 if old else 913) or t.both.sum() != (8 if old else 9):
        raise ValueError("Changed drugs")
    return t


def metrics(t, endpoint):
    y = t[endpoint].to_numpy(dtype=float)
    if not np.isfinite(y).all():
        raise ValueError("Missing primary")
    return (
        (y * (y.cumsum() / np.arange(1, len(y) + 1))).sum() / y.sum()
        if y.sum() > 0
        else np.nan
    )


def outcome_range(q, col):
    return int(q[col].sum()), int(q[col].isna().sum())


def grouped(g, first):
    if not g.key.is_unique or not np.array_equal(g["rank"], np.arange(1, len(g) + 1)):
        raise ValueError("Unbalanced outcomes")
    other = DONORS[1 - DONORS.index(first)]
    t = g.copy()
    t["next"] = t[other].gt(LEVEL)
    t["low"] = t[other].lt(-LEVEL)
    n = len(t)
    n_pos = int(t.both.sum())
    out = {
        "n": n,
        "families": t.family.nunique(),
        "hits_total": n_pos,
        "second_total": int(t.next.sum()),
        "low_total": int(t.low.sum()),
        "ap": metrics(t, "both"),
        "ap_second": metrics(t, "next"),
    }
    for k in [5, 10]:
        a = t.head(k)
        h = int(a.both.sum())
        fresh, unknown = outcome_range(a, RETEST)
        larger, missing = outcome_range(a, LARGER)
        out.update(
            {
                f"hits{k}": h,
                f"second{k}": int(a.next.sum()),
                f"flags{k}": int(a.low.sum()),
                f"fresh{k}": fresh,
                f"fresh_missed{k}": len(a) - unknown - fresh,
                f"fresh_unknown{k}": unknown,
                f"larger{k}": larger,
                f"size_unknown{k}": missing,
                f"chance{k}": float(hypergeom.sf(h - 1, n, n_pos, k)),
            }
        )
    bottom = t.sort_values(["score", "key"], ascending=[True, True]).head(5)
    out["warnings5"] = int(bottom.low.sum())
    out["warnings_chance"] = float(
        hypergeom.sf(out["warnings5"] - 1, n, int(t.low.sum()), 5)
    )
    repeated = t[t[RETEST].notna()]
    item = {}
    if len(repeated) >= 5:
        top = repeated.head(5)
        later = int(top[RETEST].sum())
        item = {
            "n": len(repeated),
            "fresh_total": int(repeated[RETEST].sum()),
            "fresh5": later,
            "larger5": int(top[LARGER].sum()),
            "missing5": int(top[LARGER].isna().sum()),
            "chance": float(
                hypergeom.sf(later - 1, len(repeated), int(repeated[RETEST].sum()), 5)
            ),
            "choices": " | ".join(top.entry),
            "positives": " | ".join(top.loc[top[RETEST].eq(1), "entry"]),
        }
    return out, item, t


def intervals(items, table, endpoint, draws=10000):
    ranked = {k: a.assign(slot=a[endpoint].astype(int)) for k, a in items.items()}
    terms = sorted(set(items) - {BASE})
    if BASE not in items or len(terms) < 2:
        raise ValueError("Missing baseline")
    with patch.multiple(
        shared, PRIME=BASE, COMPS=terms[:-1], MAIN=terms[-1], SEED=SEED
    ):
        values = shared.paired(ranked, table, draws=draws)
    rows = []
    for d in values:
        k = d["reference"]
        rows.append(
            {
                "endpoint": endpoint,
                "rule": k,
                "ap_gain": metrics(items[k], endpoint) - metrics(items[BASE], endpoint),
                "low": -d["high"],
                "high": -d["low"],
                "draws": d["draws"],
            }
        )
    return rows


def candidate_decision(scores, interval):
    a = scores[scores.pool.eq("near") & scores.fraction.eq(1)].pivot(
        index="rule", columns="first", values="hits5"
    )
    b = interval[interval.endpoint == "both"].pivot(
        index="rule", columns="first", values="low"
    )
    if a[DONORS].isna().any().any() or b[DONORS].isna().any().any():
        raise ValueError("Incomplete intervals")
    good = a[DONORS].gt(a.loc[BASE, DONORS], axis=1).all(axis=1)
    accepted = (
        good
        & b[DONORS].gt(0).all(axis=1).reindex(a.index, fill_value=False)
        & a.index.str.startswith(PLUS)
    )
    return sorted(a.index[accepted])


def run(check=False):
    frozen = json.loads((HERE / "frozen.json").read_text())
    if any(stamp(HERE / k) != v for k, v in frozen.items()):
        raise ValueError("Stale ranking")
    z = read("rankings.csv.gz")
    current = labels()
    old = labels(True)
    study = []
    fresh = []
    gains = []
    share = []
    slots = []
    rows = []
    selected = []
    main = {}
    for (first, pool, frac), u in z.groupby(["first", "pool", "fraction"], sort=True):
        data = u.merge(
            old if pool.startswith("prior") else current,
            on="key",
            how="left",
            validate="m:1",
        )
        if data.entry.isna().any():
            raise ValueError("Label lost")
        base = {"first": first, "pool": pool, "fraction": frac}
        broad = pool == "near" and frac == 1
        book = {}
        for k, g in data.groupby("rule", sort=True):
            a, m, t = grouped(g.sort_values("rank"), first)
            if len(g) != u.key.nunique():
                raise ValueError("Coverage differs")
            study.append(dict(**base, rule=k, **a))
            if m and frac == 1:
                fresh.append(dict(**base, rule=k, **m))
            if broad:
                book[k] = t
        if broad:
            slots.append(data[data["rank"].le(10)])
            share.append(shared.overlap(data).assign(first=first))
            for endpoint in ["both", "next"]:
                gains += [
                    dict(first=first, **d) for d in intervals(book, data, endpoint)
                ]
            if first == DONORS[0]:
                main = book
                rows = book[BASE][["id", "both"]].copy()
                rows["outcome"] = rows.both.map({True: "pass", False: "fail"})
                rows = rows[["id", "outcome"]].sort_values("id")
            for k, t in book.items():
                selected.append(t[t[RETEST].notna()].copy())
    table = pd.DataFrame(study)
    pairs = pd.DataFrame(gains)
    passes = candidate_decision(table, pairs)
    first = table[
        table.pool.eq("near") & table.fraction.eq(1) & table["first"].eq(DONORS[0])
    ]
    choices = {k: t.id.head(5).tolist() for k, t in main.items()}
    if choices != json.loads((ROUND / "picks.json").read_text()) or len(rows) != 817:
        raise ValueError("Round drift")
    emit("results.csv", table, check)
    emit("later.csv", pd.DataFrame(fresh), check)
    emit("intervals.csv", pairs, check)
    emit("overlap.csv", pd.concat(share, ignore_index=True), check)
    emit("slots.csv", pd.concat(slots, ignore_index=True), check)
    emit("repurchased.csv", pd.concat(selected, ignore_index=True), check)
    emit(ROUND / "outcomes.csv", rows, check)
    emit(
        "decision.json",
        {
            "eligible": passes,
            "paired": int(rows.outcome.eq("pass").sum()),
            "n": len(rows),
            "known_history": True,
        },
        check,
    )
    print(
        first.set_index("rule")
        .loc[
            [BASE, PRIME, OBS, TOP],
            ["hits5", "hits10", "fresh5", "fresh_unknown5", "ap"],
        ]
        .round(3)
        .to_string()
    )
    print("eligible", passes)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
