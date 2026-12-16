"""Verify and read the primary well signals for the two relevant lines in GDSC 8.5."""

import argparse
import csv
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from enrol import loaded, place, save

RAW = {
    1: "04e11c615a73589da74cc8ecb4bcf65ea24587f2f704c4c01ab57381256b30d7",
    2: "45dca6c707dcb8b80e73764adc91aeabe9c620af4a3f1f87648c80c35cd74d1b",
}
NAMES = {i: f"GDSC{i}_public_raw_data_27Oct23" for i in RAW}
SOURCE = "https://cmp.cog.sanger.ac.uk/download/"
META = "https://cog.sanger.ac.uk/cmp/download/screened_compounds_rel_8.5_inchi.csv"
CHECK = "16fb779bf55a0171ef388d1764d074db28c12e3e28ddc74516816dfd2568061d"
STUDY = ["series", "ASSAY", "DURATION", "SANGER_MODEL_ID", "line"]
JOINT = STUDY + ["DRUG_ID", "CONC"]
PLATE = ["BARCODE", "SCAN_ID"]
COLS = [
    "RESEARCH_PROJECT",
    "BARCODE",
    "SCAN_ID",
    "DATE_CREATED",
    "SCAN_DATE",
    "CELL_ID",
    "MASTER_CELL_ID",
    "COSMIC_ID",
    "CELL_LINE_NAME",
    "SANGER_MODEL_ID",
    "SEEDING_DENSITY",
    "DRUGSET_ID",
    "ASSAY",
    "DURATION",
    "POSITION",
    "TAG",
    "DRUG_ID",
    "CONC",
    "INTENSITY",
]


def download(root, url, checksum, fetch):
    path = root / url.split("/")[-1]
    if fetch and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".partial")
        with urllib.request.urlopen(url, timeout=360) as stream, tmp.open("wb") as f:
            while b := stream.read(1024**2):
                f.write(b)
        with tmp.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != checksum:
                raise ValueError("Unexpected file")
        tmp.rename(path)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != checksum:
            raise ValueError("Check " + path.name)
    return path


def selected(root, fetch):
    src = download(root, META, CHECK, fetch)
    m = pd.read_csv(src, keep_default_na=False)
    hits = []
    for k in ("copd", "osteo", "alz"):
        x = loaded(k)
        t = pd.read_csv(place(k) / "observed.csv")
        v = x.loc[x.key.isin(t.key[t.supported]), ["key", "name", "inchikey"]].copy()
        v["study"] = k
        hits.append(v)
    p = pd.concat(hits, ignore_index=True)
    if len(p) != 8 or not p.key.is_unique:
        raise ValueError("Different candidates")
    idx = p.merge(
        m[["DRUG_ID", "CHEMBL_ID", "DRUG_NAME", "INCHI_KEY", "SCREENING_SITE"]],
        left_on="key",
        right_on="CHEMBL_ID",
        how="left",
        validate="1:m",
    )
    idx["match"] = np.select(
        [
            idx.DRUG_ID.isna(),
            idx.inchikey == idx.INCHI_KEY,
            idx.inchikey.str[:14] == idx.INCHI_KEY.str[:14],
        ],
        ["absent", "full", "connectivity only"],
        default="key conflict",
    )
    if not idx.DRUG_ID.dropna().is_unique:
        raise ValueError("Drug ID reuse")
    return idx.sort_values(["key", "DRUG_ID"])


def load_wells(root, series, fetch):
    # Read original rows directly. No reliance on a derived local cache.
    name = NAMES[series]
    src = download(root, SOURCE + name + ".zip", RAW[series], fetch)
    with zipfile.ZipFile(src) as z, z.open(name + "/" + name + ".csv") as f:
        rd = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
        header = next(rd)
        if header != COLS:
            raise ValueError("Schema changed")
        rows = []
        for i, row in enumerate(rd, 1):
            if len(row) != len(header):
                raise ValueError("Incomplete row")
            if row[8].upper().replace("-", "") in ("A549", "THP1"):
                rows.append(row)
    print(series, i, len(rows))
    a = pd.DataFrame(rows, columns=header)
    a["series"] = series
    a["line"] = a.CELL_LINE_NAME.str.upper().str.replace("-", "")
    if (
        a.groupby("line").SANGER_MODEL_ID.nunique().max() > 1
        or not a.line.eq("A549").any()
    ):
        raise ValueError("Ambiguous lines")
    print(
        a.groupby(["line", "SANGER_MODEL_ID", "ASSAY", "DURATION"], dropna=False)
        .size()
        .to_dict()
    )
    print(a.TAG.str.replace(r"\d+", "n", regex=True).value_counts().head(18).to_dict())
    return a


def read_inputs(root, fetch):
    table = selected(root, fetch)
    x = pd.concat([load_wells(root, j, fetch) for j in RAW], ignore_index=True)
    for col in ["DRUG_ID", "CONC", "INTENSITY"]:
        x[col] = pd.to_numeric(
            x[col].replace({"NA": np.nan, "": np.nan}), errors="raise"
        )
    controls = x[x.TAG.isin(["NC-0", "NC-1", "B"])]
    print(
        "Control codes",
        controls.groupby(["series", "TAG", "DRUG_ID", "CONC"], dropna=False)
        .size()
        .to_dict(),
        flush=True,
    )
    print(
        "Matching wells",
        x[x.DRUG_ID.isin(table.DRUG_ID.dropna())]
        .groupby(["series", "line", "DRUG_ID"])
        .size()
        .to_dict(),
    )
    return table, x


def summarize_plate(g, drug_ids):
    # DMSO top-ups use the same position. No treated position is ever a control.
    data = g.loc[~g.TAG.eq("DMSO")].drop_duplicates()
    multiple = data.POSITION.duplicated(keep=False)
    treatments = data.TAG.str.fullmatch(r"L\d+-D\d+-S") & data.DRUG_ID.isin(drug_ids)
    if not treatments.any():
        return []
    if data[STUDY].drop_duplicates().shape[0] != 1:
        raise ValueError("Conflicting plate context")
    controls = {}
    for k in ["NC-0", "NC-1", "B"]:
        # The example NC-1 control on page 1 of the GDSC guide has ID 4000.
        # A DMSO tag at a drugged position is an auxiliary label, not a control.
        identity = data.DRUG_ID.isna()
        if k == "NC-1":
            identity |= data.DRUG_ID.eq(4000)
        keep = ~multiple & data.TAG.eq(k) & identity & data.CONC.isna()
        values = data.loc[keep, "INTENSITY"].dropna().to_numpy()
        if not np.isfinite(values).all():
            raise ValueError("Bad controls")
        controls[k] = (len(values), np.median(values) if len(values) else np.nan)
    nblank, blank = controls["B"]
    out = []
    group = data.loc[treatments & ~multiple]
    for (drug, dose), h in group.groupby(["DRUG_ID", "CONC"], dropna=False):
        if not np.isfinite(dose) or dose <= 0:
            raise ValueError("Missing exposure")
        sig = h.INTENSITY.dropna().to_numpy()
        if not np.isfinite(sig).all():
            raise ValueError("Non-finite well")
        for label in ["NC-1", "NC-0"]:
            nc, control = controls[label]
            for subtract in [True, False]:
                base = blank if subtract else 0.0
                reason = ""
                if nc < 6:
                    reason = "few controls"
                elif subtract and nblank < 3:
                    reason = "few blanks"
                elif control <= base:
                    reason = "invalid denominator"
                elif not len(sig):
                    reason = "no measurements"
                ratio = np.nan if reason else (np.median(sig) - base) / (control - base)
                fields = h.iloc[0][STUDY + PLATE].to_dict()
                out.append(
                    dict(
                        **fields,
                        DRUG_ID=int(drug),
                        CONC=dose,
                        control=label,
                        subtract=subtract,
                        n_control=nc,
                        n_blank=nblank,
                        wells=len(sig),
                        relative=ratio,
                        missing=reason,
                    )
                )
    return out


def aggregate(a):
    res = []
    cols = JOINT + ["control", "subtract"]
    for common, g in a.groupby(cols, sort=True, dropna=False):
        ratio = g.relative.dropna()
        d = dict(zip(cols, common, strict=True))
        median = ratio.median() if len(ratio) else np.nan
        res.append(
            dict(
                **d,
                plates=len(g),
                verified=len(ratio),
                wells=g.loc[g.relative.notna(), "wells"].sum(),
                median_signal=median,
                low=ratio.min(),
                high=ratio.max(),
                under_half=median <= 0.5 if len(ratio) else None,
                under_80=median <= 0.8 if len(ratio) else None,
            )
        )
    return pd.DataFrame(res)


def nearest(q):
    keys = STUDY + ["DRUG_ID", "control", "subtract"]
    rr = []
    for fields, g in q.groupby(keys, sort=True, dropna=False):
        x = g[g.median_signal.notna()].sort_values("CONC")
        for dose in [0.5, 1, 2.5, 10]:
            dist = np.abs(np.log2(x.CONC / dose)).round(12)
            r = dict(zip(keys, fields, strict=True))
            r.update(anchor=dose, min_test=g.CONC.min(), max_test=g.CONC.max())
            if len(x) and dist.min() <= 0.5:
                chosen = x.loc[dist.idxmin()]
                r.update(chosen.drop(keys).to_dict())
            rr.append(r)
    return pd.DataFrame(rr)


def identity(wells):
    expected = {"A549": "SIDM00903", "THP1": "SIDM01172"}
    if not wells.line.map(expected).eq(wells.SANGER_MODEL_ID).all():
        raise ValueError("Unexpected cell identity")
    if not wells.groupby(["series", "BARCODE"]).SCAN_ID.nunique().eq(1).all():
        raise ValueError("Multiple scans")
    if not wells.groupby(["series", "SCAN_ID"]).BARCODE.nunique().eq(1).all():
        raise ValueError("Multiple plate IDs")


def study(links, wells, write):
    identity(wells)
    ids = set(links.DRUG_ID.dropna())
    out = []
    for _, g in wells.groupby(["series", *PLATE], sort=True):
        out.extend(summarize_plate(g, ids))
    clean = wells.loc[~wells.TAG.eq("DMSO")].drop_duplicates()
    dupe = clean.duplicated(["series", *PLATE, "POSITION"], keep=False)
    linked = clean.TAG.str.fullmatch(r"L\d+-D\d+-S") & clean.DRUG_ID.isin(ids)
    print("multiply tagged study wells", int((linked & dupe).sum()))
    frame = pd.DataFrame(out)
    if len(frame) == 0:
        raise ValueError("No matching treatments")
    if frame.duplicated(JOINT + PLATE + ["control", "subtract"]).any():
        raise ValueError("Double counted plate")
    summary = aggregate(frame)
    use = links.loc[links.DRUG_ID.notna(), ["key", "name", "study", "match", "DRUG_ID"]]
    points = nearest(summary).merge(use, on="DRUG_ID", validate="m:1")
    key = points[
        (points.control == "NC-1")
        & points["subtract"]
        & (
            ((points.study == "copd") & (points.line == "A549"))
            | ((points.study == "osteo") & (points.line == "THP1"))
        )
    ]
    report = key.loc[key.anchor.eq(1)]
    print(
        report[
            [
                "series",
                "ASSAY",
                "line",
                "name",
                "match",
                "CONC",
                "verified",
                "low",
                "median_signal",
                "high",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(frame.missing.value_counts())
    folder = place("copd") / "dose"
    for file, t in [
        ("sanger_drugs", links),
        ("sanger_plates", frame),
        ("sanger_curves", summary),
        ("sanger_points", points),
        ("sanger_one", report),
    ]:
        save(folder / (file + ".csv"), t, write)


if __name__ == "__main__":
    router = argparse.ArgumentParser(description=__doc__)
    router.add_argument("root", type=Path)
    router.add_argument("--download", action="store_true")
    router.add_argument("--write", action="store_true")
    args = router.parse_args()
    links, wells = read_inputs(args.root, args.download)
    study(links, wells, args.write)
