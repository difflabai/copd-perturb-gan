"""Paired comparisons of airway treatment recognition across four CellGemma inputs."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_identity as m
    import inhaler_reference_infer as ref
    from inhaler_reference_infer import HERE, P, publish, read, stamp
require_local(ref, m, ref.text, m.rank, m.a, m.u)
STATES = ("generated", *ref.STATES)
FILES = [
    "similarities",
    "joint",
    "paired",
    "spread",
    "distance",
    "splits",
    "match",
    "summary",
    "averages",
]
RECEIPT = P / "report.json"


def pieces(v, spelled, genes):
    z = m.rank.r.by_position(v.astype(float))
    parts = {k: z[k] for k in ("balanced", "positive", "negative", "odd", "even")}
    for k in ["odd", "even"]:
        parts["minus_" + k] = z[k] - z["positive"]
    np.testing.assert_allclose(
        z["positive"] + z["negative"], z["balanced"], rtol=0, atol=1e-15
    )
    return {
        k: pd.DataFrame(a, index=spelled.key, columns=genes) for k, a in parts.items()
    }


def inputs():
    x, t, raw = ref.checked(ref.STATES)
    old = ref.text.checked()
    np.testing.assert_array_equal(old.key, x.key)
    with np.load(ref.text.P / "lung.npz", allow_pickle=False) as z:
        raw["generated"] = z["vectors"]
    if set(raw) != set(STATES) or len(x) != 35 or not t.gene.is_unique:
        raise ValueError("Check prediction files")
    return x, {k: pieces(raw[k], x, pd.Index(t.gene)) for k in STATES}


def buckets(spelled):
    primary = spelled[spelled.form.eq("main")]
    ordered = [*[(k, "main") for k in m.DRUGS], (m.BD, "22R"), (m.BD, "22S")]
    groups = {}
    for k, r in ordered:
        g = spelled[(spelled.molecule == k) & spelled.form.eq(r)].sort_values("version")
        if (
            g.version.tolist() != list(range(7))
            or g.inchikey.nunique() != 1
            or g.tokens.nunique() != 1
        ):
            raise ValueError("Check molecule identity")
        groups[k, r] = list(g.key)
    if (
        len(primary) != 21
        or spelled.inchikey.nunique() != 5
        or len(spelled) != 35
        or not spelled.key.is_unique
    ):
        raise ValueError("Unexpected versions")
    return groups


def stats(v):
    x = np.asarray(v).ravel()
    if not np.isfinite(x).all():
        raise ValueError("Missing distance")
    return {
        "n": len(x),
        "minimum": x.min(),
        "median": np.median(x),
        "mean": x.mean(),
        "maximum": x.max(),
    }


def distances(v, groups):
    # Compare primary molecules. Never count the two explicitly specified forms as different drugs.
    keys = [(d, "main") for d in m.DRUGS]
    u = [m.a.unit(v.loc[groups[i]]) for i in keys]
    out = []
    for i, j in itertools.combinations_with_replacement(range(3), 2):
        d = 1 - u[i] @ u[j].T
        if i == j:
            d = d[np.triu_indices(7, k=1)]
        out.append(dict(left=keys[i][0], right=keys[j][0], **stats(d)))
    x = pd.DataFrame(out)
    # All six sets have the same number of pairs within their category.
    near = x[x.left == x.right]["mean"].mean()
    far = x[x.left != x.right]["mean"].mean()
    if far <= 1e-14:
        raise ValueError("Missing contrast")
    return out, {"within": near, "between": far, "ratio": near / far}


def split_distance(parts, groups):
    out = []
    for (k, r), keys in groups.items():
        for which, a, b in [
            ("minus", "minus_odd", "minus_even"),
            ("balanced", "odd", "even"),
        ]:
            left = m.a.unit(parts[a].loc[keys])
            right = m.a.unit(parts[b].loc[keys])
            out.append(
                dict(
                    drug=k, form=r, which=which, **stats(1 - (left * right).sum(axis=1))
                )
            )
    return out


def index_set(form, groups):
    bud = [groups[m.BD, k] for k in m.count.SCENARIOS[form]]
    other = [groups[d, "main"] for d in m.DRUGS[1:]]
    return bud, other, np.array(list(itertools.product(range(7), repeat=len(bud) + 2)))


def vectorize(v, bud, other):
    first = v.loc[bud[0]].to_numpy()
    if len(bud) == 2:
        first = (first[:, None, :] + v.loc[bud[1]].to_numpy()[None, :, :]) / 2
    return [m.a.unit(first), *[m.a.unit(v.loc[rows]) for rows in other]]


def winners(v, y, groups, form):
    bud, other, seq = index_set(form, groups)
    b, g, f = vectorize(v, bud, other)
    rows = []
    for k in m.STUDIES:
        bi = (b @ y[k])[tuple(seq[:, : len(bud)].T)]
        s = np.column_stack([bi, (g @ y[k])[seq[:, -2]], (f @ y[k])[seq[:, -1]]])
        j = m.DRUGS.index(m.STUDIES[k][-1])
        first = s[:, j] > np.max(s[:, np.arange(3) != j], axis=1)
        positive = s[:, j] > 0
        if not np.isfinite(s).all():
            raise ValueError("Invalid similarity")
        rows.append((first, positive, s[:, j] > s[:, 2 - j]))
    (a, b, p), (c, d, q), _, _ = rows
    both = a & b & c & d
    results = {
        "combinations": len(a),
        "matched_DISARM": a.sum(),
        "matched_GLUCOLD": c.sum(),
        "pair_matched": (p & q).sum(),
        "both_first": (a & c).sum(),
        "both_positive_first": both.sum(),
        "canonical_pass": both[0],
        "frequency": both.mean(),
        "stable": both.mean() >= 0.8,
    }
    for study, (first, pos, _) in zip(m.STUDIES, rows, strict=True):
        results[study + "_positive_first"] = (first & pos).sum()
    return results, both


def paired(a, b):
    if a.shape != b.shape or a.dtype != bool or b.dtype != bool:
        raise ValueError("Unmatched spelling choices")
    return {
        "all": len(a),
        "both": (a & b).sum(),
        "generated_only": (a & ~b).sum(),
        "control_only": (~a & b).sum(),
        "neither": (~a & ~b).sum(),
    }


def examine(data, spelled, tables):
    groups = buckets(spelled)
    cov = read(m.u.P / "coverage.csv")
    original = read(m.P / "match.csv")
    scores, comparisons, changes, spread, pairs, splits, checks, means = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for size, n in m.PANELS.items():
        genes = pd.Index(cov[cov.panel.eq(size)].gene)
        if len(genes) != n or not genes.is_unique:
            raise ValueError("Changed coverage")
        cells = {k: y[genes].to_numpy() for k, (y, _) in data.items()}
        targets = {k: m.a.unit(draws[0] @ cells[k]) for k, (_, draws) in data.items()}
        reference = {}
        for state in STATES:
            parts = {k: v[genes] for k, v in tables[state].items()}
            header = {"tissue": state, "panel": size}
            splits.extend([header | z for z in split_distance(parts, groups)])
            for slot, v in parts.items():
                info = header | {"position": slot}
                z, b = distances(v, groups)
                spread.append(info | b)
                pairs.extend([info | k for k in z])
                u = m.a.unit(v)
                for study, y in targets.items():
                    scores.extend(
                        [
                            info | {"study": study, "key": k, "cosine": s}
                            for k, s in zip(v.index, u @ y, strict=True)
                        ]
                    )
                for form in m.count.SCENARIOS:
                    outcome, mask = winners(v, targets, groups, form)
                    key = info | {"form": form}
                    comparisons.append(key | outcome)
                    if state == "generated":
                        reference[slot, form] = mask
                    else:
                        changes.append(key | paired(reference[slot, form], mask))
                    # Keep original and averaged gene vectors separate.
                    for strings in (1, 7):
                        rows = (
                            spelled[spelled.version == 0] if strings == 1 else spelled
                        )
                        vec = m.scenario(v, rows, form, genes)
                        tag = key | {"strings": strings, "nm": 1000, "label": "named"}
                        for k, (_, draws) in data.items():
                            j = m.DRUGS.index(m.STUDIES[k][-1])
                            all_scores = m.a.unit(vec) @ targets[k]
                            score = all_scores[j]
                            gap = score - max(np.delete(all_scores, j))
                            means.append(
                                tag
                                | {
                                    "study": k,
                                    "score": score,
                                    "margin": gap,
                                    "first_positive": score > 0 and gap > 0,
                                }
                            )
                            if slot != "balanced":
                                continue
                            result, _, _ = m.fit(k, cells[k], draws, vec, genes)
                            checks.append(tag | {"study": k} | result)
                            np.testing.assert_allclose(
                                [score, gap],
                                [result["score"], result["margin"]],
                                rtol=0,
                                atol=1e-12,
                            )
                            if strings == 1 or state == "generated":
                                prev = original[
                                    (original.panel == size)
                                    & (original.tissue == state)
                                    & (original.study == k)
                                    & (original.form == form)
                                    & (original.nm == 1000)
                                    & (original.label == "named")
                                    & (original.strings == strings)
                                ]
                                for field in [
                                    "score",
                                    "margin",
                                    "win_rate",
                                    "person_wins",
                                    "gene_wins",
                                    "passed",
                                ]:
                                    np.testing.assert_allclose(
                                        result[field],
                                        prev[field].item(),
                                        rtol=0,
                                        atol=1e-12,
                                    )
            # Cross-check all four grids against the first experiment's separate implementation.
            _, old = m.versions(data, parts["balanced"], spelled, genes, size)
            if state == "generated":
                frozen = read(m.P / "joint.csv")
                pd.testing.assert_frame_equal(
                    frozen[frozen.panel == size].reset_index(drop=True), old
                )
            new = pd.DataFrame(comparisons)
            cur = new[
                (new.panel == size)
                & (new.tissue == state)
                & (new.position == "balanced")
            ]
            pd.testing.assert_frame_equal(cur[old.columns].reset_index(drop=True), old)
    results = pd.DataFrame(checks)
    grid = pd.DataFrame(comparisons)
    summary = m.joint(results).merge(
        grid[grid.position == "balanced"][
            ["panel", "tissue", "form", "both_positive_first", "frequency", "stable"]
        ],
        on=["panel", "tissue", "form"],
        validate="m:1",
    )
    summary["passes_both"] = summary.passed & summary.stable
    return [
        pd.DataFrame(scores),
        grid,
        pd.DataFrame(changes),
        pd.DataFrame(spread),
        pd.DataFrame(pairs),
        pd.DataFrame(splits),
        results,
        summary,
        pd.DataFrame(means),
    ]


def receipt():
    files = [
        ref.PREP,
        ref.PLAN,
        HERE / "inhaler_reference_eval.py",
        m.INFO,
        ref.text.RECEIPT,
        *[P / (s + ".json") for s in ref.STATES],
        *[P / (k + ".csv") for k in FILES],
    ]
    return {str(k.relative_to(HERE)): stamp(k) for k in files}


def run(folder, control, check):
    x, t = inputs()
    if folder is None or control is None:
        if (
            not check
            or folder
            or control
            or receipt() != json.loads(RECEIPT.read_bytes())
        ):
            raise ValueError("Verify the saved results or supply both data sources")
        m.run(None, None, True)
        return
    data = m.trials(folder, control)
    tables = examine(data, x, t)
    for k, g in zip(FILES, tables, strict=True):
        publish(P / (k + ".csv"), g, check)
    publish(RECEIPT, receipt(), check)
    print(tables[-2].query("panel=='all' and form=='main'").to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("control", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
