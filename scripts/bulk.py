"""Smoking-exposed whole-lung disease contrast and held-out FEV1 prediction."""

import gzip
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW
from primary import geo_header
from sklearn.decomposition import PCA
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import Ridge
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


def section(path, marker, **kwargs):
    with gzip.open(path, "rt") as f:
        for line in f:
            if line.strip().lower() == marker:
                return pd.read_csv(f, sep="\t", comment="!", **kwargs)
    raise ValueError(f"Missing {marker} in {path}")


def read():
    path = RAW / "bulk.tsv.gz"
    header = geo_header(path)
    meta = pd.DataFrame(
        index=next(r[1:] for r in header if r[0] == "!Sample_geo_accession")
    )
    for r in header:
        if r[0] == "!Sample_characteristics_ch1":
            key = r[1].split(": ", 1)[0].lower()
            meta[key] = [v.split(": ", 1)[1] for v in r[1:]]
    assert meta["id"].is_unique
    meta["case"] = meta.copd.map({"case": 1, "cont": 0})
    meta["male"] = meta.sex.map({"M": 1, "F": 0})
    for k in ["age", "packyears", "fev1.pp"]:
        meta[k] = pd.to_numeric(meta[k], errors="coerce")
    meta = meta.dropna(subset=["age", "packyears", "fev1.pp", "case", "male"])
    expression = section(path, "!series_matrix_table_begin", index_col=0)
    probes = section(
        RAW / "GPL10558.annot.gz",
        "!platform_table_begin",
        usecols=["ID", "Gene symbol"],
    ).set_index("ID")["Gene symbol"]
    # Restrict to probes with one unambiguous gene and average probes within a gene.
    probes = probes[probes.fillna("").str.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\-]*")]
    expr = (
        expression.loc[:, meta.index].groupby(probes.reindex(expression.index)).mean()
    )
    if not np.isfinite(expr.values).all():
        raise ValueError("Unexpected missing expression")
    return expr, meta


def main():
    expr, meta = read()
    clinical = meta[["age", "male", "packyears"]].values.astype(float)
    design = np.column_stack([np.ones(len(meta)), meta.case, clinical])
    assert np.linalg.matrix_rank(design) == design.shape[1]
    adjusted = np.linalg.lstsq(design, expr.T.values, rcond=None)[0][1]
    pd.Series(adjusted, index=expr.index, name="bulk_adjusted").to_csv(
        PROCESSED / "bulk_signature.csv", index_label="gene"
    )
    y = meta["fev1.pp"].to_numpy()
    genes = expr.index.to_numpy(dtype=str)
    x = expr.T.values
    rows = []
    diagnostics = []
    tight_rows = []
    root = Path("models/fev1")
    root.mkdir(parents=True, exist_ok=True)
    for fold, (tr, te) in enumerate(
        StratifiedKFold(5, shuffle=True, random_state=2026).split(x, meta.case)
    ):
        panel = np.argsort(-np.var(x[tr], axis=0), kind="stable")[:128]
        scale = StandardScaler().fit(x[tr][:, panel])
        xs = scale.transform(x[:, panel])
        pca = PCA(n_components=8, svd_solver="full").fit(xs[tr])
        combined = np.column_stack([clinical, pca.transform(xs)])
        cs = StandardScaler().fit(combined[tr])
        feat = cs.transform(combined)
        ridge = Ridge(alpha=10).fit(feat[tr], y[tr])
        cov_only = Ridge(alpha=10).fit(feat[tr, :3], y[tr])
        sy = StandardScaler().fit(y[tr, None])
        yt = sy.transform(y[tr, None]).ravel()
        bag = []
        for seed in (11, 23, 37):
            setup = {
                "hidden_layer_sizes": (16,),
                "activation": "tanh",
                "solver": "lbfgs",
                "alpha": 5,
                "random_state": seed,
            }
            with warnings.catch_warnings(record=True) as original_warnings:
                warnings.simplefilter("always", ConvergenceWarning)
                net = MLPRegressor(**setup, max_iter=1000).fit(feat[tr], yt)
            with warnings.catch_warnings(record=True) as tight_warnings:
                warnings.simplefilter("always", ConvergenceWarning)
                tight = MLPRegressor(
                    **setup, max_iter=10000, max_fun=100000, tol=1e-8
                ).fit(feat[tr], yt)
            tight_pred = sy.inverse_transform(tight.predict(feat[te])[:, None]).ravel()
            for i, value in zip(te, tight_pred):
                tight_rows.append(
                    {
                        "fold": fold,
                        "seed": seed,
                        "gsm": meta.index[i],
                        "observed": y[i],
                        "prediction": value,
                    }
                )
            diagnostics.append(
                {
                    "fold": fold,
                    "seed": seed,
                    "iterations": net.n_iter_,
                    "tight_iterations": tight.n_iter_,
                    "original_loss": net.loss_,
                    "tight_loss": tight.loss_,
                    "original_warning": any(
                        issubclass(w.category, ConvergenceWarning)
                        for w in original_warnings
                    ),
                    "tight_warning": any(
                        issubclass(w.category, ConvergenceWarning)
                        for w in tight_warnings
                    ),
                    "heldout_max_abs_change": float(
                        np.max(
                            np.abs(
                                tight_pred
                                - sy.inverse_transform(
                                    net.predict(feat[te])[:, None]
                                ).ravel()
                            )
                        )
                    ),
                }
            )
            pred = sy.inverse_transform(net.predict(feat[te])[:, None]).ravel()
            bag.append(pred)
            np.savez(
                root / f"fold{fold}-seed{seed}.npz",
                genes=genes[panel],
                mean=scale.mean_,
                sd=scale.scale_,
                pca_mean=pca.mean_,
                axes=pca.components_,
                feature_mean=cs.mean_,
                feature_sd=cs.scale_,
                y_mean=sy.mean_,
                y_sd=sy.scale_,
                w1=net.coefs_[0],
                b1=net.intercepts_[0],
                w2=net.coefs_[1],
                b2=net.intercepts_[1],
                training=meta.index[tr].to_numpy(dtype=str),
            )
        for arm, pred in {
            "neural_ensemble": np.mean(bag, axis=0),
            "ridge": ridge.predict(feat[te]),
            "clinical_only": cov_only.predict(feat[te, :3]),
            "training_mean": np.repeat(y[tr].mean(), len(te)),
        }.items():
            for i, v in zip(te, pred):
                rows.append(
                    {
                        "fold": fold,
                        "gsm": meta.index[i],
                        "group": meta.copd.iloc[i],
                        "observed": y[i],
                        "arm": arm,
                        "prediction": v,
                    }
                )
    pd.DataFrame(diagnostics).to_csv("results/fev1_convergence.csv", index=False)
    pd.DataFrame(tight_rows).to_csv("results/fev1_tight_predictions.csv", index=False)
    scores = pd.DataFrame(rows)
    scores["absolute_error"] = (scores.prediction - scores.observed).abs()
    scores.to_csv("results/fev1_predictions.csv", index=False)
    by_group = scores.groupby(["arm", "group"]).absolute_error.mean().unstack()
    by_group["overall"] = scores.groupby("arm").absolute_error.mean()
    by_group.sort_values("overall").to_csv("results/fev1_mae.csv")
    print(by_group)


if __name__ == "__main__":
    main()
