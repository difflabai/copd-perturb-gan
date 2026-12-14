"""Score two fixed submicromolar windows across the registered parent panel."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from stress import cultures, masks
from curves import flanks
from curve_input import SERIES, panel, raw_curve
from airway_input import HERE, CORE, save
from evaluate import locked, d
from tissue import ACTIVE
from patient import groups
from background import STUDIES
from paired_stats import unit
import dose
# isort: on

ANCHORS = (0.0390625, 0.15625)


def growth(root, q, write):
    dose.verify(root, False)
    old = dose.PRISM
    try:
        dose.PRISM = ANCHORS
        links, rows = dose.prism(root, q[["key", "inchikey"]])
    finally:
        dose.PRISM = old
    g = pd.DataFrame(rows)
    save(HERE / "window_links.csv", links, write)
    g = g[g.screen.eq("PRISM secondary")].copy()
    if g.duplicated(["key", "anchor"]).any() or not g.identity.eq("full").all():
        raise ValueError("Growth duplication")
    prev = pd.read_csv(HERE / "curve_growth.csv", float_precision="round_trip")
    prev = prev[prev.anchor.isin(ANCHORS) & prev.screen.eq("PRISM secondary")]
    test = g.merge(prev, on=["anchor", "key"], validate="1:1")
    if len(test) != len(prev):
        raise ValueError("Previous growth lost")
    for col in ["A549", "panel"]:
        np.testing.assert_allclose(
            test[col + "_x"], test[col + "_y"], rtol=1e-10, atol=1e-12, equal_nan=True
        )
    save(HERE / "window_growth.csv", g, write)
    return g


def smoking(data, genes):
    direct = pd.read_csv(CORE / "direction.csv", keep_default_na=False, na_values=[""])
    land = direct.gene[direct.direct.notna()]
    results = []
    for study, exposure, pos, neg in groups(data):
        if study not in STUDIES:
            continue
        use = pd.Index(land).intersection(pos.columns)
        idx = genes.get_indexer(use)
        if len(idx) < 500 or idx.min() < 0:
            raise ValueError("Limited overlap")
        results.append(
            (
                study + "_" + exposure,
                idx,
                unit((pos[use].mean() - neg[use].mean()).values),
            )
        )
    if len(results) != 4:
        raise ValueError("Strata")
    return results


def responses(m, x, data):
    rows = []
    for (k, level), t in m.groupby(["key", "window"]):
        arr = x.loc[t.sig_id].to_numpy()
        for name, v in zip([*t.sig_id, "mean"], [*arr, arr.mean(0)], strict=True):
            rows.append((k, level, name, v))
    who = pd.DataFrame([r[:3] for r in rows], columns=["key", "window", "run"])
    signals = np.asarray([r[3] for r in rows])
    cols = []
    for name, idx, vec in smoking(data, x.columns):
        who[name] = unit(signals[:, idx]) @ vec
        cols.append(name)
    who["minimum"] = who[cols].min(1)
    shifts, genes = cultures(data, x.columns)
    idx = x.columns.get_indexer(genes)
    for label, mask in masks(genes).items():
        align = unit(signals[:, idx[mask]]) @ unit(shifts[ACTIVE][:, mask]).T
        who[label] = align.mean(1)
        who[label + "_n"] = (align > 0).sum(1)
    if not np.isfinite(who.iloc[:, 3:].values).all():
        raise ValueError("Unresolved run")
    return who


def decide(b, growth_status):
    """Treat unmeasured separately unless an observation already rules it out."""
    base = b.minimum.gt(0) & b["all"].gt(0)
    stricter = base & b["drop ten"].gt(0) & b["drop ten_n"].ge(7)
    out = {}
    levels = set(b.window)
    for label, passed in [("original", base), ("strict", stricter)]:
        if not passed.all() or growth_status == "fail":
            result = "fail"
        elif growth_status == "unknown" or levels != {"low", "high"}:
            result = "unknown"
        else:
            result = "pass"
        out[label] = result
    return out


def counts(t, reg):
    out = []
    for name, keys in [("All", list(t.index)), *reg.items()]:
        for pool, use in [
            ("registered", keys),
            ("outside eight", [k for k in keys if k not in SERIES]),
        ]:
            z = t.loc[use]
            for which in ["original", "strict"]:
                passed = z[which].eq("pass")
                failed = z[which].eq("fail")
                out.append(
                    {
                        "method": name,
                        "pool": pool,
                        "rule": which,
                        "slots": len(z),
                        "two": z.windows.eq(2).sum(),
                        "growth_complete": z.growth_complete.sum(),
                        "complete": (z.growth_complete & z.windows.eq(2)).sum(),
                        "hits": passed.sum(),
                        "failed": failed.sum(),
                        "unknown": (~passed & ~failed).sum(),
                        "upper": (~failed).sum(),
                        "hit_keys": " ".join(z.index[passed]),
                    }
                )
    return pd.DataFrame(out)


def run(data, write):
    reg, labels, _, _ = locked()
    q = panel()
    m, x = raw_curve(q, False, False, "windows")
    if not m.key.isin(labels.index).all():
        raise ValueError("Membership")
    m["window"] = np.where(m.pert_dose.between(0.04, 0.042), "low", "high")
    if not m.pert_dose.between(0.120, 0.125).eq(m.window == "high").all():
        raise ValueError("Dose group")
    g = growth(data / "independent", q, write)
    who = responses(m, x, data)
    save(HERE / "window_responses.csv", who, write)
    active = pd.read_csv(HERE / "curves.csv", float_precision="round_trip")
    shared = active[
        active.pert_dose.between(0.04, 0.042) | active.pert_dose.between(0.120, 0.125)
    ]
    again = shared.merge(
        who[who.run.ne("mean")],
        left_on=["key", "sig_id"],
        right_on=["key", "run"],
        validate="1:1",
    )
    if len(again) != len(shared):
        raise ValueError("Missing overlap")
    for k, c in [("minimum", "weakest"), ("all", "under_il13")]:
        np.testing.assert_allclose(again[k], again[c], atol=1e-12)
    out = []
    for k, r in labels.iterrows():
        b = who[who.key == k]
        gd = g[g.key == k]
        cover = flanks(gd, 0.1)
        complete = len(gd) == 2 and gd[["A549", "panel"]].notna().all().all()
        out.append(
            dict(
                key=k,
                name=r["name"],
                initial_eight=k in SERIES,
                windows=b.window.nunique(),
                growth_complete=bool(complete),
                **cover,
                **decide(b, cover["growth_check"]),
            )
        )
    t = pd.DataFrame(out).set_index("key", verify_integrity=True)
    result = counts(t, reg)
    save(HERE / "window_decisions.csv", t.reset_index(), write)
    save(HERE / "window_results.csv", result, write)
    print(
        result[result.method.isin(["All", d.PRIMARY, d.AVERAGE, d.MAIN])].to_string(
            index=False
        )
    )
    print(t[t.original == "pass"][["name", "original", "strict"]].to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.root, args.write)
