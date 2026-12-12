"""Choose five distinct compounds and their exposures without access to ENZO outcomes."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from screen import BLOCKS, DOSES, batches, registry

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate import snapshot
from score import decode, decoder, unit
from targets import references

K = 5
PRIMARY = ("prior_growth", "ridge", "measured", "v17")
RULES = (*PRIMARY, "v17_current")
METHODS = RULES[2:]
KNOWN = {
    "TYRPHOSTIN AG 1295",
    "Triacetylresveratrol",
    "Kenpaullone",
    "Indirubin-3'-monooxime",
    "Y-27632",
}
REFS = ["primary", "adams", "v17", "v17_current"]


def directions():
    refs, _ = references()
    fits = pd.read_csv(HERE.parent / "current_v17/directions.csv", index_col="gene")
    keys = [f"fold{fold}-{seed}" for fold in range(3) for seed in (22, 251)]
    np.testing.assert_allclose(np.linalg.norm(fits[keys], axis=0), 1.0)
    refs["v17_current"] = fits[keys].mean(axis=1)
    assert set(refs) == set(REFS)
    return refs


@torch.inference_mode()
def projections():
    torch.set_num_threads(1)
    sd = snapshot()
    net = decoder(sd)
    refs = directions()
    expected = set()
    table = []
    weights = None
    genes = None
    for filename, cfg, _, basis in batches(HERE, sd):
        assert filename not in expected
        expected.add(filename)
        batch = json.loads((HERE / "draws" / filename).read_text())
        assert batch["config"] == cfg
        if weights is None:
            genes = basis.index.copy()
            weights = {
                k: -unit(v.reindex(genes).fillna(0).to_numpy()) for k, v in refs.items()
            }
        assert genes.equals(basis.index)
        for key, draw in zip(cfg["keys"], batch["rows"], strict=True):
            assert 0 <= draw["tokens"] <= cfg["cap"] and draw["truncated"] == (
                draw["tokens"] == cfg["cap"]
            )
            residual, recognized, unique = decode(draw, basis, net)
            if not unique:
                raise ValueError(f"Missing residual in {filename} at {key}")
            blank = key in ("blank1", "blank2")
            if blank:
                name = key
                um = 0.0
            else:
                name, level = key.rsplit("@", 1)
                assert level in DOSES
                um = float(level)
            table.append(
                {
                    "profile": cfg["profile"],
                    "repeat": cfg["repeat"],
                    "block": cfg["block"],
                    "seed": cfg["seed"],
                    "name": name,
                    "um": um,
                    "blank": blank,
                    "tokens": draw["tokens"],
                    "capped": draw["truncated"],
                    "recognized": recognized,
                    "unique": unique,
                    **{k: residual @ w for k, w in weights.items()},
                }
            )
    assert len(expected) == 9 * BLOCKS
    assert expected == {p.name for p in (HERE / "draws").glob("*.json")}
    return pd.DataFrame(table)


def center(data):
    groups = ["profile", "repeat"]
    blank = data[data.blank]
    active = data[~data.blank].copy()
    assert len(blank) == 270 and len(active) == 2070
    assert blank.groupby(groups + ["block"]).size().eq(2).all()
    assert blank.groupby(groups).size().eq(30).all()
    assert not active.duplicated(groups + ["name", "um"]).any()
    assert active.groupby(["name", "um"]).size().eq(9).all()
    assert len(active.groupby(groups)) == 9
    assert set(active.name) == set(registry().name)
    bc = blank.groupby(groups)[REFS].mean()
    active[REFS] = (
        active[REFS] - bc.reindex(pd.MultiIndex.from_frame(active[groups])).to_numpy()
    )
    return active


def aggregate(active):
    scores = active.groupby(["name", "um"])[REFS].median().reset_index()
    scores["measured"] = scores[["primary", "adams"]].min(axis=1)
    priors = pd.read_csv(HERE / "prior.csv")
    assert set(priors.name) == set(scores.name)
    scores = scores.merge(
        priors[["name", "prior_growth", "ridge"]], on="name", validate="many_to_one"
    )
    assert (
        len(scores) == 230
        and scores.name.nunique() == 115
        and np.isfinite(scores[list(RULES)]).all().all()
    )
    return scores


def by_rule(scores, rule):
    candidates = scores[scores.um.eq(5)] if rule not in METHODS else scores
    return (
        candidates.sort_values([rule, "um", "name"], ascending=[False, True, True])
        .drop_duplicates("name")
        .reset_index(drop=True)
    )


def freeze(scores):
    rows = []
    for sensitivity in [False, True]:
        panel = scores.loc[~scores.name.isin(KNOWN)] if sensitivity else scores
        assert panel.name.nunique() == (111 if sensitivity else 115)
        for rule in RULES:
            choices = by_rule(panel, rule)
            for rank, (_, r) in enumerate(choices.iterrows(), 1):
                rows.append(
                    {
                        "omit_known": sensitivity,
                        "rule": rule,
                        "rank": rank,
                        "selected": rank <= K,
                        "name": r["name"],
                        "um": r.um,
                        "score": r[rule],
                        "tied_at_score": int(choices[rule].eq(r[rule]).sum()),
                    }
                )
    return pd.DataFrame(rows)


def variability(active):
    # Describe seed agreement on the fixed drugs, separately for each projection.
    rows = []
    for (profile, level), block in active.groupby(["profile", "um"]):
        for k in REFS:
            values = block.pivot(index="name", columns="repeat", values=k)
            assert values.shape == (115, 3)
            for i, j in ((0, 1), (0, 2), (1, 2)):
                rows.append(
                    {
                        "profile": profile,
                        "um": level,
                        "projection": k,
                        "first": i,
                        "second": j,
                        "spearman": values[i].corr(values[j], method="spearman"),
                    }
                )
    return pd.DataFrame(rows)


def tables():
    data = projections()
    active = center(data)
    scores = aggregate(active)
    ranking = freeze(scores)
    top = ranking[ranking.selected].copy().reset_index(drop=True)
    return {
        "projections": data,
        "scores": scores,
        "repeatability": variability(active),
        "ranking": ranking,
        "picks": top,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for name, df in tables().items():
        path = HERE / (name + ".csv")
        if args.write:
            df.to_csv(path, index=False, float_format="%.12g")
        else:
            pd.testing.assert_frame_equal(df, pd.read_csv(path), rtol=1e-6, atol=1e-8)
        print(name, len(df))
