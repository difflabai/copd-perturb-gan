"""Reuse unmodified RNA decision rules on a different measured panel. No functional outcomes."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

from choose_policy import label, winner_data
from controllers import AVERAGE, DEPLOY, LINKED, NORMAL, PRIMARY, RANDOM, RIDGE, SEED
from enrol import DRUG_SCREEN, PROJECTS, component_labels, loaded, place, save
from forecast import (
    BASE,
    FP,
    MAIN,
    MEAN,
    OBS,
    THREE,
    TITLE,
    bits_kernel,
    chemical,
    cosine,
    language,
    predict,
    regression,
    threshold,
)
from preferences import Pool, coordinates
from propose import SEEDS
from represent import features, unpack
from responses import average, opposition, raw, score_dir
from variation import CONFIG, EXPAND, variants

HERE = Path(__file__).resolve().parent
ROUND = "2026-12-12-phenotype"
EXPECTED = {"copd": 115, "osteo": 79, "alz": 225}
UM = {"copd": (0.5, 5.0), "osteo": (3.0,), "alz": (1.0,)}
PREVIOUS = {
    "structure": "Prior chemical fit",
    "chem_separate": "Prior linked fit",
    "chem_observed": "Prior measured fit",
    "reference": "Prior reference state",
}
TITLE_TEXT = {
    "copd": "Airway growth Z above 1.96 at the selected concentration.",
    "osteo": "ALP per DNA at least equal to control and both MTS values at least 80% of control.",
    "alz": "All six neuron and supporting-cell thresholds in two or more later runs.",
}
CANDIDATES = (PRIMARY, SEED, AVERAGE, RIDGE, RANDOM, NORMAL, CONFIG, EXPAND)
FIXED = (MAIN, FP, THREE, BASE, OBS)
REVISION = "6212145e0131d3744171739ea5232afc6aaa7c76"


def home(d):
    return place(d) / "function"


def area(d):
    return place(d).parents[1] / "rounds" / ROUND


def state(d):
    return place(d).parent / "cell_state"


def previous(d):
    # Metadata and earlier predictions. Do not read their performance or outcomes.
    frame = pd.read_csv(
        state(d) / "predictions.csv",
        keep_default_na=False,
        float_precision="round_trip",
        dtype={"number": str},
        usecols=[
            "key",
            "number",
            "name",
            "um",
            "variant",
            "rank",
            "score",
            "rule",
            "id",
        ],
    )
    return frame.loc[frame.variant == "main"].copy()


def table(d):
    a = previous(d)
    m = a.loc[a.rule == "structure", ["key", "number", "name"]].set_index(
        "key", verify_integrity=True
    )
    q = pd.read_csv(state(d) / "drugs.csv", keep_default_na=False)
    q = (
        q[q.key.isin(m.index)]
        .sort_values(["key", "um"])
        .reset_index(drop=True)
        .rename(columns={"key": "inchi"})
    )
    if (
        len(m) != EXPECTED[d]
        or set(q.inchi) != set(m.index)
        or not q.groupby("inchi")
        .um.apply(tuple)
        .eq(pd.Series([UM[d]] * len(m), index=sorted(m.index)))
        .all()
    ):
        raise ValueError("Unexpected exposures")
    q["number"] = q.inchi.map(m.number)
    q["compound"] = q.inchi.map(m.name)
    q["key"] = ["Z" + r.inchi + "_" + str(UM[d].index(r.um)) for r in q.itertuples()]
    q["id"] = [
        f"{r.compound}@{r.um:g}uM"
        if d == "copd"
        else r.number
        if d == "alz"
        else r.number + " " + r.compound
        for r in q.itertuples()
    ]
    if not q.id.is_unique or not q.key.is_monotonic_increasing or not q.key.is_unique:
        raise ValueError("Nonunique intervention")
    if not q.smiles.map(lambda s: Chem.MolToInchiKey(Chem.MolFromSmiles(s))).equals(
        q.inchi
    ):
        raise ValueError("Invalid structures")
    return q


def eligibility(d, q, meta):
    np.testing.assert_array_equal(q.key, meta.key)
    roots = pd.read_csv(HERE / "linkage.csv", keep_default_na=False)
    roots = roots[roots.parent.ne("")].reset_index(drop=True)
    t = loaded(d)
    tau = pd.read_csv(
        DRUG_SCREEN / "results/held_out_predictions.csv",
        usecols=["parent"],
        keep_default_na=False,
    ).parent
    if (
        len(tau) != 1516
        or not tau.is_unique
        or len(t[~t.test]) != len(set(t.key[~t.test]) & set(roots.key))
    ):
        raise ValueError("Incomplete development history")
    joint = pd.concat([roots.parent, tau, meta.tau_parent], ignore_index=True)
    groups = component_labels(joint)
    trained = set(groups[: len(roots)][roots.key.isin(t.key[~t.test])])
    neuronal = set(groups[len(roots) : len(roots) + len(tau)])
    r = q.copy()
    fam = groups[-len(r) :]
    r["component"] = fam
    r["family"] = r.groupby("component").inchi.transform("min")
    r["rna_overlap"] = r.component.isin(trained)
    r["assay_overlap"] = r.component.isin(neuronal)
    r["unknown_tokens"] = meta.unknown
    r["direct_assay"] = meta.tau_train
    r["direct_rna"] = r.inchi.isin(t.inchikey[~t.test])
    if (r.direct_assay & ~r.assay_overlap).any() or (
        r.direct_rna & ~r.rna_overlap
    ).any():
        raise ValueError("Inconsistent family rule")
    r["eligible"] = ~r.rna_overlap & ~r.assay_overlap & r.unknown_tokens.eq(0)
    if r.groupby("inchi").eligible.nunique().max() > 1:
        raise ValueError("Concentration exclusion")
    return r


def representations(d, q):
    root = state(d)
    contract = json.loads((root / "run.json").read_text())
    prompts = pd.read_csv(root / "prompts.csv", keep_default_na=False)
    with np.load(root / "representations.npz", allow_pickle=False) as z:
        np.testing.assert_array_equal(z["index"], prompts.prompt_hash)
        bits = z["states"]
    if (
        contract["revision"] != REVISION
        or hashlib.sha256(bits.astype("<u2").tobytes()).hexdigest()
        != contract["bfloat16_sha256"]
    ):
        raise ValueError("Different pretrained weights or inputs")
    if bits.shape != (len(prompts), 2, 2560):
        raise ValueError("Representation shape")
    out = {}
    with np.load(place(d) / "states.npz", allow_pickle=False) as m:
        assert m["keys"][0] == "blank"
        for name in ("direct", "separate"):
            p = prompts[prompts.state == name]
            (blank,) = p.index[p.key.eq("blank")]
            lookup = p.reset_index().set_index(["key", "um"], verify_integrity=True)[
                "index"
            ]
            query = pd.MultiIndex.from_arrays([q.inchi, q.um])
            idx = lookup.loc[query].to_numpy()
            np.testing.assert_array_equal(p.loc[idx, "name"], q.name)
            np.testing.assert_array_equal(bits[blank, 1], m[name][0])
            out[name] = unpack(bits[idx, 1]).astype(float) - unpack(
                bits[blank, 1]
            ).astype(float)
            if name == "separate":
                np.testing.assert_array_equal(bits[blank, 0], m["prefix"][0])
                out["prefix"] = unpack(bits[idx, 0]).astype(float) - unpack(
                    bits[blank, 0]
                ).astype(float)
    return out


def combined(d, q):
    extra, meta = features(q)
    full = eligibility(d, q, meta)
    ok = full.eligible.to_numpy()
    s = full.loc[ok].reset_index(drop=True)
    if s.inchi.nunique() < 5:
        raise ValueError("Coverage only")
    extra.update(representations(d, q))
    t = loaded(d)
    data = chemical(d, t) | language(d, t)
    if set(data) != set(extra):
        raise ValueError("Different encoders")
    for k, v in extra.items():
        ax = int(k == "assay")
        data[k] = np.concatenate([data[k], np.compress(ok, v, axis=ax)], axis=ax)
    cols = ["key", "family", "name", "smiles"]
    joint = pd.concat([t[cols], s[cols]], ignore_index=True)
    return full, s, t, joint, data


def inputs_for(d, frames, values, panels):
    _full, s, t, joint, data = panels
    info = frames[d]
    if info.test.any() or set(info.use) != {"target"}:
        raise ValueError("External outcomes")
    idx = np.flatnonzero(~t.test)
    query = np.arange(len(t), len(joint))
    y = average(values, info, t.key, "target")
    if not np.isnan(y[t.test]).all() or not np.isfinite(y[idx]).all():
        raise ValueError("Training rows")
    y = y[idx]
    axis = score_dir(d, values.columns)
    seen = opposition(y, axis)
    cut = threshold(seen)
    pred = predict(data, joint, idx, query, y)
    substitute = regression(cosine(data["direct"], idx), idx, query, y)
    scores = {k: opposition(z, axis) for k, z in pred.items()}
    if d == "copd":
        # Enforce mathematical ties for the dose-blind chemistry methods after checking for floating-point noise.
        for k in (BASE, FP, THREE, "Assay networks", "ChemBERTa", "Character counts"):
            np.testing.assert_allclose(
                scores[k][1::2], scores[k][::2], atol=1e-12, rtol=0
            )
            scores[k][1::2] = scores[k][::2]
    mat = bits_kernel(data["fingerprint"])
    base = scores[MEAN]
    static = coordinates(scores, base[:, None], mat[np.ix_(query, idx)], seen, cut)
    p = Pool(
        s.key.to_numpy(dtype=str),
        static,
        mat[np.ix_(query, query)],
        np.tanh(10 * (opposition(substitute, axis) - base)),
        None,
        cut,
    )
    return p, scores


def five(s, p, score, penalty=0.0):
    if p.y is not None or not np.array_equal(s.key, p.key):
        raise ValueError("Unblinded or inconsistent")
    base = np.array(score, dtype=float, copy=True)
    if (
        base.shape != (len(s),)
        or not np.isfinite(base).all()
        or not np.isfinite(penalty)
        or s.inchi.nunique() < 5
    ):
        raise ValueError("Invalid policy scores")
    shared = np.zeros(len(s))
    out = []
    for _ in range(5):
        i = int(np.argmax(base + penalty * shared))
        out.append(s.id.iat[i])
        base[s.inchi.eq(s.inchi.iat[i])] = -np.inf
        shared = np.maximum(shared, p.fp[i])
    return out


def historic(d, s):
    earlier = previous(d)
    names = PREVIOUS.copy()
    if d == "alz":
        names["observed_minimum"] = "Measured six margins"
    choices = {}
    for rule, name in names.items():
        keep = earlier.loc[earlier.rule.eq(rule) & earlier.key.isin(s.inchi)].copy()
        if (
            not keep.key.is_unique
            or set(keep.key) != set(s.inchi)
            or not set(keep.id) <= set(s.id)
        ):
            raise ValueError("Historical comparison " + name)
        # Earlier bone scores prioritized low ALP as a warning. Here higher predicted ALP ranks first.
        keep = keep.sort_values(["score", "key"], ascending=[d == "osteo", True])
        choices[name] = keep.id.iloc[:5].tolist()
    return choices


def decisions(d, s, p, scores):
    out = {k: five(s, p, scores[k]) for k in FIXED}
    for seed in SEEDS:
        w, chosen = winner_data(d, seed)
        w.update(variants(d, seed))
        for name in (*CANDIDATES, LINKED):
            a = w[name]
            ids = five(s, p, p.x @ a[:-1], a[-1])
            if name == LINKED:
                if ids != out[MAIN]:
                    raise ValueError("Linked baseline mismatch")
            else:
                out[label(name, seed)] = ids
        out[label(DEPLOY, seed)] = out[
            MAIN if chosen == LINKED else label(chosen, seed)
        ]
    out.update(historic(d, s))
    keys = s.set_index("id", verify_integrity=True)
    if any(
        len(ids) != 5 or keys.loc[ids, "inchi"].nunique() != 5 for ids in out.values()
    ):
        raise ValueError("Duplicate intervention")
    return out


def freeze(d, frames, values, write):
    panels = combined(d, table(d))
    full, s = panels[:2]
    print(
        d,
        "eligible",
        s.inchi.nunique(),
        "of",
        full.inchi.nunique(),
        "by family",
        s.family.nunique(),
        flush=True,
    )
    p, scores = inputs_for(d, frames, values, panels)
    out = decisions(d, s, p, scores)
    save(home(d) / "membership.csv", full, write)
    signals = pd.DataFrame(
        {"id": s.id, **scores, **{f"x{i + 1}": z for i, z in enumerate(p.x.T)}}
    )
    save(home(d) / "signals.csv.gz", signals, write)
    save(area(d) / "picks.json", out, write)
    save(
        area(d) / "round.json",
        {
            "title": TITLE[d] + " · RNA rules applied to a cell experiment",
            "endpoint": TITLE_TEXT[d],
            "design": f"Retrospective with known assay results. Five distinct parents among {s.inchi.nunique()} eligible compounds in {s.family.nunique()} families. No functional retraining of the RNA rules. Prior rules use additional information.",
            "source": "research/treatment/mechanisms/FUNCTION.md",
        },
        write,
    )
    print(
        d,
        len(out),
        "rules",
        len(set().union(*out.values())),
        "interventions",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", choices=PROJECTS, nargs="+")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    frames, values = raw(False)
    for d in args.project or PROJECTS:
        freeze(d, frames, values, args.write)
