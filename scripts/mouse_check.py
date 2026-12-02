"""Two retained compound predictions versus measured smoke-exposed mouse epithelium."""

import json
from io import BytesIO
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW
from score import signed_prefix


def main():
    with ZipFile(RAW / "mouse_drug_counts.zip") as z:
        tables = []
        for suffix in ("s2", "s3"):
            (name,) = [n for n in z.namelist() if n.endswith(suffix + ".xlsx")]
            frame = pd.read_excel(BytesIO(z.read(name)), index_col="Genesymbol")
            tables.append(frame.groupby(level=0).sum())
    common = tables[0].index.intersection(tables[1].index)
    cs = [f"CS{i}" for i in range(1, 5)]
    disagree = (tables[0].loc[common, cs] != tables[1].loc[common, cs]).any(axis=1)
    excluded = common[disagree].tolist()
    common = common[~disagree]
    if not len(common) or len(excluded) > 0.01 * len(common):
        raise ValueError("Published common reference cannot be reconciled")
    tables = [t.loc[common] for t in tables]
    # Normalize each sample on all genes reported for its assay before the ortholog restriction.
    logcpm = []
    for prefix, table in zip(("Miso", "ILO"), tables):
        treated = table.filter(regex=f"^{prefix}[1-6]$")
        assert treated.shape[1] == 6 and (treated >= 0).all().all()
        logcpm.append(np.log1p(1e6 * treated.div(treated.sum(), axis=1)).loc[common])
    observed = pd.concat(logcpm, axis=1)
    hcop = pd.read_csv(
        RAW / "hcop.tsv.gz",
        sep="\t",
        usecols=["human_symbol", "mouse_symbol", "support"],
    )
    hcop = hcop[(hcop.human_symbol != "-") & (hcop.mouse_symbol != "-")].copy()
    hcop = hcop[hcop.support.str.split(",").map(len) >= 3][
        ["human_symbol", "mouse_symbol"]
    ].drop_duplicates()
    one = hcop[
        ~hcop.mouse_symbol.duplicated(keep=False)
        & ~hcop.human_symbol.duplicated(keep=False)
    ]
    names = one.set_index("mouse_symbol").human_symbol
    measured = observed.groupby(names.reindex(observed.index)).mean()
    context = pd.read_csv(
        PROCESSED / "atlas_logcp10k.tsv.gz", sep="\t", index_col=0
    ).index
    measured = measured.loc[measured.index.intersection(context)]
    pools = {"iloprost": [], "misoprostol": []}
    for p in sorted(Path("results/cellgemma").glob("*.json")):
        for row in json.loads(p.read_text())["predictions"]:
            if row["drug"] in pools:
                pools[row["drug"]].append(
                    signed_prefix(row["text"], row["ended"]).reindex(
                        measured.index, fill_value=0
                    )
                )
    assert all(len(v) == 6 for v in pools.values())
    predicted = np.mean(pools["iloprost"], axis=0) - np.mean(
        pools["misoprostol"], axis=0
    )
    matrix = measured.to_numpy()
    all_sum = matrix.sum(axis=1)

    def cosine(cols):
        delta = (2 * matrix[:, cols].sum(axis=1) - all_sum) / 6
        return float(
            predicted @ delta / (np.linalg.norm(delta) * np.linalg.norm(predicted))
        )

    effect = cosine(list(range(6, 12)))
    shuffled = np.array([cosine(list(combo)) for combo in combinations(range(12), 6)])
    result = {
        "measured_columns": list(measured.columns),
        "shared_mouse_rows": len(common),
        "discordant_reference_rows_excluded": excluded,
        "genes_after_ortholog_mapping": len(measured),
        "nonzero_model_differences": int((predicted != 0).sum()),
        "cosine_iloprost_minus_misoprostol": effect,
        "divided_label_allocations": len(shuffled),
        "two_sided_permutation_fraction": float(
            np.mean(np.abs(shuffled) >= abs(effect) - 1e-12)
        ),
        "permutation_assumption": "exchangeable treated biological samples; descriptive cross-species sensitivity",
        "compared_endpoint": "relative expression response to two drugs during mouse smoke exposure",
    }
    Path("results/mouse_drug_check.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(result)


if __name__ == "__main__":
    main()
