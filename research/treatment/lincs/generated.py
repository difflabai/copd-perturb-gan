"""Replay the archived airway draws. No growth outcomes or LINCS responses enter."""

import argparse
import json
import sys

import numpy as np
import pandas as pd
import torch

from catalogue import HERE, read
from signature import write_or_check

AIR = HERE.parent / "airway"
sys.path[:0] = [str(AIR), str(AIR.parent)]
from generate import snapshot
from score import decode, decoder, unit
from screen import batches, registry


def directions():
    from targets import references

    refs, _ = references()
    fits = pd.read_csv(HERE.parent / "current_v17/directions.csv", index_col="gene")
    refs["v17_current"] = fits.filter(regex="-(22|251)$").mean(axis=1)
    assert list(refs) == ["primary", "adams", "v17", "v17_current"]
    return refs


@torch.inference_mode()
def run(write):
    torch.set_num_threads(1)
    sd = snapshot()
    net = decoder(sd)
    refs = directions()
    old = pd.read_csv(AIR / "projections.csv")
    assert len(old) == 2340
    lm = sorted(
        read("geneinfo_beta.txt").query("feature_space=='landmark'").gene_symbol
    )
    compounds = registry().set_index("name").inchikey
    parts = []
    seen = set()
    summaries = []
    genes = None
    for filename, cfg, _, basis in batches(AIR, sd):
        assert filename not in seen
        seen.add(filename)
        data = json.loads((AIR / "draws" / filename).read_text())
        assert data["config"] == cfg and cfg["cap"] == 320
        if genes is None:
            genes = basis.index.copy()
            weights = np.vstack(
                [-unit(v.reindex(genes).fillna(0).values) for v in refs.values()]
            )
            active = [k for k in lm if k in genes]
            pos = genes.get_indexer(active)
            print(len(active), "landmark names in expression vocabulary", flush=True)
        assert genes.equals(basis.index) and genes.is_unique
        for k, row in zip(cfg["keys"], data["rows"], strict=True):
            r = old.iloc[len(parts)]
            assert 0 < row["tokens"] <= 320 and row["truncated"] == (
                row["tokens"] == 320
            )
            blank = k in ("blank1", "blank2")
            if blank:
                name = k
                um = 0
            else:
                name, v = k.rsplit("@", 1)
                um = float(v)
            val, used, unique = decode(row, basis, net)
            assert unique > 0
            for field in ("profile", "repeat", "block", "seed"):
                assert cfg[field] == r[field]
            assert (name, um, blank, row["tokens"], row["truncated"], used, unique) == (
                r["name"],
                r.um,
                r.blank,
                r.tokens,
                r.capped,
                r.recognized,
                r["unique"],
            )
            np.testing.assert_allclose(
                weights @ val, r[list(refs)].to_numpy(float), rtol=1e-7, atol=1e-10
            )
            parts.append(val[pos])
            summaries.append([int((val[pos] != 0).sum()), r.capped])
    assert seen == {p.name for p in (AIR / "draws").glob("*.json")} and len(
        parts
    ) == len(old)
    x = pd.DataFrame(parts, columns=active)
    ids = ["profile", "repeat"]
    for indices in old.groupby(ids).groups.values():
        mask = old.loc[indices, "blank"]
        assert mask.sum() == 30 and len(indices) == 260
        x.loc[indices] = x.loc[indices].values - x.loc[mask[mask].index].mean(0).values
    t = old[~old.blank].copy()
    assert t.groupby(["name", "um"]).size().eq(9).all()
    result = (
        x.loc[t.index]
        .groupby([t.name, t.um])
        .mean()
        .rename_axis(["name", "anchor"])
        .reset_index()
    )
    result.insert(0, "key", compounds.loc[result.name].to_numpy())
    assert len(result) == 230 and not result.duplicated(["key", "anchor"]).any()
    write_or_check(HERE / "generated.csv.gz", result, write)
    q = pd.DataFrame(summaries, columns=["nonzero", "capped"]).assign(
        blank=old.blank, profile=old.profile
    )
    z = (
        q.groupby(["profile", "blank"])
        .agg(
            draws=("capped", "size"),
            capped=("capped", "sum"),
            minimum=("nonzero", "min"),
            median=("nonzero", "median"),
            maximum=("nonzero", "max"),
        )
        .reset_index()
    )
    write_or_check(HERE / "generated_qc.csv", z, write)
    print(z.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
