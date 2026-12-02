"""Rank marketed drugs from lung-line RNA perturbations and evaluate the frozen shortlist."""

import argparse
import gzip
import itertools
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW
from scipy import sparse
from scipy.stats import rankdata
from score import contrast, read_norm

OUT = Path("results/discovery")
LINES = ("A549", "HCC515")
EXPERIMENT = re.compile(r"\S+ (A549|HCC515) 24H-(.+)-([0-9]+(?:\.[0-9]+)?)")


def name_key(name):
    return " ".join(name.casefold().split())


def read_fda_applications():
    with zipfile.ZipFile(RAW / "drugsfda.json.zip") as archive:
        (filename,) = archive.namelist()
        with archive.open(filename) as f:
            data = json.load(f)
    products = defaultdict(list)
    classes = defaultdict(set)
    for app in data["results"]:
        annotation = app.get("openfda", {})
        substances = [name_key(s) for s in annotation.get("substance_name", [])]
        for product in app.get("products", []):
            if product.get("marketing_status") not in (
                "Prescription",
                "Over-the-counter",
            ):
                continue
            ingredients = product.get("active_ingredients", [])
            if len(ingredients) == 1:
                drug = name_key(ingredients[0]["name"])
                products[drug].append(
                    (
                        app["application_number"],
                        product["product_number"],
                        product.get("route", ""),
                    )
                )
                if substances == [drug]:
                    classes[drug].update(annotation.get("pharm_class_epc", []))
    return products, classes, data["meta"]["last_updated"]


def marketed(refresh):
    # Preserve the public ingredient snapshot when the live FDA archive rotates.
    snapshot = Path("data/marketed_ingredients.json.gz")
    if refresh:
        products, classes, date = read_fda_applications()
        content = {
            "date": date,
            "products": {k: sorted(set(rows)) for k, rows in products.items()},
            "classes": {k: sorted(labels) for k, labels in classes.items() if labels},
        }
        snapshot.write_bytes(
            gzip.compress(json.dumps(content, sort_keys=True).encode(), mtime=0)
        )
    with gzip.open(snapshot, "rt") as f:
        content = json.load(f)
    return (
        content["products"],
        defaultdict(set, {k: set(v) for k, v in content["classes"].items()}),
        content["date"],
    )


def library(direction):
    found = {}
    with (RAW / f"L1000_{direction}.gmt").open() as f:
        for row in f:
            term, _, *genes = row.rstrip("\n\r").split("\t")
            if EXPERIMENT.fullmatch(term):
                found[term] = None if term in found else set(genes)
    return found


def perturbations(genes, products):
    up, down = library("up"), library("down")
    experiments = []
    vectors = defaultdict(list)
    for term in sorted(up.keys() & down.keys()):
        line, drug, dose = EXPERIMENT.fullmatch(term).groups()
        drug = name_key(drug)
        if drug not in products or up[term] is None or down[term] is None:
            continue
        v = genes.isin(up[term]).astype(float) - genes.isin(down[term])
        overlap = int(np.count_nonzero(v))
        if overlap < 10:
            continue
        vectors[drug, line].append(v / np.sqrt(overlap))
        experiments.append((drug, line, term, dose, overlap))
    drugs = sorted(
        drug
        for drug, line in vectors
        if line == LINES[0] and (drug, LINES[1]) in vectors
    )
    matrices = {
        line: np.stack([np.mean(vectors[drug, line], axis=0) for drug in drugs])
        for line in LINES
    }
    exp = pd.DataFrame(
        experiments, columns=["drug", "line", "term", "dose_label", "overlap"]
    )
    return drugs, matrices, exp[exp.drug.isin(drugs)]


def project(matrices, shift):
    # Orient every disease contrast from case toward control. Missing genes have no contribution.
    valid = np.isfinite(shift)
    direction = -np.asarray(shift)[valid]
    return {
        line: a[:, valid] @ (direction / np.linalg.norm(direction))
        for line, a in matrices.items()
    }


def permutation_scores(matrices, expression, meta):
    waves = []
    for _, group in meta.groupby("sample_wave"):
        ncase = group.group.eq("COPD").sum()
        waves.append(list(itertools.combinations(group.index, ncase)))
    scores = []
    for grouped_cases in itertools.product(*waves):
        cases = list(itertools.chain.from_iterable(grouped_cases))
        controls = expression.columns.difference(cases)
        by_line = project(matrices, contrast(expression, cases, controls))
        scores.append(np.minimum(by_line[LINES[0]], by_line[LINES[1]]))
    return np.stack(scores)


def transfer_expression():
    prefix = "GSE171541"
    cells = sparse.load_npz(PROCESSED / f"{prefix}_cells.npz")
    donors = pd.read_csv(PROCESSED / f"{prefix}_cell_donors.csv")
    genes = pd.read_csv(PROCESSED / f"{prefix}_genes.csv").gene
    by_donor = pd.DataFrame(
        {
            d: np.asarray(cells[donors.donor.eq(d).to_numpy()].sum(axis=0))
            .ravel()
            .astype(float)
            for d in sorted(donors.donor.unique())
        },
        index=genes,
    )
    matrix = np.log1p(by_donor.div(by_donor.sum(), axis=1) * 10000)
    meta = donors.drop_duplicates("donor")
    return matrix, meta


def transfer():
    matrix, meta = transfer_expression()
    case = meta.loc[meta.copd, "donor"]
    control = meta.loc[~meta.copd, "donor"]
    shifts = {"GSE171541": contrast(matrix, case, control)}
    for c, h in itertools.product(case, control):
        shifts[f"{c}_vs_{h}"] = matrix[c] - matrix[h]
    return shifts


def class_scores(drugs, classes, actual, permutations):
    annotated = [i for i, d in enumerate(drugs) if classes.get(d)]
    observed_and_null = np.vstack([actual, permutations])[:, annotated]
    ranks = rankdata(observed_and_null, axis=1)
    groups = {}
    for term in sorted(set().union(*(classes[drugs[i]] for i in annotated))):
        member = np.array([term in classes[drugs[i]] for i in annotated])
        n = member.sum()
        other = len(member) - n
        if min(n, other) >= 3:
            auc = (ranks[:, member].sum(axis=1) - n * (n + 1) / 2) / (n * other)
            groups[term] = (n, other, auc)
    max_null = np.stack([auc[1:] for _, _, auc in groups.values()]).max(axis=0)
    return pd.DataFrame(
        [
            (term, n, other, auc[0], np.mean(max_null >= auc[0] - 1e-12))
            for term, (n, other, auc) in groups.items()
        ],
        columns=["class", "members", "nonmembers", "auc", "familywise_p"],
    ).set_index("class")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh-market",
        action="store_true",
        help="Rebuild the compact marketed ingredient snapshot from the verified Drugs@FDA source",
    )
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    shifts = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")
    products, classes, date = marketed(args.refresh_market)
    drugs, matrices, experiments = perturbations(shifts.index, products)
    rank = pd.DataFrame(
        project(matrices, shifts.primary), index=pd.Index(drugs, name="drug")
    )
    rank["lower_line"] = rank[list(LINES)].min(axis=1)
    expression = read_norm("primary").loc[shifts.index]
    meta = pd.read_csv("results/cohort.csv", index_col="donor").loc[expression.columns]
    null = permutation_scores(matrices, expression, meta)
    maxima = null.max(axis=1)
    rank["familywise_p"] = [np.mean(maxima >= (v - 1e-12)) for v in rank.lower_line]
    rank = rank.sort_values(["lower_line", "drug"], ascending=[False, True])
    rank.insert(0, "rank", np.arange(len(rank)) + 1)
    rank["selection"] = ""
    rank.loc[rank.index[:3], "selection"] = "hit"
    mid = len(rank) // 2
    rank.loc[rank.index[mid - 1 : mid + 2], "selection"] = "middle"
    rank["listed_routes"] = [
        " | ".join(sorted({route for _, _, route in products[d]})) for d in rank.index
    ]
    rank["fda_product_example"] = ["/".join(min(products[d])[:2]) for d in rank.index]
    rank["fda_class"] = [" | ".join(sorted(classes[d])) for d in rank.index]
    rank.to_csv(OUT / "discovery_ranks.csv")
    sensitivity = []
    for name in ["covariate_sensitivity", *shifts.filter(like="omit_").columns]:
        line_scores = project(matrices, shifts[name])
        worst = np.minimum(line_scores[LINES[0]], line_scores[LINES[1]])
        sensitivity.extend(
            zip(
                drugs,
                [name] * len(drugs),
                worst,
                rankdata(-worst, method="min"),
                strict=True,
            )
        )
    pd.DataFrame(
        sensitivity, columns=["drug", "contrast", "lower_line", "rank"]
    ).to_csv(OUT / "donor_sensitivity.csv", index=False)
    experiments.to_csv(OUT / "experiments.csv", index=False)
    np.savetxt(
        OUT / "permutation_maxima.csv", maxima, header="maximum_lower_line", comments=""
    )

    tests = transfer() | {"atlas": shifts.atlas, "adams": shifts.adams}
    selected = rank[rank.selection != ""]
    subset = {
        line: matrix[[drugs.index(d) for d in selected.index]]
        for line, matrix in matrices.items()
    }
    records = []
    for name, direction in tests.items():
        scores = project(subset, direction.reindex(shifts.index))
        for line, values in scores.items():
            records.extend(
                zip(
                    selected.index,
                    [name] * len(selected),
                    [line] * len(selected),
                    values,
                    strict=True,
                )
            )
    transfer_scores = pd.DataFrame(
        records, columns=["drug", "contrast", "line", "score"]
    )
    transfer_scores.to_csv(OUT / "transfer.csv", index=False)
    er, labels = transfer_expression()
    er = er.reindex(shifts.index)
    groups = labels.set_index("donor").assign(
        group=lambda x: np.where(x.copd, "COPD", "control"), sample_wave="all"
    )
    ext_scores = project(matrices, tests["GSE171541"].reindex(shifts.index))
    ext_null = permutation_scores(matrices, er, groups)
    class_table = class_scores(
        drugs, classes, rank.loc[drugs, "lower_line"], null
    ).join(
        class_scores(
            drugs,
            classes,
            np.minimum(ext_scores[LINES[0]], ext_scores[LINES[1]]),
            ext_null,
        )[["auc", "familywise_p"]].add_prefix("transfer_")
    )
    class_table.to_csv(OUT / "classes.csv")
    summary = {
        "fda_snapshot": date,
        "marketed_ingredients": len(products),
        "discovery_drugs": len(rank),
        "qualifying_experiments": len(experiments),
        "permutations": len(maxima),
        "primary_genes": len(shifts),
        "transfer_genes": len(shifts.index.intersection(tests["GSE171541"].index)),
    }
    (OUT / "counts.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)
    print(selected.to_string())


if __name__ == "__main__":
    main()
