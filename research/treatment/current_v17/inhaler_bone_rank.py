"""Precommit one treatment per score before comparing with the additional trials."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_infer as inf
    import inhaler_bone_panel as panel
    from inhaler_bone_panel import BD, HERE, IDS, P, publish, read, stamp
with local_imports():
    import second_gene_rank as r
require_local(inf, panel, r, r.daily)
ROUND = HERE.parents[1] / "rounds" / "2026-12-21-inhaler-bone"
LOCK = P / "lock.json"
FILES = ["scores.csv", "ranking.csv", "choices.csv"]

MAIN = r.MAIN
ASCENDING = False
RECEIPT = P / "predictions.json"
META = {
    "title": "Which inhaled steroid reduced COPD flare-ups on the same background therapy?",
    "endpoint": "A lower rate of moderate or severe flare-ups with a 95% upper rate ratio below one or two-sided P below .05 in the specified comparison.",
    "design": "Retrospective. One choice from three inhaled steroids. Trials used different combinations. This cannot rank clinical efficacy between inhalers.",
    "source": "research/treatment/current_v17/INHALER_BONE_PLAN.md",
}
NAMES = {
    k + "_" + m: n + " · " + s for k, s in r.RULES.items() for m, n in r.TISSUE.items()
}


def scores(keys, tissues, values):
    return r.scores(keys, tissues, values).rename(columns={"parent": "key"})


def rank(v):
    if (
        not v.key.is_unique
        or len(v) != 20
        or not np.isfinite(v[list(NAMES)].to_numpy()).all()
    ):
        raise ValueError("Incomplete scores")
    order = []
    for (nm, label), data in v.groupby(["nm", "label"], sort=False):
        for form in ("main", "22R", "22S"):
            z = (
                data[data.form == form]
                if form == "main"
                else data[
                    ((data.molecule == BD) & (data.form == form))
                    | (data.molecule != BD)
                ]
            )
            if (
                set(z.molecule) != set(IDS)
                or len(z) != 3
                or not z.drug.eq(z.molecule.map(IDS)).all()
            ):
                raise ValueError("Missing parent")
            for method, title in NAMES.items():
                top = z.sort_values([method, "drug"], ascending=[ASCENDING, True])
                margin = abs(top[method].iloc[0] - top[method].iloc[1])
                for pos, t in enumerate(top.itertuples(index=False), 1):
                    order.append(
                        {
                            "nm": int(nm),
                            "label": label,
                            "form": form,
                            "method": method,
                            "rule": title,
                            "molecule": t.molecule,
                            "drug": t.drug,
                            "key": t.key,
                            "score": getattr(t, method),
                            "rank": pos,
                            "picked": pos == 1,
                            "tied": margin == 0,
                            "margin": margin,
                        }
                    )
    full = pd.DataFrame(order)
    best = full[full.picked].reset_index(drop=True)
    if (
        len(best) != 12 * len(NAMES)
        or best.duplicated(["nm", "label", "form", "method"]).any()
    ):
        raise ValueError("Missing comparison")
    return full, best


def picks(c):
    s = c[(c.nm == 1000) & (c.label == "named") & (c.form == "main")]
    if len(s) != len(NAMES) or not s.rule.is_unique:
        raise ValueError("Missing choice")
    return {v.rule: [v.molecule] for v in s.itertuples()}


def receipt():
    paths = [
        RECEIPT,
        HERE / "second_gene_rank.py",
        HERE / "everyday_rank.py",
        HERE / "inhaler_bone_rank.py",
        *[P / k for k in FILES],
        ROUND / "round.json",
        ROUND / "picks.json",
    ]
    return {str(f.relative_to(HERE.parents[1])): stamp(f) for f in paths}


def frozen():
    inf.frozen()
    if receipt() != json.loads(LOCK.read_text()):
        raise ValueError("Changed predictions")
    tables = [read(P / k) for k in FILES]
    a, c = rank(tables[0])
    publish(P / FILES[1], a, True)
    publish(P / FILES[2], c, True)
    publish(ROUND / "picks.json", picks(c), True)
    return tables


def run(check):
    x = panel.frozen()
    s = scores(*inf.frozen())
    if set(s.key) != set(x.key):
        raise ValueError("Unexpected prompt")
    v = x[["key", "drug", "molecule", "form", "nm", "label"]].merge(
        s, on="key", validate="1:1"
    )
    a, c = rank(v)
    for file, t in zip(FILES, [v, a, c], strict=True):
        publish(P / file, t, check)
    publish(ROUND / "round.json", META, check)
    publish(ROUND / "picks.json", picks(c), check)
    publish(LOCK, receipt(), check)
    frozen()
    print(
        c[c.method == MAIN][
            ["nm", "label", "form", "drug", "tied", "margin"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
