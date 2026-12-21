"""Grade airway matches against the exact same people and drug panels as before."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_decode as dec
    from inhaler_decode import HERE, SEEDS, STATES, P, old, publish, stamp
    from inhaler_infer import read
require_local(dec, old, old.c, old.u)
MAIN = "generated.decoded"
COMPS = ["direct.decoded", "projected.decoded", "generated.early", "generated.short"]
SAMPLES = ("original", "swap", "nine")
PANELS = ("all", "small", "without_VIM")
CHECKS = [
    "decoded",
    "short",
    "early",
    "signs",
    "consistent",
    "blank1",
    "blank2",
    "no_blank",
    "centered",
    *["omit_" + str(s) for s in SEEDS],
]
FILES = [
    P / n
    for n in [
        "summary.csv",
        "ranks.csv.gz",
        "differences.csv",
        "terms.csv",
        "studies.csv",
    ]
]
INPUTS = [
    dec.RECORD,
    HERE / "inhaler_evaluate.py",
    HERE / "inhaler_robustness.py",
    HERE / "inhaler_analysis.py",
    HERE / "inhaler_profiles.py",
    HERE / "inhaler_compare.py",
    old.OUT / "decision.json",
    old.OUT / "summary.csv",
    old.OUT / "ranks.csv",
    old.P / "coverage.csv",
]


def inputs():
    panel, old_vectors = old.predictions()
    first, v, more, w, tissue = dec.frozen()
    if (
        not panel.equals(read(old.OUT / "panel.csv").astype({"um": float}))
        or list(panel.key[:9]) != more[2:]
    ):
        raise ValueError("Roster changed")
    previous = np.array([s for s in panel.key if s not in dec.ADD])
    if set(previous) != set(first[2:]) or list(tissue.gene) != list(
        old_vectors["generated"].columns
    ):
        raise ValueError("Mismatched predictions")
    return panel, old_vectors, first, v, more, w, tissue


def assemble(ordered, state, which, old_vectors, keys, initial, extra, later):
    if which == "early":
        return old_vectors[state].to_numpy(float)
    if which not in CHECKS:
        raise ValueError("Unregistered check")
    mode = which if which in dec.VIEWS else "decoded"
    blank = which if which in dec.CENTERS else "both"
    omit = int(which[5:]) if which.startswith("omit_") else None
    a = dec.contrast(initial[state][mode], blank, omit)
    b = dec.contrast(later[state][mode], blank, omit)
    order, kind = ordered
    return dec.merged(keys, a, extra, b, order, swap=kind != "original")


def genes(available, data):
    cov = read(old.P / "coverage.csv")
    a = pd.Index(cov.loc[cov.panel.eq("all"), "gene"])
    b = pd.Index(cov.loc[cov.panel.eq("small"), "gene"])
    if (
        not available.is_unique
        or len(a) != 9912
        or len(b) != 727
        or not a.is_unique
        or not b.is_unique
        or not b.isin(a).all()
        or not a.isin(available).all()
        or "VIM" not in a
        or "VIM" in b
    ):
        raise ValueError("Different genes")
    if set(data) != set(old.COUNTS) or any(
        not a.isin(x.columns).all() for x, _, _ in data.values()
    ):
        raise ValueError("Different people")
    return {"all": a, "small": b, "without_VIM": a[a != "VIM"]}


def margin(x, z, design, i):
    point, boot, _ = old.c.align(x, old.a.unit(z), *design)

    def gap(s):
        return s[..., i] - np.delete(s, i, axis=-1).max(axis=-1)

    return float(gap(point)), gap(boot)


def difference(main, other):
    go, a = main
    ref, b = other
    if a.shape != b.shape or a.shape != (old.c.N,) or not np.isfinite([a, b]).all():
        raise ValueError("Unpaired resamples")
    lo, hi = old.c.intervals(a - b)
    return {"margin": go, "comparator": ref, "gain": go - ref, "low": lo, "high": hi}


def verify_original(summary, ranks):
    for current, file, on, numbers in [
        (
            summary,
            "summary.csv",
            [],
            [
                "cosine",
                "low",
                "high",
                "rank",
                "margin",
                "margin_low",
                "margin_high",
                "top_rate",
                "omit_people_top",
                "omit_genes_top",
            ],
        ),
        (ranks, "ranks.csv", ["drug"], ["cosine", "low", "high", "rank"]),
    ]:
        old_scores = read(old.OUT / file)
        idx = ["study", "panel", "state", "n", *on]
        q = old_scores[
            (old_scores.block == "common")
            & ~old_scores.adjusted
            & old_scores.state.isin(STATES)
        ].set_index(idx, verify_integrity=True)
        t = current[
            current.recipe.eq("early")
            & current["sample"].isin(["original", "nine"])
            & current.panel.ne("without_VIM")
        ].set_index(idx, verify_integrity=True)
        if not q.index.sort_values().equals(t.index.sort_values()):
            raise ValueError("Different studies")
        np.testing.assert_allclose(
            t.loc[q.index, numbers], q[numbers], atol=2e-11, rtol=0
        )


def decisions(t, q):
    ref = t.set_index("method", verify_integrity=True).loc[MAIN]
    y = q.set_index("versus", verify_integrity=True)
    if (
        not set(COMPS) <= set(y.index)
        or not np.isfinite(y.loc[COMPS].low.to_numpy()).all()
    ):
        raise ValueError("No matched alternative")
    return bool(ref.passed), bool(y.loc[COMPS].low.min() > 0)


def grade(summary, changes):
    result = []
    for study, b in summary.groupby("study"):
        score = {}
        q = changes[changes.study.eq(study)]

        def checks(sample, panel, b=b):
            return (b["sample"] == sample) & (b.panel == panel)

        for tag in PANELS:
            present = b[checks("original", tag)]
            paired = q[(q["sample"] == "original") & q.panel.eq(tag)]
            stable, better = decisions(present, paired)
            score[tag] = stable
            score[tag + "_gain"] = better
            for col, sample, method in [
                ("swap", "swap", MAIN),
                ("consistent", "original", "generated.consistent"),
            ]:
                x = b[checks(sample, tag) & b.method.eq(method)]
                if len(x) != 1:
                    raise ValueError("Missing control")
                score[tag + "_" + col] = bool(x.passed.iloc[0])
        result.append(dict(study=study, **score, passed=all(score.values())))
    return pd.DataFrame(result)


def evaluate(raw, data):
    panel, old_vectors, first, v, more, w, tissue = raw
    ref = pd.Index(tissue.gene)
    panels = genes(ref, data)
    summary = []
    ranks = []
    changes = []
    terms = []
    for sample in SAMPLES:
        names = panel.iloc[:9] if sample == "nine" else panel
        methods = {}
        for state in STATES:
            for rule in CHECKS:
                allx = assemble(
                    (list(panel.key), sample),
                    state,
                    rule,
                    old_vectors,
                    first,
                    v,
                    more,
                    w,
                )
                z = allx[: len(names)].copy()
                if rule == "centered":
                    z -= z.mean(0)
                if (
                    z.shape != (len(names), len(ref))
                    or np.min(np.linalg.norm(z, axis=1)) < 1e-12
                ):
                    raise ValueError("Missing prediction")
                methods[state + "." + rule] = z
        for tag, g in panels.items():
            idx = ref.get_indexer(g)
            if (idx < 0).any():
                raise ValueError("Missing gene")
            for study, (frame, weights, key) in data.items():
                meta = {"study": study, "sample": sample, "n": len(names), "panel": tag}
                x = frame[g].to_numpy()
                i = list(names.key).index(key)
                margins = {}
                for method, item in methods.items():
                    state, recipe = method.split(".")
                    y = item[:, idx]
                    stats, all_scores = old.identity(x, y, weights, i, names)
                    m = margin(x, y, weights, i)
                    if abs(stats["margin"] - m[0]) > 1e-11:
                        raise ValueError("Rank discrepancy")
                    margins[method] = m
                    fields = dict(**meta, state=state, recipe=recipe, method=method)
                    summary.append(dict(**fields, **stats))
                    ranks.append(all_scores.assign(**fields))
                    if (
                        recipe in ("decoded", "early", "short", "consistent")
                        and tag == "all"
                    ):
                        answer, rows = old.explain(
                            study, state, tag, g, weights[0] @ x, y, list(names.name), i
                        )
                        vim = rows.loc[rows.gene.eq("VIM")].iloc[0]
                        terms.append(
                            dict(
                                **answer,
                                method=method,
                                sample=sample,
                                vim_share=vim.absolute_share,
                                vim_rank=vim["rank"],
                                vim_position=vim.contribution_rank,
                            )
                        )
                for method, pair in margins.items():
                    if method != MAIN:
                        changes.append(
                            dict(
                                **meta, versus=method, **difference(margins[MAIN], pair)
                            )
                        )
        print(sample, len(summary), flush=True)
    merged = pd.DataFrame(summary)
    details = pd.concat(ranks, ignore_index=True)
    paired = pd.DataFrame(changes)
    verify_original(merged, details)
    return [merged, details, paired, pd.DataFrame(terms), grade(merged, paired)]


def metadata():
    return {str(f.relative_to(HERE)): stamp(f) for f in [*INPUTS, *FILES]}


def run(folder, control, check):
    raw = inputs()
    if folder and control:
        tables = evaluate(raw, old.contrasts(folder, control))
        for name, t in zip(FILES, tables, strict=True):
            publish(name, t, check)
        publish(P / "comparison.json", metadata(), check)
    elif not check or folder or control:
        raise ValueError("Provide both study paths or --check")
    if json.loads((P / "comparison.json").read_bytes()) != metadata():
        raise ValueError("Results changed")
    t, all_scores, changes, _, summary = [read(file) for file in FILES]
    verify_original(t, all_scores)
    pd.testing.assert_frame_equal(grade(t, changes), summary)
    print(
        t[(t["sample"] == "original") & (t.method == MAIN)][
            ["study", "panel", "rank", "first", "margin", "top_rate", "passed"]
        ].to_string(index=False)
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("control", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
