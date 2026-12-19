"""Retrain on additional families, preserving the listed medicines as the test."""

import argparse
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd

import expanded_freeze as ef
import expanded_inputs as ei
import family_fit as ff
import gemma_features as gf
import matching_examples as mx
import matching_freeze as mf
import matching_inputs as mi
import matching_pairs as mp
import matching_search as ms
from common import HERE, PINS, fingerprint, load, publish, same
from gemma_inputs import LEVEL

OUT = ei.OUT / "training"
SEARCHES = ("rows", "pairs", "fitted")
PREVIOUS = mi.OUT


def authorize(d, all_studies=False):
    # Keep the outcome opens in both parts downstream of every prediction lock.
    for study in PINS:
        if all_studies or study == d:
            ef.frozen(study)
        else:
            f = ei.OUT / study / ef.TEST / "lock.json"
            if not f.exists():
                raise ValueError("Lock the complete test before using any new outcomes")


def lock(d):
    root = OUT / d
    files = [
        HERE / "expanded_training.py",
        HERE / "matching_examples.py",
        ei.OUT / d / ef.TEST / "lock.json",
        *[root / f"{s}.csv.gz" for s in mf.INPUTS],
        *[root / f"{s}.csv" for s in mf.SUMMARIES],
        root / mf.RECORD,
        root / mf.OUTPUT,
    ]
    return {
        "plan": ei.PLAN,
        "release": mf.pm.RELEASE,
        "wheel": mf.pm.WHEEL,
        "search": mf.prev.LINEAR,
        "hashes": {str(f.relative_to(HERE)): fingerprint(f) for f in files},
    }


@contextmanager
def expanded():
    # Reuse the exact same training, proposal selection and checkpoint checks.
    # Only the storage directory, lock and list of planned searches differ.
    with (
        patch.object(mi, "OUT", OUT),
        patch.object(mp, "OUT", OUT),
        patch.multiple(mf, OUT=OUT, lock=lock),
        patch.object(ms, "SEARCHES", SEARCHES),
    ):
        yield


def frozen(d):
    authorize(d)
    with expanded():
        return mf.frozen(d)


def add_rows(add, lines, levels):
    refs = gf.summarize(lines.assign(comparison="additional"))
    x = add[mi.FIELDS].merge(
        refs[[*LEVEL, "n", *gf.REFS]], on=[*LEVEL, "n"], how="left", validate="1:1"
    )
    y = levels.rename(columns={"first_direct": "first"})
    keys = [*LEVEL, "family", "plates"]
    x = x.merge(y[[*keys, *mi.TARGET[:2]]], on=keys, how="left", validate="1:1")
    x["label"] = x[mi.TARGET[:2]].min(axis=1, skipna=False)
    x["prior_n"] = 0
    if (
        not x[LEVEL].equals(add[LEVEL])
        or x.isna().any().any()
        or not np.isfinite(x[[*gf.REFS, *mi.TARGET]]).all().all()
        or x.fold.lt(0).any()
        or not x.sort_values(LEVEL, ignore_index=True).equals(x)
    ):
        raise ValueError("Incomplete or shuffled new measurements")
    return x


def panels(d, dev, add, lines, levels):
    earlier, design, old, prior, whole = mi.compare_panels(d)
    if not dev[list(earlier)].equals(earlier):
        raise ValueError("Previous training set changed")
    added = add_rows(add, lines, levels)
    allrows = pd.concat([earlier, added], ignore_index=True)
    metadata = pd.concat([design[mi.FIELDS], add[mi.FIELDS]], ignore_index=True)
    observed = pd.concat([whole, lines], ignore_index=True)
    if (
        not metadata.equals(allrows[mi.FIELDS])
        or observed.duplicated(gf.GROUP).any()
        or allrows.duplicated(LEVEL).any()
        or allrows.groupby("family").fold.nunique().max() != 1
        or not add.fold.equals(ei.folds(d, add))
    ):
        raise ValueError("Fold or line mismatch")
    return allrows, metadata, old, prior, observed


def prepare(d, check=False):
    authorize(d, True)
    dev, add, lines, before, extra = ef.inputs(d)
    levels = mx.measurement(d, add)
    combined = panels(d, dev, add, lines, levels)
    states = {k: np.vstack([before[k], extra[k]]) for k in gf.NETWORK}

    def aligned(study, t):
        if study != d or not t[mi.FIELDS].equals(combined[1]):
            raise ValueError("Prompt order drift")
        return states

    with (
        expanded(),
        patch.object(mi, "compare_panels", return_value=combined),
        patch.object(ff, "embeddings", side_effect=aligned),
    ):
        mi.run(d, check)
    original = load(PREVIOUS / d / "baseline.csv.gz")
    changed = load(OUT / d / "baseline.csv.gz")
    for col in ["Mean", "Median", *[c for c in original if c.endswith(" restored")]]:
        same(original[col], changed[col])
    previous = load(PREVIOUS / d / "coverage.csv.gz")
    current = load(OUT / d / "coverage.csv.gz")
    for col in previous:
        if col.startswith("full_"):
            if (previous[col] > current[col]).any():
                raise ValueError("Lost training support")
        elif not previous[col].equals(current[col]):
            raise ValueError("Original comparison changed")
    # The two source panels already store the line data. Join in a temporary directory.
    with TemporaryDirectory() as folder:
        path = Path(folder)
        publish(path / d / "lines.csv", combined[-1], False)
        with expanded(), patch.object(ff, "OUT", path):
            mp.run(d, check)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    p.add_argument("--directory", type=Path)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--fit", choices=SEARCHES)
    mode.add_argument("--freeze", action="store_true")
    p.add_argument("--seed", type=int, choices=mf.pm.SEEDS)
    a = p.parse_args()
    if a.prepare:
        if a.directory is not None or a.seed is not None:
            p.error("Unexpected fit argument")
        prepare(a.disease, a.check)
    else:
        authorize(a.disease, True)
        with expanded():
            if a.fit:
                if a.check or a.directory is None or a.seed is None:
                    p.error("Use an output directory and seed for each new fit")
                ms.run(a.disease, a.fit, a.seed, a.directory)
            else:
                if a.seed is not None:
                    p.error("Freeze all runs together")
                mf.run(a.disease, a.directory, a.check)


if __name__ == "__main__":
    main()
