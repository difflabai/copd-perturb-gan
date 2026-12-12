"""Score previously frozen dose selections against Table S2, without refitting."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from metrics import correlation, holm_pair, intervals, swaps, uniforms
from prior import checked_sheet
from rank import HERE, KNOWN, METHODS, PRIMARY, RULES, K


def outcomes(path):
    frame = checked_sheet(path, "ENZO").dropna(how="all")
    entries = pd.read_csv(HERE / "registry.csv")
    assert len(frame) == 318 and frame.entry.nunique() == 159
    assert set(frame.entry) == set(entries.entry) and set(frame.um) == {0.5, 5.0}
    assert frame.donor.nunique() == 1 and not frame.duplicated(["entry", "um"]).any()
    frame = frame.merge(entries, on="entry", validate="many_to_one")
    frame["z"] = pd.to_numeric(frame.z, errors="raise")
    frame["hit"] = frame.z.gt(1.96).where(frame.z.notna())
    frame["suppressed"] = frame.z.lt(-1.96).where(frame.z.notna())
    result = frame[frame.status.eq("eligible")][
        ["name", "um", "z", "hit", "suppressed"]
    ].sort_values(["name", "um"])
    assert len(result) == 230 and not result.duplicated(["name", "um"]).any()
    coverage = frame.groupby(["status", "um"], as_index=False).agg(
        n=("entry", "size"),
        observed=("z", "count"),
        hits=("hit", "sum"),
        suppressed=("suppressed", "sum"),
    )
    return result, coverage


def attach(rankings, actual):
    scored = rankings.merge(actual, on=["name", "um"], validate="many_to_one")
    other = actual.rename(
        columns={
            "um": "other_um",
            "z": "other_z",
            "hit": "other_hit",
            "suppressed": "other_suppressed",
        }
    )
    other["um"] = np.where(other.other_um.eq(0.5), 5.0, 0.5)
    scored = scored.merge(other, on=["name", "um"], validate="many_to_one")
    assert len(scored) == len(rankings) and scored.other_um.ne(scored.um).all()
    return scored


def comparisons(top):
    rows = []
    for ref in PRIMARY[:2]:
        data = []
        baseline = top[top.rule.eq(ref)]
        for method in METHODS:
            picks = top[top.rule.eq(method)]
            valid = picks.z.notna().all() and baseline.z.notna().all()
            result = {"method": method, "comparator": ref, "complete": valid}
            if valid:
                result.update(swaps(picks, baseline))
                result.update(intervals(picks, baseline))
                result["extra_suppressed"] = (
                    picks.suppressed.sum() - baseline.suppressed.sum()
                )
            data.append(result)
        if all(r["complete"] for r in data[:2]):
            for row, p in zip(
                data[:2], holm_pair([v["p"] for v in data[:2]]), strict=True
            ):
                row["p_holm"] = p
                row["pass_vs_comparator"] = (
                    row["extra_hits"] >= 1
                    and row["extra_suppressed"] <= 0
                    and p <= 0.05
                )
        rows.extend(data)
    return pd.DataFrame(rows)


def summary(top, observed):
    low = observed[observed.um.eq(0.5)].set_index("name").sort_index()
    high = observed[observed.um.eq(5)].set_index("name").sort_index()
    assert low.index.equals(high.index)
    rows = []
    for rule in RULES:
        frame = top[top.rule.eq(rule)]
        assert len(frame) == K and frame.name.nunique() == K
        hits = int(frame.hit.sum())
        n_low = int(frame.um.eq(0.5).sum())
        r = {
            "rule": rule,
            "n": len(frame),
            "observed": frame.z.count(),
            "hits": hits,
            "suppressed": int(frame.suppressed.sum()),
            "low_choices": n_low,
            "other_observed": frame.other_z.count(),
            "other_hits": int(frame.other_hit.sum()),
            "other_suppressed": int(frame.other_suppressed.sum()),
            "better_z": int(frame.z.gt(frame.other_z).sum()),
            "ties_at_cut": int(frame.loc[frame["rank"].eq(K), "tied_at_score"].iloc[0]),
        }
        if observed.z.notna().all():
            mass = uniforms(low.hit, high.hit, n_low)
            r.update(
                {
                    "expected": np.arange(len(mass)) @ mass,
                    "p_at_least": mass[hits:].sum(),
                }
            )
            r.update({f"prob_{i}": v for i, v in enumerate(mass)})
        rows.append(r)
    return pd.DataFrame(rows)


def correlations(scores):
    rows = []
    draws = np.random.default_rng(861).integers(
        0, scores.name.nunique(), size=(2000, scores.name.nunique())
    )
    for dose, g in scores.groupby("um"):
        z = g.sort_values("name")
        for method in RULES:
            rows.append(
                {
                    "rule": method,
                    "um": dose,
                    **correlation(z[method].to_numpy(), z.z.to_numpy(), draws),
                }
            )
    return pd.DataFrame(rows)


def tables(path):
    ranking = pd.read_csv(HERE / "ranking.csv")
    selected = pd.read_csv(HERE / "picks.csv")
    pd.testing.assert_frame_equal(
        ranking[ranking.selected].reset_index(drop=True), selected
    )
    assert ranking.selected.eq(ranking["rank"].le(K)).all()
    actual, coverage = outcomes(path)
    scored = attach(ranking, actual)
    full = pd.read_csv(HERE / "scores.csv").merge(
        actual, on=["name", "um"], validate="one_to_one"
    )
    assert len(full) == 230
    out = {
        "coverage": coverage,
        "complete": full,
        "choices": scored[scored.selected].copy(),
        "results": scored,
    }
    detail = {"paired": [], "performance": [], "correlations": []}
    for flag, block in scored.groupby("omit_known"):
        panel = full[~full.name.isin(KNOWN)] if flag else full
        top = block[block.selected]
        assert panel.name.nunique() == (111 if flag else 115) and set(
            block.name
        ) == set(panel.name)
        detail["paired"].append(comparisons(top).assign(omit_known=flag))
        detail["performance"].append(summary(top, panel).assign(omit_known=flag))
        detail["correlations"].append(correlations(panel).assign(omit_known=flag))
    for key, frames in detail.items():
        out[key] = pd.concat(frames, ignore_index=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for name, data in tables(args.source).items():
        path = HERE / (name + ".csv")
        text = data.to_csv(index=False, float_format="%.12g")
        if args.write:
            path.write_text(text)
        elif path.read_text() != text:
            raise ValueError("Failed to reproduce " + name)
        print(name, len(data))
