"""Independent cellular growth checks for held RNA responses. See DOSE_PLAN.md."""

import argparse
import functools
import hashlib
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import RDLogger
from scipy.stats import rankdata

import growth
from enrol import PROJECTS, loaded, place, save
from viability import local, resolve_field

ZIP = "https://d1hp0ufb0xxisr.cloudfront.net/CTD2/Broad/CTRPv2.0_2015_ctd2_ExpandedDataset.zip"
FILES = {
    "archive.zip": "8f62b3b5ed70cfd367cf52ce0a99884dd0a674d1a8c301474b707648689bdee3",
    "20237757": "a358beb9efbc96b3d777cbb0212e4cd724080f17970d241627ccd17855d21939",
    "20237763": "9d0d1fb4faa87a63cd84965ec5e2b55a9df5680520a41b029abb679cfd4384f7",
    "20237769": "b93436b5f4bcf5fd14589697be4ca8f99ffd99d639223080380bc514c3718d27",
    "20238123": "ed453e2bbaecff26cf923d8a69290f2c18fd7488d5a7d6903821980e6d49c99d",
}
COUNTS = {"copd": 256, "osteo": 109, "alz": 78}
CTRP = (0.5, 1.0, 2.5, 10.0)
PRISM = (0.15625, 0.625, 2.5, 10.0)
A549 = growth.A549
THP1 = "THP1"
UNKNOWN = np.nan


def verify(root, fetch):
    for name, digest in FILES.items():
        p = root / name
        if fetch and not p.exists():
            url = (
                ZIP
                if name == "archive.zip"
                else "https://ndownloader.figshare.com/files/" + name
            )
            p.parent.mkdir(exist_ok=True, parents=True)
            tmp = p.with_name(name + ".partial")
            with (
                urllib.request.urlopen(url, timeout=500) as response,
                tmp.open("wb") as f,
            ):
                while data := response.read(2**20):
                    f.write(data)
            with tmp.open("rb") as fh:
                if hashlib.file_digest(fh, "sha256").hexdigest() != digest:
                    raise ValueError("Incorrect download " + name)
            tmp.replace(p)
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Incorrect source " + name)


def held(d):
    p = loaded(d)
    p = p[p.test].copy()
    obs = pd.read_csv(place(d) / "observed.csv", float_precision="round_trip")
    if len(obs) != COUNTS[d] or set(obs.key) != set(p.key) or not obs.key.is_unique:
        raise ValueError("Panel changed")
    return obs.merge(p[["key", "inchikey"]], on="key", validate="1:1")


def attach(source, parents):
    """Always require full keys. Connectivity-only rows are labeled for sensitivity."""
    left = source.copy()
    left["connection"] = left.structure.str[:14]
    right = parents.copy()
    right["connection"] = right.inchikey.str[:14]
    if (
        not right.inchikey.is_unique
        or not right.key.is_unique
        or left.connection.eq("").any()
    ):
        raise ValueError("Unresolved identities")
    exact = left.merge(right, on="connection")
    unique = ~right.connection.duplicated(keep=False)
    by_id = left.groupby("connection").structure.nunique()
    exact["identity"] = np.where(
        exact.structure == exact.inchikey, "full", "connectivity only"
    )
    return exact.loc[
        exact.identity.eq("full")
        | (
            exact.connection.isin(right.connection[unique])
            & exact.connection.map(by_id).eq(1)
        )
    ].copy()


def structures(metadata, field):
    cache = functools.lru_cache(None)(resolve_field)
    RDLogger.DisableLog("rdApp.*")
    try:
        m = metadata.copy()
        m["structure"] = [cache(s)[0] for s in m[field]]
    finally:
        RDLogger.EnableLog("rdApp.*")
    return m.loc[m.structure.ne("")].copy()


def nearest(values, dose):
    if not values.cpd_conc_umol.gt(0).all():
        raise ValueError("Nonpositive test dose")
    cols = ["experiment_id", "master_cpd_id"]
    dist = np.abs(np.log2(values.cpd_conc_umol / dose))
    out = values.loc[dist.le(0.5 + 1e-12)].copy()
    out["dist"] = dist.loc[out.index].round(12)
    return out.sort_values(["dist", "cpd_conc_umol"], kind="stable").drop_duplicates(
        cols
    )


def ctrp(root, parents):
    with zipfile.ZipFile(root / "archive.zip") as z:

        def read(kind, usecols=None):
            with z.open(f"v20.{kind}.txt") as f:
                return pd.read_csv(f, sep="\t", keep_default_na=False, usecols=usecols)

        drugs = read("meta.per_compound")
        cells = read("meta.per_cell_line")
        assays = read("meta.per_experiment")
        e = assays[assays.snp_fp_status.eq("SNP-matched-reference")]
        if (len(drugs), len(cells), len(assays), len(e)) != (545, 1107, 1061, 915):
            raise ValueError("Unknown CTRP metadata")
        # One experiment can list multiple transfer dates. Only identity and QC enter the assay join.
        ident = assays[
            ["experiment_id", "master_ccl_id", "snp_fp_status"]
        ].drop_duplicates()
        if len(ident) != 907 or not ident.experiment_id.is_unique:
            raise ValueError("Conflicting experiment identities")
        e = ident[ident.snp_fp_status.eq("SNP-matched-reference")]
        if len(e) != 770:
            raise ValueError("Unexpected count after date collapse")
        ids = cells.set_index("master_ccl_id", verify_integrity=True).ccl_name
        if ids[35] != "A549" or ids[1201] != "THP1" or not e.experiment_id.is_unique:
            raise ValueError("Inconsistent identity")
        m = attach(structures(drugs, "cpd_smiles"), parents)
        values = read(
            "data.per_cpd_post_qc",
            ["experiment_id", "cpd_avg_pv", "master_cpd_id", "cpd_conc_umol"],
        )
    if (
        len(values) != 6171005
        or values.duplicated(["master_cpd_id", "experiment_id", "cpd_conc_umol"]).any()
        or not np.isfinite(values.to_numpy()).all()
    ):
        raise ValueError("CTRP measured data")
    where = values.master_cpd_id.isin(m.master_cpd_id) & values.experiment_id.isin(
        e.experiment_id
    )
    v = values[where].copy()
    v["line"] = v.experiment_id.map(e.set_index("experiment_id").master_ccl_id)
    if v.line.isna().any() or not v.line.isin(ids.index).all():
        raise ValueError("Missing experiment line")
    v = v.merge(
        m[["key", "master_cpd_id", "identity"]], on="master_cpd_id", validate="m:1"
    )
    link = m[
        [
            "key",
            "identity",
            "structure",
            "cpd_name",
            "master_cpd_id",
            "broad_cpd_id",
            "source_name",
            "source_catalog_id",
        ]
    ].sort_values(["key", "master_cpd_id"])
    rows = []
    for dose in CTRP:
        a = nearest(v, dose)
        for (key, identity), g in a.groupby(["key", "identity"]):
            q = g.groupby("line").cpd_avg_pv.median()
            rows.append(row(key, identity, "CTRP", dose, q, g.cpd_conc_umol, 35, 1201))
    return link, rows


def row(key, identity, screen, dose, signals, levels, lung, mono=None):
    x = signals.dropna()
    if not x.index.is_unique or not np.isfinite(x).all():
        raise ValueError("Unusable cell signals")
    return {
        "key": key,
        "identity": identity,
        "screen": screen,
        "anchor": dose,
        "low": float(levels.min()),
        "high": float(levels.max()),
        "observations": len(levels),
        "lines": len(x),
        "panel": x.median() if len(x) >= 100 else UNKNOWN,
        "A549": x.get(lung, UNKNOWN),
        "THP1": x.get(mono, UNKNOWN),
    }


def preferred(columns):
    if not columns.column_name.is_unique:
        raise ValueError("Repeated treatment")
    redo = columns.screen_id.eq("MTS010")
    return columns[redo] if redo.any() else columns, columns[
        ~redo
    ] if redo.any() else columns.iloc[:0]


def keep_cells(x, cells):
    names = x.index.str.removesuffix("_FAILED_STR")
    failed = x.index.str.endswith("_FAILED_STR")
    flags = cells.set_index("row_name", verify_integrity=True).passed_str_profiling
    if (
        not x.index.is_unique
        or not names.is_unique
        or not names.isin(flags.index).all()
    ):
        raise ValueError("Unknown PRISM line")
    if not np.array_equal(flags.loc[names], np.where(failed, "FALSE", "TRUE")):
        raise ValueError("Conflicting STR designation")
    return x.loc[~failed]


def prism(root, parents):
    m = pd.read_csv(root / "20237763", keep_default_na=False)
    cells = pd.read_csv(root / "20237769", keep_default_na=False)
    x = pd.read_csv(root / "20237757", index_col=0, float_precision="round_trip")
    if (
        x.shape != (489, 13008)
        or not x.columns.is_unique
        or not m.column_name.is_unique
        or set(x.columns) != set(m.column_name)
    ):
        raise ValueError("PRISM secondary columns")
    x = keep_cells(x, cells)
    if (
        len(x) != 481
        or cells.loc[cells.row_name.eq(A549), "ccle_name"].tolist() != ["A549_LUNG"]
        or A549 not in x.index
        or np.isinf(x.to_numpy()).any()
    ):
        raise ValueError("PRISM secondary samples")
    m = attach(structures(m, "smiles"), parents)
    m = m[m.identity.eq("full")]
    rows = []
    links = []
    for dose in PRISM:
        b = m[np.isclose(m.dose, dose, rtol=0.001, atol=0)]
        for key, a in b.groupby("key"):
            for screen, g in zip(
                ("PRISM secondary", "PRISM old"), preferred(a), strict=True
            ):
                if g.empty:
                    continue
                q = np.exp2(x[g.column_name].median(axis=1))
                rows.append(row(key, "full", screen, dose, q, g.dose, A549))
                links.extend(
                    {"key": key, "screen": screen, "dose": level, "column_name": col}
                    for col, level in zip(g.column_name, g.dose, strict=True)
                )
    return pd.DataFrame(links), rows


def original(panels):
    x = growth.matrix()
    cells = pd.read_csv(local("18"), keep_default_na=False, dtype=str).set_index(
        "row_name"
    )
    keep = cells.passed_str_profiling.eq("TRUE").reindex(x.index)
    if keep.sum() != 568 or keep.isna().any():
        raise ValueError("Primary identity")
    res = []
    for d, t in panels.items():
        y = growth.profiles(d, t.key, x.loc[keep])
        orig = t.set_index("key")
        a = pd.DataFrame(
            {
                "key": y.index,
                "unchanged": y.growth.eq(orig.growth),
                "initial": orig.growth,
                "filtered": y.growth,
                "str_lines": y.lines,
                "str_median_log2": y.median_log2,
                "study": d,
            }
        )
        res.append(a.reset_index(drop=True))
    return pd.concat(res, ignore_index=True)


def midrank(weights, vals):
    # Weighted average ranks including ties for a whole-family resample.
    levels, ix = np.unique(vals, return_inverse=True)
    counts = np.zeros((len(weights), len(levels)))
    for j, k in enumerate(ix):
        counts[:, k] += weights[:, j]
    return (counts.cumsum(axis=1) - counts / 2)[:, ix]


def association(sub, n=2000):
    t = sub.dropna(subset=["rna", "signal"])
    names, index = np.unique(t.family, return_inverse=True)
    info = {
        "measured": len(t),
        "families": len(names),
        "hits": t.hit.sum(),
        "under_half": t.signal.le(0.5).sum(),
        "hits_under_half": (t.hit & t.signal.le(0.5)).sum(),
        "under_80": t.signal.le(0.8).sum(),
        "hits_under_80": (t.hit & t.signal.le(0.8)).sum(),
    }
    if len(names) < 20 or t.rna.nunique() < 2 or t.signal.nunique() < 2:
        return dict(**info, rho=UNKNOWN, q025=UNKNOWN, q975=UNKNOWN, draws=0)
    rng = np.random.default_rng(731)
    sample = rng.integers(len(names), size=(n, len(names)))
    counts = np.zeros((n + 1, len(names)), dtype=float)
    counts[0, :] = 1
    np.add.at(counts, (np.arange(1, n + 1)[:, None], sample), 1)
    weights = counts[:, index]
    center = weights.sum(axis=1, keepdims=True) / 2
    a = midrank(weights, t.rna.to_numpy()) - center
    b = midrank(weights, -t.signal.to_numpy()) - center
    num = (a * b * weights).sum(axis=1)
    den = np.sqrt((a * a * weights).sum(axis=1) * (b * b * weights).sum(axis=1))
    corr = np.divide(num, den, where=den > 0, out=np.full_like(num, UNKNOWN))
    direct = np.corrcoef(rankdata(t.rna), rankdata(-t.signal))[0, 1]
    np.testing.assert_allclose(direct, corr[0], rtol=0, atol=1e-12)
    ok = corr[1:][np.isfinite(corr[1:])]
    low, high = np.quantile(ok, [0.025, 0.975])
    return dict(**info, rho=corr[0], q025=low, q975=high, draws=len(ok))


def gate(x):
    vals = np.asarray(x, dtype=float)
    if np.any(vals <= 0.80):
        return "drop"
    if not np.isfinite(vals).all():
        return "incomplete"
    return "advance to function"


def summarise(d, t, measurements):
    line = {"copd": "A549", "osteo": "THP1", "alz": None}[d]
    rows = []
    use = t.set_index("key")
    primary = pd.DataFrame(index=use.index)
    primary["A549"] = np.exp2(use.A549_log2)
    primary["panel"] = np.exp2(use.median_log2.where(use.lines.ge(100)))
    control = {}

    def trace(z, screen, dose, output, which):
        signal = z[output].reindex(use.index)
        target = use[which]
        a = pd.DataFrame(
            {
                "family": use.family,
                "rna": target,
                "hit": use[which + "_outcome"].eq("pass"),
                "signal": signal,
            }
        )
        rows.append(
            dict(
                study=d,
                screen=screen,
                dose=dose,
                summary=output,
                rna=which,
                parents=len(a),
                known_rna=target.notna().sum(),
                known_growth=signal.notna().sum(),
                **association(a),
            )
        )

    for out in ["panel", "A549"] if d == "copd" else ["panel"]:
        trace(primary, "PRISM primary", 2.5, out, "target")
    for study, anchors in [("CTRP", CTRP), ("PRISM secondary", PRISM)]:
        for dose in anchors:
            z = measurements.loc[
                (measurements.screen == study)
                & (measurements.anchor == dose)
                & (measurements.identity == "full")
            ].set_index("key", verify_integrity=True)
            control[study, dose] = z
            for output in ["panel"] + (
                [line] if line and (line == "A549" or study == "CTRP") else []
            ):
                trace(z, study, dose, output, "target")
                if (study == "CTRP" and dose == 1) or (
                    study == "PRISM secondary" and dose in (0.625, 2.5)
                ):
                    trace(z, study, dose, output, "lower")
    passed = []
    for key, a in use.loc[use.supported].iterrows():
        checks = {}
        for study, dose, label in [
            ("CTRP", 1, "ctrp_1"),
            ("PRISM secondary", 0.625, "secondary_0.625"),
            ("PRISM secondary", 2.5, "secondary_2.5"),
        ]:
            z = control[study, dose]
            for out in ["panel"] + (
                [line] if line and (line == "A549" or study == "CTRP") else []
            ):
                checks[f"{label}_{out}"] = z[out].get(key, UNKNOWN)
        if line is None:
            checks["missing_NPC"] = UNKNOWN
        values = list(checks.values())
        passed.append(
            dict(
                study=d,
                key=key,
                name=a["name"],
                growth=a.growth,
                **checks,
                required=len(values),
                known=np.isfinite(values).sum(),
                decision=gate(values),
            )
        )
    return rows, passed


def main(root, write, fetch):
    verify(root, fetch)
    panels = {d: held(d) for d in PROJECTS}
    parents = pd.concat(
        [t[["key", "inchikey"]] for t in panels.values()], ignore_index=True
    ).drop_duplicates()
    folder = place("copd") / "dose"
    primary = original(panels)
    print("primary STR changes", len(primary.loc[~primary.unchanged]))
    save(folder / "identity.csv", primary, write)
    link, a = ctrp(root, parents)
    other, b = prism(root, parents)
    z = pd.DataFrame(a + b).sort_values(["key", "screen", "anchor"])
    if z.duplicated(["key", "screen", "anchor"]).any():
        raise ValueError("Ambiguous dose")
    save(folder / "ctrp_links.csv", link, write)
    save(folder / "secondary_links.csv", other, write)
    save(folder / "measured.csv", z, write)
    rows, report = [], []
    for d, t in panels.items():
        rr, pp = summarise(d, t, z)
        rows.extend(rr)
        report.extend(pp)
    report = pd.DataFrame(report)
    if len(report) != 8:
        raise ValueError("Different two-dose hits")
    save(folder / "associations.csv", pd.DataFrame(rows), write)
    save(folder / "decision.csv", report, write)
    print(report.round(3).to_string(index=False))
    details = z[z.key.isin(report.key)]
    save(folder / "two_doses.csv", details, write)
    print(details.loc[details.key.eq("CHEMBL1091644")].round(3).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--download", action="store_true")
    args = cli.parse_args()
    main(args.root, args.write, args.download)
