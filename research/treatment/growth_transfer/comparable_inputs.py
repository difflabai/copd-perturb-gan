"""Compare original coding with explicit assay identity and real training rows."""

import argparse
import hashlib
import os

import numpy as np
import pandas as pd

import comparable_data as data
import model as old
from comparable_data import KEY, OUT, read, save

SEEDS = old.SEEDS
COMP = old.COMP
PANELS = ("earlier", "distinct", "matched", "disjoint")
FRACTIONS = old.FRACTIONS


def sizes(panel):
    return [100] if panel == "disjoint" else list(FRACTIONS)


def setup(panel):
    orig, new, query = data.inputs()
    train = orig.copy()
    if panel in ("matched", "disjoint"):
        extra = new[new.panel.eq(panel) & new.warning.notna()]
        train = pd.concat([orig, extra[orig.columns]], ignore_index=True)
    if not train.warning.eq(train.ptc.lt(80)).all() or train.duplicated(KEY).any():
        raise ValueError("Training target")

    # Carry the original assignment through to the plate sensitivity even if a
    # removed scan leaves a family with no more training observations.
    def order(label):
        return hashlib.sha256(("transfer-20261216|" + label).encode()).hexdigest()

    existing = sorted(orig.family.unique(), key=order)
    add = sorted(set(new.family) - set(existing), key=order)
    if (len(existing), len(add)) != (152, 3):
        raise ValueError("Unexpected families")
    ids = existing + add if panel in ("matched", "disjoint") else existing
    t = pd.concat([train.assign(test="dev"), query], ignore_index=True)
    t["order"] = (
        t.family.map(dict(zip(ids, range(len(ids)), strict=True)))
        .fillna(-1)
        .astype(int)
    )
    t["cv"] = np.where(t.order.ge(0), t.order % 5, -1)
    if not t.cv.eq(-1).equals(t.warning.isna()) or t.duplicated(KEY).any():
        raise ValueError("Family or test leakage")
    earlier = old.getdata()
    pd.testing.assert_frame_equal(
        earlier[["key", "order", "cv"]],
        t.loc[
            ~t.source.str.startswith("GDSC1")
            & ~(t.source.str.startswith("GDSC") & t.test.eq("dev")),
            ["key", "order", "cv"],
        ].reset_index(drop=True),
    )
    return t, len(ids)


def features(t, panel):
    x, same = old.tabular(t)
    if panel != "earlier":
        tag = t.source.str.extract(
            r"^(GDSC[12]-[^-]+-[^-]+)-NC-[01]-\d+$", expand=False
        )
        codes = ["GDSC1-a-3", "GDSC1-s-3", "GDSC1-s-NA", "GDSC2-Glo-4"]
        if not t.source.str.startswith("GDSC").equals(tag.notna()) or set(
            tag.dropna()
        ) - set(codes):
            raise ValueError("Unexpected source")
        ext = pd.DataFrame(
            {
                "Sanger": tag.notna().astype(int),
                **{k: tag.eq(k).astype(int) for k in codes},
            }
        )
        x = pd.concat([x, ext], axis=1)
        same = [*same, *ext.columns]
    return x, same


def components(t, n, panel, frac):
    x, same = features(t, panel)
    key = pd.Index(sorted(t.key.unique()))
    z = old.vector_data(key)
    ix = key.get_indexer(t.key)
    train = np.flatnonzero(t.cv.ge(0) & t.order.lt(round(n * frac / 100)))
    test = np.flatnonzero(t.cv.eq(-1))
    union = np.r_[train, test]
    a = np.full((len(t), 16), np.nan)
    facts = []
    for cv in range(6):
        if cv < 5:
            keep = t.cv.to_numpy()[train] == cv
            tr, te = train[~keep], train[keep]
        else:
            tr, te = train, test
        if set(t.family.iloc[tr]) & set(t.family.iloc[te]) or not len(te):
            raise ValueError("Invalid fold")
        a[te] = old.fit(t, tr, te, z, ix, x, same)
        audit = t.iloc[tr]
        facts.append(
            {
                "panel": panel,
                "percent": frac,
                "fold": cv,
                "rows": len(tr),
                "drugs": audit.key.nunique(),
                "families": audit.family.nunique(),
                "held_rows": len(te),
                "held_families": t.family.iloc[te].nunique(),
                "warnings": int(audit.warning.sum()),
                "gdsc1": int(audit.source.str.startswith("GDSC1").sum()),
                "gdsc2": int(audit.source.str.startswith("GDSC2").sum()),
            }
        )
    if not np.isfinite(a[union]).all() or (a[union] < 0).any() or (a[union] > 1).any():
        raise ValueError("Missing or invalid probability")
    part = t.iloc[union][["test", *KEY]].reset_index(drop=True)
    part[COMP] = a[union]
    if panel == "earlier":
        original = read(f"components_{frac}.csv.gz")
        q = part[part.test.ne(data.OTHER)]
        pd.testing.assert_frame_equal(
            original[["test", *KEY]], q[["test", *KEY]], check_exact=True
        )
        delta = np.abs(q[COMP].to_numpy() - original[COMP].to_numpy())
        print("Largest difference in original 16 inputs", delta.max(), flush=True)
        if np.max(delta) > 1e-10:
            raise ValueError("Original inputs no longer reproduce")
        part.loc[q.index, COMP] = original[COMP].to_numpy()
    return part, pd.DataFrame(facts)


def source(panel, frac):
    t, n = setup(panel)
    src = read(OUT / panel / f"inputs_{frac}.csv.gz")
    query = src.merge(t, on=["test", *KEY], how="left", validate="1:1", indicator=True)
    if (
        not query.pop("_merge").eq("both").all()
        or not np.isfinite(query[COMP].to_numpy()).all()
    ):
        raise ValueError("Misaligned test")
    rows = query[query.test.eq("dev")].reset_index(drop=True)
    cases = query[query.test.ne("dev")].reset_index(drop=True)
    keys = t.loc[(t.cv >= 0) & (t.order < round(n * frac / 100)), KEY].reset_index(
        drop=True
    )
    if (
        not keys.equals(rows[KEY])
        or cases.warning.notna().any()
        or not cases.cv.eq(-1).all()
        or len(cases) != 1505
    ):
        raise ValueError("Unexpected training or label")
    return rows, cases


def run(panel, check):
    t, n = setup(panel)
    root = OUT / panel
    save(
        root / "folds.csv",
        t[["key", "family", "role", "order", "cv"]].drop_duplicates("key"),
        check,
    )
    history = []
    for frac in sizes(panel):
        part, facts = components(t, n, panel, frac)
        save(root / f"inputs_{frac}.csv.gz", part, check)
        history.append(facts)
        source(panel, frac)
        print(panel, frac, len(part) - 1505, "training labels", flush=True)
    save(root / "coverage.csv", pd.concat(history, ignore_index=True), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=PANELS)
    p.add_argument("--check", action="store_true")
    opt = p.parse_args()
    if os.environ.get("MKL_CBWR") != "COMPATIBLE":
        raise ValueError("Use the registered CPU mode")
    run(opt.panel, opt.check)
