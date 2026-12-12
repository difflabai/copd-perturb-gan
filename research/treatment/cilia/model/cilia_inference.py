"""Compile, generate and replay the four paired concentration decisions."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

HERE = Path(__file__).resolve().parent
AIRWAY = HERE.parents[3]
ROUND = HERE.parents[2] / "rounds" / "2026-12-12-cilia"
TASK = "basal"
IDENTITIES = [
    ("Semagacestat", 9843750, "PKXWXXPNHIWQHW-RCBQFDQVSA-N", "0.125", "1"),
    ("Nirogacestat", 46224413, "VFCRKLWBYMDAED-REWPJTCUSA-N", "0.125", "1"),
    ("RO-4929097", 49867930, "OJPLJFIFUQPSJR-INIZCTEOSA-N", "0.125", "1"),
    ("MK-0752", 9803433, "XCGJIFAKUZNNOR-UHFFFAOYSA-N", "0.625", "5"),
]
RULES = {
    "pg3000": "Differentiation ParticleGAN",
    "separate3000": "Separate differentiation fits",
    "direct": "Paired mean",
    "projected": "Projected mean",
    "ridge": "Ridge",
    "foxj1": "FOXJ1 only",
    "whole_direct": "Mean disease difference",
    "whole_v17": "Disease ParticleGAN",
    "whole_separate": "Separate disease fits",
    "pg750": "Differentiation 750",
    "pg1500": "Differentiation 1500",
    "lower": "Lower concentration",
    "constant": "Tied scores",
}
TRANSITION = ("pg3000", "direct", "projected", "ridge", "foxj1", "pg750", "pg1500")
SEEDS = (61, 127, 293)
PROFILES = tuple(f"pair{i}" for i in range(4))
PANEL = [
    "PSEN1",
    "PSEN2",
    "NCSTN",
    "NOTCH1",
    "NOTCH2",
    "NOTCH3",
    "FOXJ1",
    "KRT5",
    "TP63",
    "DNAI1",
    "ELF3",
    "MUC5AC",
    "SCGB1A1",
]


def verify_panel(cache):
    rows = []
    for name, cid, key, low, high in IDENTITIES:
        (rec,) = json.loads((cache / (name + ".json")).read_text())["PropertyTable"][
            "Properties"
        ]
        mol = Chem.MolFromSmiles(rec["SMILES"])
        if (
            rec["CID"] != cid
            or rec["InChIKey"] != key
            or Chem.MolToInchiKey(mol) != key
        ):
            raise ValueError(name)
        for level in (low, high):
            rows.append(
                {
                    "name": name,
                    "source": f"CID{cid}",
                    "inchikey": key,
                    "smiles": rec["SMILES"],
                    "um": level,
                }
            )
    return pd.DataFrame(rows)


def read_axes():
    axes = pd.read_csv(HERE.parent / "axes.csv.gz", index_col="gene")
    assert axes.index.is_unique and len(axes) == 23623
    out = {}
    for p in PROFILES:
        names = [f"{p}_size12_{method}" for method in TRANSITION]
        out[p] = axes[names].set_axis(TRANSITION, axis=1)
    return out


def directions(earlier):
    axes = read_axes()
    additional = pd.read_csv(HERE.parent / "separate_axes.csv.gz", index_col="gene")
    for p in PROFILES:
        assert axes[p].index.equals(additional.index)
        axes[p]["separate3000"] = additional[f"{p}_size12_separate3000"]
        for name in ("whole_direct", "whole_v17", "whole_separate"):
            t = earlier[p][name]
            assert t.index.is_unique and len(
                t.index.intersection(axes[p].index)
            ) == len(axes[p])
            axes[p][name] = t
        assert np.isfinite(axes[p].values).all()
        assert (np.linalg.norm(axes[p].to_numpy(), axis=0) > 0).all()
    return axes


def normalize(x):
    a = np.asarray(x, dtype=float)
    assert a.ndim == 2 and np.isfinite(a).all()
    d = np.linalg.norm(a, axis=0)
    return a / np.where(d > 1e-12, d, 1)


def scores(response, axes):
    ix = axes.index.intersection(response.index)
    if not axes.index.is_unique or not response.index.is_unique or not len(ix):
        raise ValueError("Check expression symbols")
    x = response.loc[ix]
    y = axes.loc[ix]
    values = normalize(x.values).T @ normalize(y.values)
    out = (
        pd.DataFrame(values, index=x.columns, columns=y.columns)
        .rename_axis("exposure")
        .reset_index()
        .melt(id_vars="exposure", var_name="rule", value_name="score")
    )
    out["genes"] = len(ix)
    out["direction_genes"] = out.rule.map((y != 0).sum())
    return out


def predictions(states, refs):
    rows = []
    assert set(states) == set(PROFILES)
    for profile, by_seed in states.items():
        assert set(by_seed) == set(SEEDS)
        for omit in (None, *SEEDS):
            views = [by_seed[s] for s in SEEDS if s != omit]
            for v in views[1:]:
                assert v.index.equals(views[0].index) and v.columns.equals(
                    views[0].columns
                )
            x = sum(views) / len(views)
            result = scores(x, refs[profile])
            rows.append(
                result.assign(
                    profile=profile, check="full" if omit is None else f"omit_{omit}"
                )
            )
    return pd.concat(rows, ignore_index=True)


def choose(pair):
    if len(pair) != 2 or not pair.id.is_unique or not np.isfinite(pair.score).all():
        raise ValueError("Exactly two complete exposures required")
    margin = pair.score.max() - pair.score.min()
    tied = margin <= 1e-12
    chosen = (
        min(pair.id, key=lambda x: hashlib.sha256(x.encode()).hexdigest())
        if tied
        else pair.loc[pair.score.idxmax(), "id"]
    )
    return chosen, tied


def allocation(forecast, panel):
    panel = panel.copy()
    panel["exposure"] = panel.name + "@" + panel.um
    panel["id"] = panel.inchikey + "@" + panel.um + "uM"
    assert panel.id.is_unique and panel.exposure.is_unique
    simple = panel[["exposure"]].copy()
    shortcut = pd.concat(
        [
            simple.assign(rule="lower", score=-panel.um.astype(float)),
            simple.assign(rule="constant", score=0.0),
        ]
    )
    combined = []
    for check, g in forecast.groupby("check"):
        combined.append((check, g, 4))
        if check == "full":
            for p in PROFILES:
                combined.append((f"omit_{p}", g[g.profile != p], 3))
    picks = {}
    decisions = []
    for check, g, n in combined:
        assert not g.duplicated(["profile", "rule", "exposure"]).any()
        x = (
            g.groupby(["exposure", "rule"], as_index=False)
            .score.agg(["size", "mean"])
            .reset_index()
        )
        assert (x["size"] == n).all()
        s = x.rename(columns={"mean": "score"}).drop(columns="size")
        s = pd.concat([s, shortcut], ignore_index=True)
        assert len(s) == len(RULES) * 8 and set(s.rule) == set(RULES)
        s = s.merge(panel, on="exposure", validate="many_to_one")
        assert len(s) == len(RULES) * 8
        for (method, drug), pair in s.groupby(["rule", "name"]):
            pair = pair.assign(conc=pair.um.astype(float)).sort_values("conc")
            selected, tie = choose(pair)
            lo, hi = pair.itertuples()
            decisions.append(
                {
                    "check": check,
                    "rule": method,
                    "drug": drug,
                    "low": lo.um,
                    "high": hi.um,
                    "low_score": lo.score,
                    "high_score": hi.score,
                    "difference": lo.score - hi.score,
                    "tie": tie,
                    "selected_low": selected == lo.id,
                    "id": selected,
                }
            )
            if check == "full":
                picks.setdefault(RULES[method], []).append(selected)
    assert set(picks) == set(RULES.values()) and all(
        len(set(v)) == 4 for v in picks.values()
    )
    return pd.DataFrame(decisions), picks


def register(picks, write):
    meta = {
        "title": "Four concentration choices for ciliated cells",
        "endpoint": "Higher multiciliated-cell fraction within each parent compound, with unresolved or damaged pairs left unknown",
        "design": "Retrospective. Four nasal culture pairs with reported qualitative direction. Predictions frozen before measuring heights. Each rule chooses one concentration per compound.",
        "source": "research/treatment/cilia/PROTOCOL.md",
    }
    for name, data in [("picks.json", picks), ("round.json", meta)]:
        path = ROUND / name
        content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if write:
            ROUND.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        else:
            assert path.read_text() == content


def main(a):
    sys.path.insert(0, str(a.bone / "research/treatment/ffar4/model"))
    import run_probes as r
    from probes import save

    panel = verify_panel(a.cache)
    save(HERE, "panel.csv", panel, a.plan and a.write)
    sources, refs = r.original_inputs(a.neuron, AIRWAY)
    from generate import run, snapshot

    sd = snapshot()
    old = r.whole.add(TASK, HERE, refs[TASK])
    schedule = r.generator(TASK, sources[TASK], HERE, [])
    r.GENES[TASK] = PANEL
    r.plan(TASK, HERE, schedule, sd, old, a.plan and a.write)
    digests = {}
    for row in (HERE / "directions.sha256").read_text().splitlines():
        digest, path = row.split()
        digests[path] = digest
    for name in ("axes.csv.gz", "separate_axes.csv.gz"):
        assert (
            hashlib.sha256((HERE.parent / name).read_bytes()).hexdigest()
            == digests["../" + name]
        )
    axes = directions(old)
    if a.plan:
        return
    if a.generate:
        assert set(a.profiles) <= set(old)
        run([HERE], a.device, r.generator(TASK, sources[TASK], HERE, set(a.profiles)))
        if a.profiles:
            return
    states, qa = r.decode_rows(HERE, schedule, sd)
    by = predictions(states, axes)
    table, picks = allocation(by, panel)
    save(HERE, "diagnostics.csv", qa, a.write)
    save(HERE, "scores.csv", by, a.write)
    save(HERE, "choices.csv", table, a.write)
    register(picks, a.write)
    print(table[table.check == "full"].groupby("rule")[["selected_low", "tie"]].sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for n in ["neuron", "bone", "cache"]:
        p.add_argument(n, type=Path)
    for opt in ["write", "plan", "generate"]:
        p.add_argument("--" + opt, action="store_true")
    p.add_argument("--profiles", nargs="*", default=[])
    p.add_argument("--device", default="cuda:0")
    a = p.parse_args()
    assert not (a.plan and a.generate) and (a.generate or not a.profiles)
    main(a)
