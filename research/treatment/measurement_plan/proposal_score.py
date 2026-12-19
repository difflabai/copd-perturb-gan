"""Score previously sealed proposals. Keep the same assay, panels and family draws."""

import argparse
import json
from unittest.mock import patch

import numpy as np
import pandas as pd

import family_check as fc
import head_check as hc
from common import HERE, PINS, fingerprint, load, publish, same
from gemma_rank import BASE
from proposal_freeze import CONTROLS, REF, model
from proposal_model import ARMS, RELEASE, ROOT, SEEDS, WHEEL

REFERENCES = [*BASE, "CellGemma only"]
PRIMARY = "v21-linear"
FULL = "complete"
FOLDS = tuple(fc.SPLITS)
HEAD = "head"
FAMILY = "family"
ID = ["study", "test", "rule", "group", "weight", "scope"]
COUNTS = ["comparisons", "families", "only_hits"]
VALUES = ["accuracy", "lo", "hi", "draws"]
LABELS = {
    model(arm, seed): model("ParticleGAN" if arm == REF else arm, seed)
    for arm in (REF, "Uniform", "Gaussian")
    for seed in SEEDS
}
LABELS.update({m: m for m in REFERENCES})


def locked(path=ROOT):
    record = json.loads((path / "lock.json").read_text())
    if (record["release"], record["wheel"]) != (RELEASE, WHEEL):
        raise ValueError("Unexpected version")
    required = [
        path / name
        for name in [
            "draws.json.gz",
            "completion.csv",
            "selected.csv",
            "diagnostics.csv",
            "positive.csv",
        ]
    ]
    required += [
        path / d / name
        for d in PINS
        for name in ["pairs.csv", "families.csv", "questions.csv"]
    ]
    got = record["hashes"]
    if not all(str(p.relative_to(HERE.parent)) in got for p in required):
        raise ValueError("Incomplete archive")
    for rel, expected in got.items():
        p = HERE.parent / rel
        if not p.resolve().is_relative_to(HERE.parent) or fingerprint(p) != expected:
            raise ValueError("Changed " + rel)
    return [*ARMS] + ([record["small"]] if record["small"] else [])


def prior(path):
    # Receipts for the original measurements. No new selection or model fitting here.
    rows = {
        key.removeprefix("./"): h
        for line in (HERE / "SHA256SUMS").read_text().splitlines()
        for h, key in [line.split("  ", 1)]
    }
    if fingerprint(path) != rows[str(path.relative_to(HERE))]:
        raise ValueError("Changed measurements")
    return load(path)


def clean(a, b, cols):
    if not a[cols].equals(b[cols]) or a.duplicated(cols).any():
        raise ValueError("Panel or amounts changed")


def active_groups(d, task, arms, completion, proposals):
    """Group methods by actual successful folds. Never fill in a failed fit."""
    folds = (-1,) if task == HEAD else FOLDS
    splits = {i: ("full" if i == -1 else f"fold_{i}") for i in folds}
    valid = completion[completion.study.eq(d) & completion.split.isin(splits.values())]
    by_fold = valid.set_index(["split", "arm", "seed"]).status
    if not by_fold.index.is_unique or len(by_fold) != len(folds) * len(arms) * len(
        SEEDS
    ):
        raise ValueError("Unexpected number of runs")
    groups = {}
    for arm in [*arms, *CONTROLS]:
        for seed in SEEDS:
            name = model(arm, seed)
            mask = tuple(
                i
                for i in folds
                if arm in CONTROLS or by_fold[splits[i], arm, seed] == "completed"
            )
            if not mask:
                if name in proposals and proposals[name].notna().any():
                    raise ValueError("Forecast after failure")
                continue
            expected = (
                np.ones(len(proposals), bool)
                if task == HEAD
                else proposals.fold.isin(mask).to_numpy()
            )
            if (
                name not in proposals
                or not np.array_equal(proposals[name].notna().to_numpy(), expected)
                or not np.isfinite(proposals.loc[expected, name]).all()
            ):
                raise ValueError("Prediction count disagrees with fit status")
            groups.setdefault(mask, []).append(name)
    core = [*REFERENCES, *groups.pop(folds, [])]
    if not set(LABELS) <= set(core) or not all(
        model(c, s) in core for c in CONTROLS for s in SEEDS
    ):
        raise ValueError("Missing essential controls")
    yield FULL, folds, core
    for mask, only in sorted(groups.items()):
        yield "folds " + " ".join(map(str, mask)), mask, [*core, *only]


def held_credit(measured, proposal, names):
    actual = measured.minimum_order.to_numpy()
    if not set(actual) <= {-1, 0, 1} or not np.isfinite(proposal[names]).all().all():
        raise ValueError("Missing scores")
    credit = 0.5 + 0.5 * actual[:, None] * np.sign(proposal[names].to_numpy())
    credit[actual == 0] = np.nan
    return pd.DataFrame(credit, columns=names)


def eligible(v, reference, baseline):
    diff = v - reference
    ci = hc.limits(diff[1:])
    return dict(
        gain=diff[0],
        **ci,
        passes=bool(ci["lo"] > 0 and (diff[0] >= 0.05 if baseline else diff[0] > 0)),
    )


def collect(tables, meta, old, values, names, sole, target, arms):
    if len(values) != 1 + hc.N_BOOT or hc.N_BOOT != fc.N_BOOT:
        raise ValueError("Unequal uncertainty budget")
    change = dict(zip(names, values.T, strict=True))
    if len(change) != len(names):
        raise ValueError("Duplicate method")
    for name, v in change.items():
        s = sole[name].mean() if len(sole) else np.nan
        row = dict(
            **meta, method=name, accuracy=v[0], **hc.limits(v[1:]), only_hit_accuracy=s
        )
        if meta["scope"] == FULL and name in LABELS:
            column = old.loc[old.method.eq(LABELS[name]), VALUES]
            if len(column) != 1:
                raise ValueError("Missing comparator")
            same(column.iloc[0].to_numpy(), [row[k] for k in VALUES])
        tables["scores"].append(row)
    for arm in arms:
        if not any(model(arm, s) in change and model(arm, s) in target for s in SEEDS):
            continue
        for seed in SEEDS:
            name = model(arm, seed)
            if name not in change:
                continue
            for ref in [
                "chance",
                *REFERENCES,
                *(model(c, seed) for c in [REF, *CONTROLS] if c != arm),
            ]:
                b = 0.5 if ref == "chance" else change[ref]
                tables["contrasts"].append(
                    {
                        **meta,
                        "arm": arm,
                        "seed": seed,
                        "reference": ref,
                        **eligible(change[name], b, ref in BASE),
                    }
                )


def head(d, arms, completion, tables):
    f = hc.OUT / d
    old = prior(f / "scores.csv")
    measured = prior(f / "pairs.csv")
    original = hc.frozen(d)
    pred = load(ROOT / d / "pairs.csv")
    fields = list(load(f / "design.csv"))
    clean(measured, original, fields)
    clean(measured, pred, fields)
    index, draw = hc.sample([*measured.family_a, *measured.family_b])
    for scope, _, names in active_groups(d, HEAD, arms, completion, pred):
        extra = names[len(REFERENCES) :]
        score = held_credit(measured, pred, extra)
        a = measured.drop(columns=[m for m in hc.METHODS if m not in REFERENCES]).join(
            score
        )
        for k in LABELS:
            same(a[k], measured[LABELS[k]])
        with patch.object(hc, "METHODS", names):
            for rule, x in a.groupby("rule"):
                for group, t in hc.subsets(x).items():
                    valid = t[t.minimum_order.ne(0)]
                    for weight, n_pairs, v in hc.evaluate(valid, index, draw):
                        meta = {
                            "study": d,
                            "test": HEAD,
                            "rule": rule,
                            "group": group,
                            "weight": weight,
                            "scope": scope,
                            "primary": rule == hc.PRIMARY
                            and weight == "drugs"
                            and group == "all",
                            "comparisons": len(valid),
                            "families": hc.counts(valid)["families"],
                            "only_hits": int(valid.sole_hit.sum()),
                            "family_pairs": n_pairs,
                            "drugs": hc.counts(valid)["drugs"],
                        }
                        sub = old[
                            old.rule.eq(rule)
                            & old.group.eq(group)
                            & old.weight.eq(weight)
                        ]
                        collect(
                            tables,
                            meta,
                            sub,
                            v,
                            names,
                            valid[valid.sole_hit],
                            names,
                            arms,
                        )


def family(d, arms, completion, tables):
    f = fc.OUT / d
    old = prior(f / "scores.csv")
    measured = prior(f / "observed.csv")
    original = load(f / "predictions.csv")
    questions = prior(f / "questions.csv")
    pred = load(ROOT / d / "families.csv")
    clean(measured, original, fc.FIELDS)
    clean(measured, pred, fc.FIELDS)
    same(measured[REFERENCES], original[REFERENCES])
    ids, draw = fc.draws(measured)
    index = pd.Index(ids)
    full = []
    for scope, mask, names in active_groups(d, FAMILY, arms, completion, pred):
        if scope == FULL:
            full = names
        extra = names[len(REFERENCES) :]
        table = measured.drop(
            columns=[m for m in fc.MODELS if m not in REFERENCES]
        ).join(pred[extra])
        table = table[table.fold.isin(mask)]
        if not np.isfinite(table[names]).all().all():
            raise ValueError("Incomplete fold")
        with patch.object(fc, "MODELS", names):
            pairs = fc.matched_pairs(table)
            if scope == FULL:
                ref = prior(f / "pairs.csv")
                clean(pairs, ref, ["panel", "fold", "first", "second"])
                for k in LABELS:
                    same(pairs[k], ref[LABELS[k]])
            panels = {k: fc.accuracy(g, index, draw) for k, g in pairs.groupby("panel")}
            sub = questions[questions.panel.notna()]
            for (group, opened), q in sub.groupby(fc.RULE, sort=True):
                counts = q.groupby("panel").size()
                use = pairs[pairs.panel.isin(counts.index) & pairs.order.ne(0)]
                only = use[use.sole_hit]
                mode = "open" if opened else "previous miss"
                eligible_names = (
                    names if scope == FULL else [m for m in names if m not in full]
                )
                for fold, g in use.groupby("fold"):
                    for m in names:
                        tables["by_fold"].append(
                            {
                                "study": d,
                                "scope": scope,
                                "rule": group,
                                "group": mode,
                                "fold": fold,
                                "method": m,
                                "comparisons": len(g),
                                "accuracy": g[m].mean(),
                                "only_hits": int(g.sole_hit.sum()),
                                "only_hit_accuracy": g.loc[g.sole_hit, m].mean(),
                            }
                        )
                for weight, w in [
                    ("question", counts.to_numpy()),
                    ("panel", np.ones(len(counts))),
                ]:
                    empty = np.full((1 + len(draw), len(names)), np.nan)
                    scores = fc.weighted(
                        [panels.get(k, empty) for k in counts.index], w
                    )
                    a = old[
                        old.group.eq(group)
                        & old.direct_open.eq(opened)
                        & old.weight.eq(weight)
                    ]
                    meta = {
                        "study": d,
                        "test": FAMILY,
                        "rule": group,
                        "group": mode,
                        "weight": weight,
                        "scope": scope,
                        "primary": group == fc.EXACT
                        and bool(opened)
                        and weight == "question",
                        "comparisons": len(use),
                        "families": len(set(use.family_a) | set(use.family_b)),
                        "only_hits": len(only),
                        "questions": len(q),
                        "panels": len(counts),
                        "drugs": len(set(use["first"]) | set(use["second"])),
                    }
                    collect(tables, meta, a, scores, names, only, eligible_names, arms)


def decide(comparison, completion, arms):
    """No selection by the winning seed or rescue from incomplete comparisons."""
    results = []
    for key, a in comparison[comparison.scope.eq(FULL)].groupby(ID):
        meta = dict(zip(ID, key, strict=True))
        is_head = meta["test"] == HEAD
        done = completion[
            completion.study.eq(meta["study"])
            & (completion.split.eq("full") == is_head)
        ]
        for arm in arms:
            t = a[a.arm.eq(arm)]
            need = {
                s: {
                    "chance",
                    *BASE,
                    *(model(c, s) for c in (REF, *CONTROLS) if c != arm),
                }
                for s in SEEDS
            }
            ok = done[done.arm.eq(arm) & done.status.eq("completed")]
            complete = len(ok) == len(SEEDS) * (1 if is_head else len(FOLDS)) and all(
                need[s] <= set(t.loc[t.seed.eq(s), "reference"]) for s in SEEDS
            )
            enough = a.families.iloc[0] >= 30
            mandatory = t[t.reference.isin(["chance", *BASE])]
            passed = complete and enough and bool(mandatory.passes.all())
            credit = passed and bool(t[t.reference.ne("CellGemma only")].passes.all())
            results.append(
                {
                    **meta,
                    "arm": arm,
                    "primary": bool(a.primary.iloc[0]),
                    "fits": len(ok),
                    "complete": complete,
                    "enough": bool(enough),
                    "ordering": passed,
                    "generator": credit,
                }
            )
    return pd.DataFrame(results)


def open_lists(d, arms, completion, tables):
    """Count overlap only. Open questions do not have a reference answer."""
    from gemma_rank import order

    data = load(ROOT / d / "questions.csv").sort_values("key", ignore_index=True)
    old = load(HERE / "extension" / d / "ranks.csv")
    old = old[old.training.eq("matched") & old.comparison.eq("unresolved")].sort_values(
        "key", ignore_index=True
    )
    notes = prior(fc.OUT / d / "questions.csv").sort_values("key", ignore_index=True)
    clean(data, old, ["key", "name", "family", "low", "high"])
    clean(data, notes, ["key", "family", "low", "high"])
    _, _, names = next(active_groups(d, HEAD, arms, completion, data))
    pred = order(data.join(old[REFERENCES]), names)
    for name, orig in LABELS.items():
        if not pred["Rank " + name].equals(old["Rank " + orig]):
            raise ValueError("Old list changed")
    for name in names:
        keep = pred["Rank " + name].le(10)
        for ref in [
            *REFERENCES,
            *(
                model(k, s)
                for k in [*arms, *CONTROLS]
                for s in SEEDS
                if model(k, s) in names
            ),
        ]:
            if ref == name:
                continue
            other = pred["Rank " + ref].le(10)
            tables["overlap"].append(
                {
                    "study": d,
                    "method": name,
                    "reference": ref,
                    "pool": len(pred),
                    "shared": int((keep & other).sum()),
                    "flagged": int(notes.loc[keep, "warning"].sum()),
                    "open": int(notes.loc[keep, "direct_open"].sum()),
                    "both_open": int(notes.loc[keep & other, "direct_open"].sum()),
                    "under_peak": int(notes.loc[keep, "under_peak"].sum()),
                }
            )


def summarize_runs(comp, diag):
    a = diag[diag.step.isin([0, 1200])].copy()
    a["panel"] = np.where(a.split.eq("full"), "head", "family")
    a["relative_spread"] = a.spread / a.example_spread
    values = [
        "row_lists",
        "drug_lists",
        "spread",
        "raw_spread",
        "relative_spread",
        "outside",
        "energy",
        "center_error",
        "best_fold3",
        "best_fold4",
    ]
    groups = ["panel", "arm"]
    b = a.groupby(groups)[values].mean()
    b["finished"] = a.groupby(groups).size()
    b["planned"] = np.where(
        b.index.get_level_values(0) == "head",
        len(PINS) * len(SEEDS),
        len(PINS) * len(SEEDS) * len(FOLDS),
    )
    if (b.finished > b.planned).any() or b.finished.sum() != len(
        comp[comp.status.eq("completed")]
    ) + len(CONTROLS) * len(PINS) * len(SEEDS) * (1 + len(FOLDS)):
        raise ValueError("Inconsistent diagnostic denominators")
    return b.reset_index()


def compare(arms, completion):
    tables = {k: [] for k in ["scores", "contrasts", "by_fold", "overlap"]}
    for d in PINS:
        head(d, arms, completion, tables)
        family(d, arms, completion, tables)
        open_lists(d, arms, completion, tables)
    results = {k: pd.DataFrame(v) for k, v in tables.items()}
    results["decision"] = decide(results["contrasts"], completion, arms)
    return results


def run(check):
    arms = locked()
    completion = load(ROOT / "completion.csv")
    results = compare(arms, completion)
    results["diversity"] = summarize_runs(completion, load(ROOT / "diagnostics.csv"))
    for key, value in results.items():
        publish(ROOT / (key + ".csv"), value, check)
    a = results["decision"]
    print(
        a[a.primary][
            ["study", "test", "arm", "complete", "enough", "ordering", "generator"]
        ].to_string(index=False)
    )
    print(
        results["diversity"][
            ["panel", "arm", "drug_lists", "relative_spread", "finished", "planned"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
