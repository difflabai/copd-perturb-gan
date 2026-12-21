"""Try to recognize which steroid people received from their measured airway response."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_rank as rank
    import inhaler_text_eval as count
    import inhaler_text_infer as text
with local_imports():
    import inhaler_robustness as prior
    from inhaler_bone_rank import HERE, panel, publish, read, stamp
    from inhaler_robustness import a, c, p, u
require_local(rank, text, count, prior, p, c, a, u, panel)
BD, FF, FP = panel.BD, panel.FF, panel.FP
DRUGS = [BD, FF, FP]
STUDIES = {
    "DISARM": (16, 20, BD),
    "fluticasone_6mo": (37, 16, FP),
    "fluticasone_30mo": (17, 15, FP),
    "Healthy": (11, 11, BD),
}
PRIMARY = list(STUDIES)[:2]
P = HERE / "inhaler_identity"
PLAN = HERE / "INHALER_IDENTITY_PLAN.md"
INFO = P / "receipt.json"
FILES = ["similarity", "match", "paired", "versions", "joint", "omissions"]
PANELS = {"all": 9912, "small": 727}


def trials(folder, control):
    trial, treat, former, _, acute = u.inputs(folder, control)
    w = c.effects(len(treat), c.pattern(former, treat))
    n = len(acute)
    draws = (
        np.full(n, 1 / n),
        c.weights(n, np.random.default_rng(c.SEED)),
        (1 - np.eye(n)) / (n - 1),
    )
    out = {"DISARM": (trial["original"], w), "Healthy": (acute, draws)}
    actual = read(p.ts.OTHER / "changes.csv.gz")
    for k, series, drug, _, _, y, flags, _ in p.ts.studies.datasets(control):
        if k not in STUDIES:
            continue
        if (
            (int(flags.sum()), int((~flags).sum())) != STUDIES[k][:2]
            or series != "GSE36221"
            or drug != panel.IDS[FP]
        ):
            raise ValueError("Check active steroid and people")
        z = prior.trial_draws(flags)
        p.ts.verify_effect(y, z[0], actual[actual.key == k])
        out[k] = (y, z)
    if set(out) != set(STUDIES):
        raise ValueError("Missing study")
    for k, (y, z) in out.items():
        n, m, _ = STUDIES[k]
        expected = n if k == "Healthy" else n + m
        if (
            len(y) != expected
            or not y.columns.is_unique
            or tuple(w.shape for w in z)
            != ((expected,), (c.N, expected), (expected, expected))
        ):
            raise ValueError("Unexpected donors or weights")
    return out


def predictions():
    keys, t, raw = rank.inf.frozen()
    genes = pd.Index(t.gene)
    fixed = panel.frozen()
    if keys != ["blank", *fixed.key] or not genes.is_unique:
        raise ValueError("Mismatched genes or predictions")
    learned = {
        k: pd.DataFrame(
            rank.r.by_position(v)["balanced"], index=fixed.key, columns=genes
        )
        for k, v in raw.items()
    }
    old = read(u.P / "drugs.csv.gz")
    for k, table in learned.items():
        previous = old[(old.key == BD) & (old.state == k)]
        np.testing.assert_array_equal(
            table.loc[BD, genes], previous[genes].to_numpy().ravel()
        )
    spelled = text.checked()
    with np.load(text.P / "lung.npz", allow_pickle=False) as z:
        v = pd.DataFrame(
            rank.r.by_position(z["vectors"].astype(float))["balanced"],
            index=spelled.key,
            columns=genes,
        )
    same = spelled[spelled.version == 0].key
    np.testing.assert_array_equal(v.loc[same], learned["generated"].loc[same])
    return learned, fixed, v, spelled


def scenario(table, meta, form, genes):
    out = []
    for drug in DRUGS:
        group = meta[meta.molecule == drug]
        selected = (
            group[group.form.isin(["22R", "22S"])]
            if drug == BD and form == "equal"
            else group[group.form == (form if drug == BD else "main")]
        )
        if not len(selected) or set(selected.groupby("form").size()) != (
            {7} if len(meta) == 35 else {1}
        ):
            raise ValueError("Incomplete structure set")
        out.append(table.loc[selected.key, genes].to_numpy().mean(axis=0))
    return np.stack(out)


def settings(inputs, genes):
    learned, fixed, alt, spelled = inputs
    for k, table in learned.items():
        for nm, label, form in itertools.product(
            [1000, 1], ["named", "neutral"], count.SCENARIOS
        ):
            meta = fixed[(fixed.nm == nm) & (fixed.label == label)]
            h = {"tissue": k, "nm": nm, "label": label, "form": form, "strings": 1}
            yield h, scenario(table, meta, form, genes)
    for form in count.SCENARIOS:
        h = {
            "tissue": "generated",
            "nm": 1000,
            "label": "named",
            "form": form,
            "strings": 7,
        }
        yield h, scenario(alt, spelled, form, genes)


def fit(study, x, draws, v, genes):
    target = STUDIES[study][2]
    j = DRUGS.index(target)
    rival = DRUGS.index(FP if target == BD else BD)
    b, boot, leave = c.align(x, a.unit(v), *draws)
    removed = prior.remove(draws[0] @ x, v).T
    mask = np.arange(3) != j

    def gap(arr):
        return arr[..., j] - np.max(arr[..., mask], axis=-1)

    diff = gap(boot)
    margin = gap(b)
    person = gap(leave)
    gene = gap(removed)
    i = np.argmin(gene)
    l, h = c.intervals(diff)
    order = np.lexsort((np.asarray([panel.IDS[k] for k in DRUGS]), -b))
    pair = boot[:, j] - boot[:, rival]
    pl, ph = c.intervals(pair)
    record = {
        "target": target,
        "choice": DRUGS[order[0]],
        "score": b[j],
        "rank": int(np.flatnonzero(order == j).item() + 1),
        "margin": margin,
        "low": l,
        "high": h,
        "draws": len(diff),
        "win_rate": (diff > 0).mean(),
        "people": len(person),
        "person_wins": (person > 0).sum(),
        "worst_person": person.min(),
        "genes": len(gene),
        "gene_wins": (gene > 0).sum(),
        "worst_gene": gene[i],
        "removed": genes[i],
        "beats_other_given_drug": b[j] > b[rival],
        "paired_margin": b[j] - b[rival],
        "paired_low": pl,
        "paired_high": ph,
        "passed": b[j] > 0
        and margin > 0
        and (diff > 0).mean() >= 0.8
        and person.min() > 0
        and gene[i] > 0,
    }
    lo, hi = c.intervals(boot)
    values = [
        {
            "drug": k,
            "name": panel.IDS[k],
            "cosine": b[r],
            "low": lo[r],
            "high": hi[r],
            "actual": j == r,
        }
        for r, k in enumerate(DRUGS)
    ]
    return record, values, gene


def joint(t):
    keys = ["panel", "tissue", "label", "nm", "form", "strings"]
    selected = t[t.study.isin(PRIMARY)]
    out = []
    for key, g in selected.groupby(keys, sort=False):
        if set(g.study) != set(PRIMARY) or len(g) != 2:
            raise ValueError("Repeated or missing independent trial")
        out.append(
            dict(zip(keys, key, strict=True))
            | {
                "places": int(g.margin.gt(0).sum()),
                "both_correct": g.margin.gt(0).all(),
                "pair_correct": g.beats_other_given_drug.all(),
                "both_positive": g.score.gt(0).all(),
                "passed": g.passed.all(),
                "smallest_margin": g.margin.min(),
                "min_pair": g.paired_margin.min(),
            }
        )
    return pd.DataFrame(out)


def versions(data, v, spelled, genes, name):
    # Use the same representation for the same molecule across all trials.
    detail = []
    rows = []
    sims = {}
    for study, (y, draws) in data.items():
        mean = draws[0] @ y[genes].to_numpy()
        scores = a.unit(v[genes]) @ a.unit(mean)
        current = spelled[["key", "molecule", "version", "form"]].copy()
        current["cosine"] = scores
        current["study"] = study
        current["panel"] = name
        detail.append(current)
        sims[study] = current.set_index(
            ["molecule", "form", "version"], verify_integrity=True
        ).cosine
    for form, forms in count.SCENARIOS.items():
        which = [(BD, r) for r in forms] + [(FF, "main"), (FP, "main")]
        combinations = np.array(list(itertools.product(range(7), repeat=len(which))))
        # Equal weighting for both specified forms must precede cosine normalization.
        active = None
        if form == "equal":
            parts = []
            for r in forms:
                z = spelled[spelled.form == r].sort_values("version")
                parts.append(v.loc[z.key, genes].to_numpy())
            active = a.unit((parts[0][:, None, :] + parts[1][None, :, :]) / 2)
        all_scores = []
        for study in PRIMARY:
            s = sims[study]
            others = [
                np.array([s.at[(k, r, j)] for j in range(7)])[combinations[:, i]]
                for i, (k, r) in enumerate(which)
            ]
            if active is not None:
                y, draws = data[study]
                z = active @ a.unit(draws[0] @ y[genes].to_numpy())
                others = [z[combinations[:, 0], combinations[:, 1]], *others[-2:]]
            all_scores.append(np.column_stack(others))
        b, f = all_scores
        top_b = b[:, 0] > np.max(b[:, 1:], axis=1)
        top_f = f[:, 2] > np.max(f[:, :2], axis=1)
        both = (b[:, 0] > b[:, 2]) & (f[:, 2] > f[:, 0])
        if not np.isfinite([b, f]).all():
            raise ValueError("Incomplete scores")
        rows.append(
            {
                "panel": name,
                "form": form,
                "combinations": len(both),
                "matched_DISARM": top_b.sum(),
                "matched_GLUCOLD": top_f.sum(),
                "pair_matched": both.sum(),
                "both_first": (top_b & top_f).sum(),
                "both_positive_first": (
                    top_b & top_f & (b[:, 0] > 0) & (f[:, 2] > 0)
                ).sum(),
            }
        )
    return pd.concat(detail, ignore_index=True), pd.DataFrame(rows)


def receipt():
    paths = [
        PLAN,
        HERE / "inhaler_identity.py",
        HERE / "inhaler_compare.py",
        HERE / "inhaler_analysis.py",
        HERE / "inhaler_robustness.py",
        count.SUMMARY,
        rank.LOCK,
        u.P / "coverage.csv",
        u.P / "ranks.csv",
        p.ts.OTHER / "changes.csv.gz",
        p.ts.OTHER / "trial_effects.csv.gz",
        *[P / (k + ".csv") for k in FILES],
    ]
    return {str(q.relative_to(HERE.parent)): stamp(q) for q in paths}


def run(folder, control, check):
    if folder is None or control is None:
        if not check or folder or control or receipt() != json.loads(INFO.read_bytes()):
            raise ValueError("Check archived measurements or provide both folders")
        return
    data = trials(folder, control)
    inputs = predictions()
    cov = read(u.P / "coverage.csv")
    original = read(u.P / "ranks.csv")
    scores, results, worst, spelling, counts = [], [], [], [], []
    for size, n in PANELS.items():
        genes = pd.Index(cov[cov.panel.eq(size)].gene)
        if len(genes) != n or not genes.is_unique:
            raise ValueError("Changed coverage")
        cells = {k: y[genes].to_numpy() for k, (y, _) in data.items()}
        for meta, v in settings(inputs, genes):
            for k, (_, w) in data.items():
                result, values, gene = fit(k, cells[k], w, v, genes)
                tag = dict(panel=size, study=k, **meta)
                scores.extend([tag | r for r in values])
                results.append(tag | result)
                if (
                    meta["nm"] == 1000
                    and meta["label"] == "named"
                    and meta["form"] == "main"
                ):
                    for i in np.argsort(gene)[:3]:
                        worst.append(tag | {"removed": genes[i], "margin": gene[i]})
                    if meta["strings"] == 1 and k in {"DISARM", "Healthy"}:
                        old = original[
                            (original.selection == "all")
                            & (original.scale == "original")
                            & (original.study == k)
                            & (original.state == meta["tissue"])
                            & (original.drug == "budesonide")
                            & (original.panel == size)
                        ]
                        np.testing.assert_allclose(
                            result["score"], old.cosine.item(), atol=1e-12, rtol=0
                        )
        v, r = versions(data, *inputs[2:], genes, size)
        spelling.append(v)
        counts.append(r)
    measured = pd.DataFrame(results)
    summary = joint(measured)
    tables = [
        pd.DataFrame(scores),
        measured,
        summary,
        pd.concat(spelling),
        pd.concat(counts),
        pd.DataFrame(worst),
    ]
    for k, t in zip(FILES, tables, strict=True):
        publish(P / (k + ".csv"), t, check)
    publish(INFO, receipt(), check)
    print(
        summary.query(
            "panel=='all' and nm==1000 and label=='named' and form=='main'"
        ).to_string(index=False)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("control", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
