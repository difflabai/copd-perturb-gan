"""Diagnose missing targets and test cross-study transfer with smoking-matched airway predictions."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import airway_direction as air
    import lung_data as lung
    import metabolic_airway_fit as replay
    import metabolic_rank as main
    from metabolic_rank import HERE, publish, read, stamp
require_local(replay, air, lung, main)
P = replay.P
GROUPS = air.a.GROUPS
SITES = air.a.SITES
UNIQUE = sorted(set(SITES))
GENES = ["DPP4", "GLP1R", "SLC5A1", "SLC5A2"]
METHODS = {"generated": air.PG, "direct": air.RAW, "projected": air.MAP}
ROUND = main.folder("airway")
FILES = [
    "coverage.csv",
    "positions.csv",
    "errors.csv",
    "transfer.csv",
    "consistency.csv",
    "targets.csv",
    "orders.csv",
    "methods.csv",
]
LOCK = P / "lock.json"


def coverage(raw, extra):
    x, meta, _counts, common = lung.table(raw, extra)
    if common != read(lung.ROOT / "genes.csv").gene.tolist():
        raise ValueError("Wrong lung genes")
    rows = []
    for k, file in zip(
        lung.COHORTS,
        ["GPL10558.annot.gz", "GPL14550.soft", "GPL6480.annot.gz"],
        strict=True,
    ):
        mapped = lung.annotation((raw if k == lung.STUDY else extra) / file)
        for gene in GENES:
            rows.append(
                {
                    "platform": k,
                    "people": len(meta[k]),
                    "gene": gene,
                    "listed": int(mapped.eq(gene).sum()),
                    "released": gene in x[k].columns,
                    "shared": gene in common,
                }
            )
    return pd.DataFrame(rows)


def representation(genes, bank):
    ix = pd.Index(genes).get_indexer(GENES)
    if min(ix) < 0 or len(genes) != 16581:
        raise ValueError("Targets missing from airway")
    rows = []
    errors = []
    transfer = []
    scores = {}
    labels = {
        "ParticleGAN": (air.PG, "all"),
        "half": (air.PG, "half"),
        "average": (air.RAW, "all"),
        "compressed": (air.MAP, "all"),
        "measured": (air.EVERYONE, "all"),
        **{str(s): (f"seed_{s}", "all") for s in air.a.SEEDS},
    }
    for name, key in labels.items():
        # The airway bank points toward controls. Reverse to match our tissue contrasts.
        q = -air.unit(bank[key])
        pieces = {k: q[i] for i, k in enumerate(GROUPS)}
        pieces["all"] = air.unit(q.mean(0))
        for k in ["former", "current"]:
            pieces[k] = air.unit(q[air.sources(smoke=k)].mean(0))
        for k in UNIQUE:
            pieces[k] = air.unit(q[np.array(SITES) == k].mean(0))
        pieces["equal studies"] = air.unit(np.mean([pieces[k] for k in UNIQUE], axis=0))
        scores[name] = pieces
        for label, v in pieces.items():
            for gene, val in zip(GENES, v[ix], strict=True):
                rows.append(
                    {"method": name, "source": label, "gene": gene, "delta": val}
                )
    for study in UNIQUE:
        truth = scores["measured"][study]
        for method, key in labels.items():
            if method == "measured":
                continue
            pred = -air.decode((genes, bank), *key, genes, exclude=study)
            if study in [SITES[j] for j in air.sources(exclude=study)]:
                raise ValueError("Leaked study")
            for gene, i in zip(GENES, ix, strict=True):
                transfer.append(
                    {
                        "study": study,
                        "method": method,
                        "gene": gene,
                        "measured": truth[i],
                        "predicted": pred[i],
                        "agree": bool(truth[i] * pred[i] > 0),
                    }
                )
            for subset, i in [("targets", ix), ("all", np.arange(len(genes)))]:
                errors.append(
                    {
                        "study": study,
                        "method": method,
                        "panel": subset,
                        "n": len(i),
                        "mae": np.mean(np.abs(pred[i] - truth[i])),
                        "zero": np.mean(np.abs(truth[i])),
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(errors), pd.DataFrame(transfer)


def check_transfer(t, transfer):
    rows = []
    for gene in GENES:
        f = t[t.gene == gene]
        m = f.pivot(index="source", columns="method", values="delta")
        w = transfer[(transfer.gene == gene) & (transfer.method == "ParticleGAN")]
        if len(w) != 3 or set(w.study) != set(UNIQUE):
            raise ValueError("Study count")
        sign = np.sign(m.loc["all", "ParticleGAN"])
        stable = {
            "nonzero": sign != 0,
            "observed": (np.sign(m.loc[UNIQUE, "measured"]) == sign).all(),
            "held": w.agree.all(),
            "half": np.sign(m.loc["all", "half"]) == sign,
            "seeds": (np.sign(m.loc["all", ["22", "251"]]) == sign).all(),
            "smoking": (
                np.sign(m.loc[["former", "current"], "ParticleGAN"]) == sign
            ).all(),
        }
        rows.append(
            dict(
                gene=gene,
                sign=sign,
                agreed=w.agree.sum(),
                **stable,
                consistent=all(stable.values()),
            )
        )
    return pd.DataFrame(rows)


def rank(t):
    _, b, _ = main.prep.frozen()
    f = t[t.source.eq("all")].pivot(index="gene", columns="method", values="delta")
    for name, label in METHODS.items():
        title = {air.RAW: "average", air.MAP: "compressed", air.PG: "ParticleGAN"}[
            label
        ]
        b[name] = [f.loc[j.split("|"), title].abs().max() for j in b.gene]
    b["covered"] = True
    # Keep the identical abundance and popularity controls, based on the old reference.
    rows = []
    methods = []
    for name, title in main.TARGET.items():
        ordered = main.order(b, name, title)
        rows.append(ordered.assign(panel="airway"))
        methods.append(
            {
                "method": name,
                "title": title,
                "distinct": ordered.score.nunique(),
                "boundary_tie": ordered.iloc[main.K - 1].worst > main.K,
                "first_three": "|".join(ordered.loc[ordered.picked, "drug"]),
            }
        )
    return b, pd.concat(rows, ignore_index=True), pd.DataFrame(methods)


def receipt():
    paths = [P / n for n in FILES] + [
        HERE / "METABOLIC_AIRWAY.md",
        HERE / "metabolic_airway_fit.py",
        HERE / "metabolic_airway.py",
        HERE / "metabolic_rank.py",
        main.prep.RECEIPT,
        ROUND / "picks.json",
        ROUND / "round.json",
        air.a.OUT / air.LOCK,
        *[replay.path(i) for i in range(6)],
    ]
    return {str(p.relative_to(HERE.parents[1])): stamp(p) for p in paths}


def frozen():
    if json.loads(LOCK.read_bytes()) != receipt():
        raise ValueError("Airway record changed")
    return [read(P / n) for n in FILES]


def run(check, raw, extra):
    if bool(raw) != bool(extra) or not check and not raw:
        raise ValueError("Provide the original lung and external input directories")
    for i in range(len(GROUPS)):
        replay.run(i, None, None, True)
    cov = coverage(raw, extra) if raw else frozen()[0]
    t, errors, v = representation(*air.read())
    st = check_transfer(t, v)
    b, orders, names = rank(t)
    for name, q in zip(FILES, [cov, t, errors, v, st, b, orders, names], strict=True):
        publish(P / name, q, check)
    meta = main.metadata("target")
    meta.update(
        title="Does covering all four targets change which medicines we would test?",
        design="Secondary airway check. The earlier target coverage was known. Drugs with the same target tie. Use the same serious reports as the whole-lung comparison.",
        source="research/treatment/current_v17/METABOLIC_AIRWAY.md",
    )
    publish(ROUND / "round.json", meta, check)
    publish(
        ROUND / "picks.json", main.picks(orders.assign(panel="target"), "target"), check
    )
    publish(LOCK, receipt(), check)
    frozen()
    print(st.to_string(index=False))
    print(names.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--raw", type=Path)
    p.add_argument("--extra", type=Path)
    run(**vars(p.parse_args()))
