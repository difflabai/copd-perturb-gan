"""GEO whole lung comparison. Fit transformations on training people only."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.decomposition import PCA
from sklearn.model_selection import StratifiedKFold

from control_v21 import serialized
from refit_inputs import restore
from v17 import HERE, Space

ROOT = HERE / "lung"
STUDY = "GSE76925"
FIRST = "GPL14550"
SECOND = "GPL6480"
EXTERNAL = (FIRST, SECOND)
COHORTS = (STUDY, *EXTERNAL)
N = {STUDY: (40, 111), FIRST: (54, 125), SECOND: (9, 66)}
LABEL = "Chronic Obstructive Lung Disease"
SMOKE = "2-Ever (>100)"
SEED = 20261219
FOLDS = tuple(f"fold{n}" for n in range(3))
PIN = "e3e516c8a76f6ff927efad7e086fc37ccbc3ce54"


def check_folder(folder):
    if folder.resolve().is_relative_to(HERE.parents[2]):
        raise ValueError("Keep participant data outside git")
    folder.mkdir(parents=True, exist_ok=True)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(x):
    a = np.asarray(x)
    if a.dtype.hasobject:
        raise ValueError("Cannot hash object data")
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def save(path, content, check):
    if check:
        if path.read_bytes() != content:
            raise ValueError(f"Unexpected {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def encode(x):
    return (json.dumps(x, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def samples(rows):
    # Key order is different between individuals. Never take the key from
    # the first column and assume it applies to all subjects on a row.
    fields = {}
    traits = []
    for row in rows:
        if not row:
            continue
        if row[0] == "!series_matrix_table_begin":
            break
        if row[0] in ("!Sample_title", "!Sample_geo_accession"):
            if row[0] in fields:
                raise ValueError("Repeated header")
            fields[row[0]] = row[1:]
        if row[0] == "!Sample_characteristics_ch1":
            traits.append(row[1:])
    ids = fields["!Sample_geo_accession"]
    if not ids or len(ids) != len(set(ids)) or len(fields["!Sample_title"]) != len(ids):
        raise ValueError("Sample code is missing or repeated")
    meta = []
    for name, accession, items in zip(
        fields["!Sample_title"], ids, zip(*traits, strict=True), strict=True
    ):
        record = {"title": name, "sample": accession}
        for line in items:
            if not line.strip():
                continue
            key, sep, value = line.partition(": ")
            key = key.strip().lower()
            if not sep or key in record:
                raise ValueError("Missing or duplicate characteristic")
            record[key] = value.strip()
        meta.append(record)
    return pd.DataFrame(meta).set_index("sample", verify_integrity=True)


def included(x, source):
    if source == STUDY:
        ids = x.id
        group = x.copd.map({"case": 1, "cont": 0})
        sex = x.sex.map({"M": 1, "F": 0})
        stage = pd.Series(np.where(group.eq(1), 34, 0), index=x.index)
        fev = x["fev1.pp"]
        pack = x.packyears
    else:
        ids = x.title.str.extract(r"^LT(\d{6})", expand=False)
        group = x["disease state"].map({LABEL: 1, "Control": 0})
        sex = x.sex.map({"1-Male": 1, "2-Female": 0})
        stage = x["gold stage"].str.extract(r"^([0-4])-", expand=False)
        fev = x["%predicted fev1 (pre-bd)"]
        pack = pd.Series(np.nan, index=x.index)
        group = group.where(x["smoker?"].eq(SMOKE))
    if ids.isna().any() or not ids.is_unique:
        raise ValueError("Expected one entry per participant")
    keep = group.notna()
    q = (
        pd.DataFrame(
            {
                "label": group,
                "male": sex,
                "age": x.age,
                "stage": stage,
                "fev": fev,
                "pack": pack,
            }
        )
        .loc[keep]
        .copy()
    )
    for k in q:
        q[k] = pd.to_numeric(q[k].replace({"NA": np.nan, "": np.nan}), errors="raise")
    if (
        q[["label", "male", "age"]].isna().any().any()
        or (q.isna().any().any() and source == STUDY)
        or not q.age.between(18, 110).all()
        or (q.fev.dropna() <= 0).any()
        or not q.male.isin([0, 1]).all()
    ):
        raise ValueError("Invalid phenotype")
    q["label"] = q.label.astype(int)
    if tuple(np.bincount(q.label)) != N[source]:
        raise ValueError("Changed cohort or eligibility")
    if source != STUDY and (q.loc[q.label.eq(0), "stage"] != 0).any():
        raise ValueError("Unexpected control")
    return q, ids


def annotation(path):
    op = gzip.open if path.suffix == ".gz" else open
    lines = []
    with op(path, "rt", encoding="utf-8", errors="strict") as f:
        for line in f:
            if line.strip().lower() == "!platform_table_begin":
                break
        for line in f:
            if line.strip().lower() == "!platform_table_end":
                break
            lines.append(line)
        else:
            raise ValueError("Missing annotation terminator")
    label = "GENE_SYMBOL" if path.suffix == ".soft" else "Gene symbol"
    table = pd.read_csv(
        io.StringIO("".join(lines)),
        sep="\t",
        index_col="ID",
        usecols=["ID", label],
        keep_default_na=False,
        quoting=csv.QUOTE_NONE,
    )
    # GEO's own annotation files may quote the strings.
    symbols = table[label].str.strip('"')
    symbols.index = symbols.index.astype(str).str.strip('"')
    if not symbols.index.is_unique:
        raise ValueError("Ambiguous probes")
    return symbols[symbols.str.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\-]*")]


def read(matrix, platform, source):
    probes = annotation(platform)
    with gzip.open(matrix, "rt", newline="") as f:
        header = samples(csv.reader(f, delimiter="\t"))
        meta, ids = included(header, source)
        x = pd.read_csv(f, sep="\t", index_col=0, comment="!")
    if not x.index.is_unique or list(x.columns) != header.index.tolist():
        raise ValueError("Sample or probe mismatch")
    symbols = probes.reindex(x.index)
    panel = x.loc[:, meta.index]
    if not np.isfinite(panel.to_numpy()).all():
        raise ValueError("Incomplete measurements")
    frame = panel.groupby(symbols).mean().T
    if not frame.index.equals(meta.index) or not frame.columns.is_unique:
        raise ValueError("Lost samples during symbol assignment")
    return (
        frame,
        meta,
        set(ids),
        {
            "source": source,
            "arrays": len(ids),
            "retained": len(meta),
            "probes": len(x),
            "mapped": int(symbols.notna().sum()),
            "genes": len(frame.columns),
        },
    )


def table(raw, other):
    files = {}
    for rec in pd.read_csv(HERE / "lung_sources.csv").itertuples():
        path = (
            raw if rec.file in ("bulk.tsv.gz", "GPL10558.annot.gz") else other
        ) / rec.file
        if sha(path) != rec.sha256:
            raise ValueError("Source changed " + rec.file)
        files[rec.file] = path
    x = {}
    m = {}
    seen = set()
    info = []
    for study in COHORTS:
        matrix = (
            "bulk.tsv.gz"
            if study == STUDY
            else f"GSE47460-{study}_series_matrix.txt.gz"
        )
        labels = {
            STUDY: "GPL10558.annot.gz",
            FIRST: "GPL14550.soft",
            SECOND: "GPL6480.annot.gz",
        }[study]
        x[study], m[study], ids, record = read(files[matrix], files[labels], study)
        if study in EXTERNAL:
            if seen & ids:
                raise ValueError("Repeat participant across the two platforms")
            seen.update(ids)
        info.append(record)
        print(record, flush=True)
    common = sorted(set.intersection(*(set(q) for q in x.values())))
    if len(common) < 8000:
        raise ValueError("Too few shared genes")
    return x, m, pd.DataFrame(info), common


def transform(sp, mean, x):
    x = np.asarray(x, dtype=float)
    if (
        x.shape[1] != len(mean)
        or not np.isfinite(x).all()
        or not np.isfinite(mean).all()
    ):
        raise ValueError("Wrong gene panel")
    return (x - mean) @ sp.dual


def create(x, y, train, test, genes, name):
    panel = np.argsort(-x[train].var(axis=0), kind="stable")[:256]
    fit = PCA(n_components=8, svd_solver="full").fit(x[train][:, panel])
    scale = np.sqrt(fit.explained_variance_)
    if (scale < 1e-9).any() or len(panel) != 256:
        raise ValueError("Invalid scale or coverage")
    dual = fit.components_.T / scale
    all_data = (x[:, panel] - fit.mean_) @ dual
    sp = Space(
        name,
        all_data.astype(np.float32),
        y,
        np.arange(len(y)),
        train,
        test,
        genes[panel],
        dual,
    )
    sp.validate()
    return sp, fit.mean_, panel


def partitions(meta):
    strata = 2 * meta.label + meta.male
    cv = StratifiedKFold(3, shuffle=True, random_state=SEED)
    yield from zip(FOLDS, cv.split(np.arange(len(meta)), strata), strict=True)


def rank(t):
    x = t.to_numpy(float)
    if not np.isfinite(x).all() or not t.columns.is_unique:
        raise ValueError("Bad measurements")
    return rankdata(x, axis=1, method="average") / x.shape[1]


def features(folder, scope, payload, check):
    dest = folder / (scope + ".npz")
    if not check or not dest.exists():
        np.savez_compressed(dest, **payload)
    key = {k: digest(v) for k, v in payload.items()}
    cache(folder, scope, key)
    return key


def manifest():
    doc = json.loads((ROOT / "inputs.json").read_text())
    if doc["plan"] != PIN or any(
        sha(HERE / f) != value for f, value in doc["files"].items()
    ):
        raise ValueError("Changed inputs")
    return doc


def cache(folder, scope, key=None):
    if scope not in (*FOLDS, *COHORTS):
        raise ValueError("Unknown scope")
    if key is None:
        key = manifest()["fields"][scope]
    with np.load(folder / (scope + ".npz"), allow_pickle=False) as f:
        b = {k: f[k] for k in f.files}
    if key != {k: digest(v) for k, v in b.items()}:
        raise ValueError("Changed cached measurements")
    return b


def training(folder, fold):
    fields = cache(folder, fold)
    cols = fields.pop("cols")
    mean = fields.pop("mean")
    sp = restore(fields)
    sp.validate()
    if (
        sp.signature() != manifest()["training"][fold]
        or sp.name != fold
        or not np.array_equal(sp.donor, np.arange(sum(N[STUDY])))
    ):
        raise ValueError("Changed training projections")
    return sp, cols, mean


def run(raw, other, folder, check):
    check_folder(folder)
    x, m, info, common = table(raw, other)
    record = {
        "plan": PIN,
        "fields": {},
        "training": {},
        "genes": len(common),
        "files": {},
    }
    stats = []
    genes = np.array(common)
    panels = {}
    for study in COHORTS:
        a = m[study]
        z = rank(x[study][common])
        if z.shape != (sum(N[study]), len(common)):
            raise ValueError("Unexpected observations")
        params = {c: a[c].to_numpy(dtype=float) for c in a}
        params["label"] = a.label.to_numpy(int)
        params.update(genes=genes, x=z)
        record["fields"][study] = features(folder, study, params, check)
        panels[study] = z
        for k, t in a.groupby("label"):
            stats.append(
                {
                    "source": study,
                    "group": k,
                    "n": len(t),
                    "age_mean": t.age.mean(),
                    "women": int(t.male.eq(0).sum()),
                    "pack_years": t.pack.mean(),
                    "missing_fev": int(t.fev.isna().sum()),
                    "stage0": int(t.stage.eq(0).sum()),
                    "stage1": int(t.stage.eq(1).sum()),
                    "stage2": int(t.stage.eq(2).sum()),
                    "severe": int(t.stage.isin([3, 4, 34]).sum()),
                    "unknown_stage": int(t.stage.isna().sum()),
                }
            )
    save(ROOT / "coverage.csv", serialized(info), check)
    save(ROOT / "groups.csv", serialized(pd.DataFrame(stats)), check)
    save(ROOT / "genes.csv", serialized(pd.DataFrame({"gene": common})), check)
    held = []
    for name, (train, test) in partitions(m[STUDY]):
        sp, mean, cols = create(
            panels[STUDY], m[STUDY].label.to_numpy(int), train, test, genes, name
        )
        record["training"][name] = sp.signature()
        held.extend(test)
        payload = {k: np.asarray(v) for k, v in asdict(sp).items()}
        record["fields"][name] = features(
            folder, name, dict(**payload, cols=cols, mean=mean), check
        )
    if sorted(held) != list(range(sum(N[STUDY]))):
        raise ValueError("Missing test person")
    for f in (
        "lung_data.py",
        "LUNG_PLAN.md",
        "lung_sources.csv",
        "lung/coverage.csv",
        "lung/groups.csv",
        "lung/genes.csv",
    ):
        record["files"][f] = sha(HERE / f)
    save(ROOT / "inputs.json", encode(record), check)
    for fold in FOLDS:
        training(folder, fold)
    print(
        len(common),
        "genes",
        sum(map(len, m.values())),
        "people across the studies",
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "other", "folder"):
        p.add_argument(name, type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    os.umask(0o077)
    run(a.raw, a.other, a.folder, a.check)
