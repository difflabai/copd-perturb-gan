"""Repeat a frozen COPD profile check in two types of lung cells in GSE306429."""

import argparse
import hashlib
import io
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from mapping import HERE, ROOT, check_sources

PIN = "ca113616caae7619c12b9acb0ed47c8abcd0867c3932f02b6316a83db32d2644"
DMSO = "dmso"
TYPES = ("A549", "HBEC")
# These potential synonyms are shown separately and never treated as structure matches.
ALIASES = {
    "rapamycin": "sirolimus",
    "sunitinib malate": "sunitinib",
    "tg-101348": "fedratinib",
}


def field(d):
    if isinstance(d, h5py.Group):
        x = pd.Categorical.from_codes(
            d["codes"][:], categories=d["categories"].asstr()[:]
        )
        return np.asarray(x)
    return d.asstr()[:] if d.dtype.kind == "O" else d[:]


def extract(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("Wrong original archive")
    with h5py.File(path, "r") as f:
        o = pd.DataFrame({k: field(d) for k, d in f["obs"].items()})
        assert len(o) == 1737 and o.timepoint_hr.eq(24).all()
        listed = o.cell_id.isin(TYPES)
        genes = f["var/_index"].asstr()[:]
        assert len(genes) == len(set(genes)) == 13290
        raw = f["layers/counts"][:][listed].astype(float)
        norm = f["X"][:][listed].astype(float)
    assert (raw >= 0).all() and np.equal(raw, raw.astype(int)).all()
    x = o[listed].reset_index(names="archive_row")
    x["source"] = x.compound_name.str.lower()
    x["vehicle"] = x.source.eq(DMSO)
    x["total"] = raw.sum(1).astype(int)
    assert x.total.gt(0).all() and np.isfinite(norm).all()
    q = x.groupby("library_id")
    if not (
        q.vehicle.sum().eq(1).all()
        and q.plate.nunique().eq(1).all()
        and q.cell_id.nunique().eq(1).all()
        and q.replicate.nunique().eq(1).all()
    ):
        raise ValueError("Matched vehicle")
    x["matched_row"] = x.library_id.map(
        x[x.vehicle].set_index("library_id").archive_row
    )
    target = pd.read_csv(
        ROOT / "repurpose/contrasts.csv.gz",
        index_col="gene",
        float_precision="round_trip",
    )
    keep = target.index.intersection(genes, sort=False)
    assert len(keep) == 863 and target.index.is_unique
    axes = target.loc[keep]
    ix = pd.Index(genes).get_indexer(keep)
    assert (ix >= 0).all() and list(genes[ix]) == list(keep)
    data = x[
        [
            "archive_row",
            "source",
            "dose_uM",
            "cell_id",
            "plate",
            "replicate",
            "library_id",
            "well",
            "matched_row",
            "total",
        ]
    ].copy()
    for kind, matrix in (
        ("log", np.log2(1 + 1e6 * raw[:, ix] / x.total.to_numpy()[:, None])),
        ("archive", norm[:, ix]),
    ):
        values = pd.DataFrame(matrix, columns=keep)
        for comp, col in (("own", "library_id"), ("other", "plate")):
            controls = values.loc[x.vehicle].groupby(x.loc[x.vehicle, col]).mean()
            delta = matrix - controls.loc[x[col]].to_numpy()
            if comp == "own":
                assert np.allclose(delta[x.vehicle], 0)
            subset = (
                axes
                if kind == "log" and comp == "own"
                else axes[["direct", "separate"]]
            )
            for name, direction in subset.items():
                use = direction.notna()
                vec = direction[use].to_numpy()
                vec -= vec.mean()
                samples = delta[:, use.to_numpy()]
                samples -= samples.mean(1, keepdims=True)
                denom = np.linalg.norm(samples, axis=1) * np.linalg.norm(vec)
                if not np.all(denom[~x.vehicle] > 0):
                    raise ValueError("Empty signal")
                scores = np.divide(
                    -(samples @ vec),
                    denom,
                    out=np.full(len(x), np.nan),
                    where=denom > 0,
                )
                scores[x.vehicle] = np.nan
                data[f"{kind}_{comp}_{name}"] = scores
    return data


def summary(x):
    current = pd.read_csv(
        ROOT / "common_levels/current.csv", float_precision="round_trip"
    ).set_index("name")
    by_level = []
    for (name, dose, cell), t in x[x.source.ne(DMSO)].groupby(
        ["source", "dose_uM", "cell_id"]
    ):
        main = ALIASES.get(name, name)
        known = main in current.index
        refs = current.loc[main] if known else {}
        cap = refs.get("free_peak_min_uM", np.nan)
        complete = sorted(t.replicate) == [1, 2] and t.plate.nunique() == 2
        vals = t[["log_own_direct", "log_own_separate"]]
        smoker = t.filter(regex="^log_own_(followup|excluded|small)")
        assert smoker.shape[1] == 6
        by_level.append(
            {
                "source": name,
                "level": dose,
                "cell": cell,
                "key": refs.get("key", ""),
                "match": "alias" if name in ALIASES else "name" if known else "",
                "lab": refs.get("result", ""),
                "peak_low": cap,
                "within": int(dose <= cap) if np.isfinite(cap) else "",
                "records": len(t),
                "complete": int(complete),
                "direct": vals.iloc[:, 0].mean(),
                "pg": vals.iloc[:, 1].mean(),
                "direct_both": int(vals.iloc[:, 0].gt(0).all()) if complete else "",
                "pg_both": int(vals.iloc[:, 1].gt(0).all()) if complete else "",
                "positive": int(vals.gt(0).all().all()) if complete else "",
                "controls_and_normalization": int(
                    t.filter(regex="_(direct|separate)$").gt(0).all().all()
                )
                if complete
                else "",
                "smoking_min": int(smoker.gt(0).sum(axis=1).min()) if complete else "",
                "smoking_max": int(smoker.gt(0).sum(axis=1).max()) if complete else "",
            }
        )
    levels = pd.DataFrame(by_level)
    aligned = levels[levels.complete.eq(1)].pivot(
        index=["source", "level"], columns="cell", values="positive"
    )
    both = aligned.dropna().index
    pairs = []
    for n, g in levels[levels.match.eq("name")].groupby("source"):
        a = g[(g.within == 1) & g.set_index(["source", "level"]).index.isin(both)]
        ds = sorted(set(a.level), reverse=True)
        hi, lo = (
            (ds[0], next((d for d in ds if 2 * d <= ds[0]), None))
            if ds
            else (None, None)
        )
        pick = a[a.level.isin([hi, lo])].copy()
        item = {
            "source": n,
            "key": g.key.iloc[0],
            "lab": g.lab.iloc[0],
            "repeated_in_range": len(ds),
            "high": hi,
            "low": lo,
        }
        for c in TYPES:
            part = pick[pick.cell.eq(c)]
            item[c + "_all"] = int(part.positive.eq(1).all()) if lo else ""
        pairs.append(item)
    return levels, pd.DataFrame(pairs)


def save(df, filename, check):
    s = io.StringIO()
    df.to_csv(s, index=False, float_format="%.13g")
    out = HERE / filename
    if check:
        assert out.read_bytes() == s.getvalue().encode(), filename
    else:
        out.write_text(s.getvalue(), encoding="utf-8")


def run(args):
    check_sources()
    if args.archive:
        save(extract(args.archive), "airway.csv", args.check)
    x = pd.read_csv(HERE / "airway.csv", float_precision="round_trip")
    levels, pairs = summary(x)
    save(levels, "directions.csv", args.check)
    save(pairs, "airway_pairs.csv", args.check)
    print(
        "rows", len(x), "libraries", x.library_id.nunique(), "name matches", len(pairs)
    )
    print(pairs[pairs["high"].notna()].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--check", action="store_true")
    run(p.parse_args())
