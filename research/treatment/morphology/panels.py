"""Disease-specific training inputs. No bone transfer or glial confirmation labels."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from kernels import Panel

CUTOFF = np.array([0.30, 0.90, 0.80, 0.80, 0.80, 0.80])
OUTCOMES = {
    "copd": ["z05", "z5"],
    "alz": [
        "rescue",
        "neuron_rest",
        "astro_rest",
        "micro_rest",
        "astro_challenge",
        "micro_challenge",
    ],
    "osteo": ["alp"],
}
P38 = {"losmapimod", "neflamapimod"}


def target(disease, y):
    """Return score and dose, both over the leading axes of y."""
    if disease == "copd":
        return np.max(y, axis=-1), np.array([0.5, 5.0])[np.argmax(y, axis=-1)]
    if disease == "alz":
        return np.min(y - CUTOFF, axis=-1), np.ones(y.shape[:-1])
    return -y[..., 0], np.full(y.shape[:-1], np.nan)


def pivot(table, col, records):
    p = table.pivot(index="name", columns="um", values=col)
    return p.loc[records.name, [0.5, 5.0]].to_numpy(float)


def inputs(records, folder, disease, variant):
    observed = {}
    if disease == "copd":
        z = pd.read_csv(folder.parent / "airway/complete.csv")
        fit = records.series.eq("growth").to_numpy()
        y = np.full((len(fit), 2), np.nan)
        y[fit] = pivot(z, "z", records[fit])
        for old, new in [
            ("measured", "cellgemma_direct"),
            ("v17_current", "cellgemma_gan"),
        ]:
            value = pivot(z, old, records[fit])
            observed[new] = target(disease, value)
    elif disease == "alz":
        z = pd.read_csv(folder.parent / "glia/first.csv").set_index("code")
        old = pd.read_csv(folder.parent / "glia/forecasts.csv").set_index("code")
        fit = records.series.eq("neuron").to_numpy()
        y = z.reindex(records.number)[OUTCOMES[disease]].to_numpy(float)
        m = target(disease, y[fit])
        np.testing.assert_allclose(
            m[0], z.loc[records[fit].number, "margin"], atol=1e-8
        )
        observed["observed_rescue"] = (y[fit, 0], m[1])
        observed["observed_minimum"] = m
        if records[fit].number.isin(old.index).all():
            observed["tau_atp"] = (
                old.loc[records[fit].number, "tau_atp"].to_numpy(),
                m[1],
            )
    else:
        # Construct training responses strictly from the development rows.
        z = pd.read_csv(folder / "training.csv")
        if variant in ("low_line", "high_line"):
            sign = 1 if variant == "high_line" else -1
            z["alp"] += sign * z.obscured * 6 / 215.6
        reg = pd.read_csv(folder / "coverage.csv").query("series=='signaling'")
        z = z.merge(
            reg[["number", "key", "name"]].astype({"number": int}),
            on=["number", "name"],
            validate="1:1",
        )
        assert len(z) == 73
        fit = records.series.eq("signaling").to_numpy()
        y = np.full((len(fit), 1), np.nan)
        y[fit, 0] = z.groupby("key").alp.mean().loc[records[fit].key]
    assert np.isfinite(y[fit]).all()
    return fit, y, observed


@dataclass
class Study:
    disease: str
    folder: Path
    variant: str
    panel: Panel
    table: pd.DataFrame
    available: np.ndarray
    y: np.ndarray
    test: np.ndarray
    extra: dict

    @classmethod
    def load(cls, disease, folder, variant="main"):
        profiles = "seven" if variant == "seven" else "vectors"
        v = pd.read_csv(folder / (profiles + ".csv.gz"), index_col="jump")
        all_rows = pd.read_csv(
            folder / "coverage.csv", dtype={"number": str}, keep_default_na=False
        )
        all_rows = all_rows[
            all_rows.excluded.eq("") & all_rows.jump.isin(v.index)
        ].copy()
        all_rows.loc[all_rows.name == "", "name"] = all_rows.number
        focus = all_rows[all_rows.series == "comparison"]
        book = all_rows[all_rows.series != "comparison"].drop_duplicates("key")
        if variant == "exact":
            book = book[book.match.eq("exact")]
        if variant == "no_p38":
            book = book[~book.name.str.lower().isin(P38)]
        if variant == "tau_common":
            old = pd.read_csv(folder.parent / "glia/forecasts.csv")
            book = book[book.number.isin(old.code)]
        if variant == "unmentioned":
            book = book[~book.in_article]
        if variant == "lookup":
            if disease == "osteo":
                book = book[book.series == "signaling"]
            book = pd.concat([book, focus]).drop_duplicates("key")
        book = book.sort_values("key").reset_index(drop=True)
        panel = Panel.build(book, v)
        available, y, observed = inputs(book, folder, disease, variant)
        if variant == "lookup":
            test = book.key.isin(focus.key).to_numpy()
        elif disease == "osteo" and variant != "development":
            test = book.series.eq("epigenetic").to_numpy()
        else:
            test = available.copy()
        if disease == "osteo" and variant == "development":
            # Exclude all validation parents from even unsupervised grouping here.
            book = book.loc[available].reset_index(drop=True)
            panel = Panel.build(book, v)
            y = y[available]
            test = np.ones(len(book), bool)
            available = test.copy()
        if not np.array_equal(test, available):
            observed = {}
        assert not np.isfinite(y[~available]).any()
        assert not book.key.duplicated().any()
        assert test.sum() >= 5
        return cls(disease, folder, variant, panel, book, available, y, test, observed)
