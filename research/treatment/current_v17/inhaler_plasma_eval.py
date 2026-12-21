"""Sensitivity of steroid rankings to units held constant and numeric notation alone."""

import argparse
import itertools

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_plasma_infer as pk
    import inhaler_text_eval as old
    from inhaler_plasma_infer import HERE, P, panel, publish, rank, stamp
require_local(pk, old, rank, panel)
FILES = [
    "values",
    "paired",
    "variation",
    "fixed",
    "ranges",
    "frequency",
    "changing_one",
    "winner_changes",
]
INFO = P / "results.json"


def shifts(result, original):
    keys = ["base", "source", "mcg", "molecule", "form", "version", "um"]
    items = []
    ref = original.set_index("key", verify_integrity=True)
    fields = [*pk.TYPES, "score"] if pk.BONE else ["score"]
    for key, g in result.groupby(keys, sort=False):
        z = g.set_index("style", verify_integrity=True)
        if len(z) != 2 or set(z.index) != {"scientific", "decimal"}:
            raise ValueError("Missing representation")
        r = ref.loc[key[0]]
        if (
            set(g.smiles) != {r.smiles}
            or g.name.nunique() != 1
            or g.name.iloc[0] != r["name"]
            or g.entry.nunique() != 2
        ):
            raise ValueError("Wrong pair")
        for field in fields:
            a = z.at["decimal", field]
            b = z.at["scientific", field]
            start = r[field]
            items.append(
                dict(zip(keys, key, strict=True))
                | {
                    "field": field,
                    "original": start,
                    "decimal": a,
                    "scientific": b,
                    "amount_change": a - start,
                    "notation_change": b - a,
                    "amount_abs": abs(a - start),
                    "notation_abs": abs(b - a),
                    "larger": abs(b - a) > abs(a - start),
                    "direction_reversed": (a - start) * (b - start) < 0,
                    "sign_reversed": a * b < 0,
                }
            )
    v = pd.DataFrame(items)
    summary = []
    for (field, source), g in v.groupby(["field", "source"], sort=False):
        if len(g) != (3 if source == "fixed" else 42):
            raise ValueError("Missing paired change")
        summary.append(
            {
                "field": field,
                "source": source,
                "pairs": len(g),
                "median_for_amount": g.amount_abs.median(),
                "median_for_notation": g.notation_abs.median(),
                "larger": g.larger.sum(),
                "sign_reversed": g.sign_reversed.sum(),
                "direction_reversed": g.direction_reversed.sum(),
            }
        )
    return v, pd.DataFrame(summary)


def fixed(t):
    active = t[t.source == "fixed"].copy()
    labels = [panel.BD, panel.FF, panel.FP]
    out = []
    for label, block in active.groupby("style", sort=True):
        z = block.set_index("molecule", verify_integrity=True).loc[labels]
        v = z.score.to_numpy()[None]
        best, m = old.choose(v)
        for j, k in enumerate(labels):
            out.append(
                {
                    "style": label,
                    "entry": z.at[k, "entry"],
                    "id": k,
                    "name": panel.IDS[k],
                    "score": v[0, j],
                    "picked": j == best[0],
                    "margin": m[0],
                }
            )
    return pd.DataFrame(out)


def panels(t):
    buckets = [[], [], []]
    swaps = []
    for dose in [250, 500]:
        predictions = []
        for style in ["decimal", "scientific"]:
            a = t[
                (t.source == "blood")
                & (t["style"] == style)
                & ((t.molecule != panel.FP) | (t.mcg == dose))
            ]
            if not a.um.gt(0).all():
                raise ValueError("Positive values required")
            for dest, table in zip(buckets, old.analyse(a), strict=True):
                dest.append(table.assign(fp_mcg=dose, style=style))
            predictions.append(a)
        for form, forms in old.SCENARIOS.items():
            parts = [(panel.BD, k) for k in forms] + [
                (panel.FF, "main"),
                (panel.FP, "main"),
            ]
            idx = np.array(list(itertools.product(range(7), repeat=len(parts))))
            results = []
            for tbl in predictions:
                vals = np.column_stack(
                    [
                        tbl[(tbl.molecule == k) & (tbl.form == f)]
                        .sort_values("version")
                        .score.to_numpy()[idx[:, i]]
                        for i, (k, f) in enumerate(parts)
                    ]
                )
                results.append(
                    old.choose(
                        np.column_stack(
                            [vals[:, : len(forms)].mean(axis=1), vals[:, -2:]]
                        )
                    )[0]
                )
            a, b = results
            swaps.append(
                {
                    "fp_mcg": dose,
                    "form": form,
                    "orders": len(a),
                    "switched": np.count_nonzero(a != b),
                    "same": np.count_nonzero(a == b),
                    "changed_original": a[0] != b[0],
                }
            )
    return (*[pd.concat(g, ignore_index=True) for g in buckets], pd.DataFrame(swaps))


def receipt():
    files = [
        pk.RECEIPT,
        old.SUMMARY,
        HERE / "inhaler_text_eval.py",
        HERE / "inhaler_plasma_eval.py",
        *[P / (k + ".csv") for k in FILES],
    ]
    return {str(q.relative_to(HERE)): stamp(q) for q in files}


def run(check):
    t = pk.checked()
    original = pk.text.checked()
    t = t.join(
        original.set_index("key", verify_integrity=True).tokens,
        on="base",
        validate="m:1",
    )
    if t.tokens.isna().any():
        raise ValueError("Missing token counts")
    fixed_values = fixed(t)
    _, _, v = rank.frozen()
    previous = v.query(
        "nm==1 and method==@rank.MAIN and label=='named' and form=='main'"
    ).molecule.item()
    if (
        previous
        != fixed_values[
            (fixed_values["style"] == "decimal") & fixed_values.picked
        ].id.item()
    ):
        raise ValueError("Wrong saved choice")
    p, a = shifts(t, original)
    tables = [t.drop(columns=["smiles"]), p, a, fixed_values, *panels(t)]
    for k, g in zip(FILES, tables, strict=True):
        publish(P / (k + ".csv"), g, check)
    publish(INFO, receipt(), check)
    print(a[a.field == "score"].to_string(index=False))
    print(tables[-1].to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
