"""Recover the prespecified external concentrations from the original source release."""

import argparse
import sys
import tempfile
from pathlib import Path

import pandas as pd
from prefix import ANCHORS, HIDDEN, ROOT, SOURCE, write

sys.path.insert(0, str(SOURCE))
from recover import extract


def recover(cache, out):
    development = pd.read_csv(SOURCE / "development.csv")
    reserved = pd.read_csv(SOURCE / "reserved_inputs.csv")
    previous = pd.concat([development, reserved])
    prior_scaffolds = set(previous.scaffold)
    with tempfile.TemporaryDirectory() as tmp:
        from extract import identity, source

        _, treatment, _ = source(cache, "secondary")
        catalog = pd.read_csv(treatment)[["name", "smiles"]].drop_duplicates().copy()
        catalog[["point", "scaffold"]] = pd.DataFrame(
            [identity(s) for s in catalog.smiles], index=catalog.index
        )
        catalog = catalog.dropna(subset=["point", "scaffold"])
        # The same InChIKey can have different Murcko strings across structural annotations.
        prior_scaffolds.update(
            catalog.loc[catalog.point.isin(previous.point), "scaffold"]
        )
        ambiguous = catalog.groupby("point").scaffold.nunique()
        catalog = (
            catalog[
                ~catalog.point.isin(previous.point)
                & ~catalog.scaffold.isin(prior_scaffolds)
                & ~catalog.point.isin(ambiguous.index[ambiguous > 1])
            ]
            .sort_values(["point", "name"])
            .drop_duplicates("point")
        )
        extract(cache, Path(tmp), catalog=catalog)
        full = pd.read_csv(Path(tmp) / "curves.csv")
    retained = (
        full.dropna(subset=[f"r{i}" for i in range(7)]).sort_values("point").copy()
    )
    retained["previous_parent"] = retained.point.isin(previous.point)
    retained["previous_scaffold"] = retained.scaffold.isin(prior_scaffolds)
    if (
        retained.empty
        or not retained.point.is_unique
        or retained.previous_scaffold.any()
        or retained.previous_parent.any()
    ):
        raise ValueError("Unexpected external chemistry")
    out.mkdir(parents=True, exist_ok=True)
    write(
        retained[
            [
                "point",
                "scaffold",
                "name",
                "n_series",
                "previous_parent",
                "previous_scaffold",
                *[f"r{i}" for i in ANCHORS],
            ]
        ],
        out / "external_inputs.csv",
    )
    write(
        retained[["point", *[f"r{i}" for i in HIDDEN]]], out / "external_outcomes.csv"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache", type=Path, default=Path(tempfile.gettempdir()) / "prism-dose-source"
    )
    parser.add_argument("--out", type=Path, default=ROOT)
    args = parser.parse_args()
    recover(args.cache, args.out)
