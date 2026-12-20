"""Evaluate paired exclusions using the corrected reference and family bootstrap."""

import argparse

import numpy as np
import pandas as pd

import response_eval as ev
import vote_fit as v
from vote_fit import MAIN, ROOT, ROUND, f, m, mix, s

SEEDS = [v.BOTH + " / " + k for k in mix.SEEDS]
ABLATIONS = [k + " / " + mix.PG for k in (v.NOGEN, v.NOCELL)]
COMPARE = [
    m.DIRECT[0],
    m.DIRECT[2],
    *m.RNA,
    m.CHEM,
    m.LAB,
    m.COMBO,
    f.MAIN,
    "Equal votes",
    *[
        v.BOTH + " / " + k
        for k in (mix.BASE, mix.ELITE, mix.FORCED, mix.RANDOM, mix.LOCAL)
    ],
    *[k + " / " + mix.PG for k in (v.SINGLE, v.SIGNED, v.ORIGINAL)],
]


def gates(out):
    r = out.set_index("rule", verify_integrity=True)
    p = r.loc[MAIN]
    seed_ok = bool(r.loc[SEEDS, "ordering"].gt(0.5).all())
    basic = bool(p.pass_basic and seed_ok)
    checks = []
    for name in [*COMPARE, *ABLATIONS]:
        gains = r.loc[SEEDS, "ordering"] - r.at[name, "ordering"]
        advantage = bool(
            r.at[name, "gain_low"] > 0
            and r.at[name, "gain_hits"] >= 2
            and (gains > 0).all()
        )
        checks.append(
            {
                "rule": name,
                "gain": r.at[name, "gain"],
                "gain_low": r.at[name, "gain_low"],
                "gain_high": r.at[name, "gain_high"],
                "gain_hits": r.at[name, "gain_hits"],
                "seed_22": gains.iloc[0],
                "seed_251": gains.iloc[1],
                "advantage": advantage,
            }
        )
    audit = pd.DataFrame(checks)
    added = bool(basic and audit[audit.rule.isin(COMPARE)].advantage.all())
    return audit, {
        "seeds_above_chance": seed_ok,
        "useful": basic,
        "beat_controls": added,
        "contexts": bool(added and audit[audit.rule.isin(ABLATIONS)].advantage.all()),
    }


def run(check):
    t, z, board = v.frozen()
    reference = s.table(f.pred.OUT / "checks.csv").set_index(
        "id", verify_integrity=True
    )
    scores = []
    series = []
    for (state, fraction), part in z.groupby(["state", "fraction"]):
        q = part.dropna(axis=1, how="all").reset_index(drop=True)
        if q.isna().any().any():
            raise ValueError("Missing rules")
        order = pd.Index(t.key).get_indexer(q.key)
        if min(order) < 0 or not q.key.is_unique or len(order) != len(t):
            raise ValueError("Lost conditions")
        target = reference.loc[q.key].reset_index(drop=True)
        target["reading"] = f.target(t, order, state)
        if state == "mean":
            np.testing.assert_array_equal(target.direct_both, target.reading.gt(0))
        out, by = ev.score(q, target, primary=MAIN)
        if not {MAIN, f.MAIN, *m.RNA, m.CHEM} <= set(out.rule):
            raise ValueError("Missing required rule")
        base = s.table(f.ROOT / "evaluation.csv")
        b = base[(base.state == state) & (base.fraction == fraction)].set_index("rule")
        for col in ("ordering", "hits", "expected", "within", "stable"):
            same = [f.MAIN, *m.RNA, m.CHEM, *m.DIRECT, m.COMBO, m.LAB]
            np.testing.assert_allclose(
                out.set_index("rule").loc[same, col],
                b.loc[same, col],
                atol=1e-13,
                rtol=0,
            )
        scores.append(out.assign(state=state, fraction=fraction))
        series.append(by.assign(state=state, fraction=fraction))
    totals = pd.concat(scores, ignore_index=True)
    table = totals[totals.state.eq("mean") & totals.fraction.eq(1)]
    audit, decision = gates(table)
    picks = board[board.state.eq("mean") & board.fraction.eq(1)].merge(
        reference, on="id", validate="m:1"
    )
    counts = picks.groupby("rule").direct_both.sum().sort_index()
    np.testing.assert_array_equal(counts, table.set_index("rule").hits.sort_index())
    labels = pd.DataFrame(
        {
            "id": t.key,
            "outcome": np.where(reference.loc[t.key, "direct_both"], "pass", "fail"),
        }
    )
    for path, entry in [
        (ROOT / "scores_by_series.csv", pd.concat(series, ignore_index=True)),
        (ROOT / "evaluation.csv", totals),
        (ROOT / "contrasts.csv", audit),
        (ROOT / "decision.json", decision),
        (ROOT / "selected.csv.gz", picks),
        (ROUND / "outcomes.csv", labels),
    ]:
        s.save(path, entry, check)
    print(decision, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
