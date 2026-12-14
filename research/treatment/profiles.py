"""Export three emphysema AT2 donor profiles from the existing atlas preparation."""

import argparse
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas", type=Path)
    df = pd.read_csv(parser.parse_args().atlas, sep="\t", index_col="gene")
    d = df[["Emp1", "Emp2", "Emp3"]]
    assert d.index.is_unique and d.notna().all().all()
    d.to_csv(
        HERE / "profiles.csv.gz",
        index_label="gene",
        float_format="%.10g",
        compression={"method": "gzip", "mtime": 0},
    )
