"""Read the public ICON nasal-brush counts for specified groups and visits."""

import hashlib
import os
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://datadryad.org/api/v2/versions/322429/download"
MATRIX = "DESeq2_normalized_count_matrix2.tsv"
FILES = {
    MATRIX: "890089c830e4efc47b3ecab17d7fe95cb433a43086e1c2a4bd168a2de7afff3b",
    "README.md": "2aa32fedd6c807a9145637f75ee996f108b27252e324f7024ee0692aeb4c1f05",
}
REF = ["RPLP0", "PPIA", "TBP"]
GENES = ["CXCL8", "NMRK1", "PTPRC", "EPCAM", *REF]
X = ["CXCL8", "NMRK1", "leukocyte_epithelial"]


@lru_cache(maxsize=2)
def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    if any(not (cache / name).is_file() for name in FILES):
        with (
            urlopen(URL, timeout=90) as response,
            ZipFile(BytesIO(response.read())) as archive,
        ):
            for name, digest in FILES.items():
                data = archive.read(name)
                assert hashlib.sha256(data).hexdigest() == digest
                temp = (cache / name).with_suffix(f".{os.getpid()}.tmp")
                temp.write_bytes(data)
                temp.replace(cache / name)
    for name, digest in FILES.items():
        assert hashlib.sha256((cache / name).read_bytes()).hexdigest() == digest
    return cache / MATRIX


def design(cache):
    labels = pd.read_csv(source(cache), sep="\t", nrows=0).columns[1:]
    d = pd.DataFrame(
        [s.split("_") for s in labels], columns=["id", "visit", "cohort", "arm", "sex"]
    )
    d["sample"] = labels
    assert not d.duplicated(["id", "visit"]).any()
    assert (d.groupby("id")[["cohort", "arm", "sex"]].nunique() == 1).all().all()
    assert set(d.visit) == {"baseline", "post", "followup"} and set(d.arm) == {
        "NR",
        "Placebo",
    }
    return d


def measurements(cache, cohort, visits):
    d = design(cache)
    d = d[d.cohort.eq(cohort) & d.visit.isin(visits)].copy()
    columns = ["Genes", *d["sample"]]
    genes = (
        pd.read_csv(source(cache), sep="\t", usecols=columns)
        .set_index("Genes")
        .loc[GENES]
        .T
    )
    assert (
        genes.columns.is_unique
        and np.isfinite(genes).all().all()
        and genes.min().min() >= 0
    )
    values = np.log2(1 + genes)
    values["leukocyte_epithelial"] = values.PTPRC - values.EPCAM
    values["reference"] = values[REF].mean(axis=1)
    values["normalized"] = values.CXCL8 - values.reference
    return d.join(values, on="sample", validate="one_to_one").sort_values(
        ["id", "visit"]
    )


def pairs(frame, visit):
    pre = frame[frame.visit.eq("baseline")].copy()
    post = frame[frame.visit.eq(visit)][["id", "CXCL8", "normalized"]].rename(
        columns={"CXCL8": "outcome", "normalized": "outcome_ref"}
    )
    return pre.merge(post, on="id", validate="one_to_one").sort_values("id")


def inputs(cache, arm):
    f = pairs(measurements(cache, "Control", ("baseline", "post")), "post")
    f = f[f.arm.eq(arm)]
    raw = f[[*X, "outcome"]].to_numpy(dtype="<f8")
    assert len(f) == {"NR": 6, "Placebo": 7}[arm] and np.all(raw.std(axis=0) > 0)
    digest = hashlib.sha256("\n".join(f.id).encode() + raw.tobytes()).hexdigest()
    return raw, digest


def save(frame, name, write):
    text = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    dest = HERE / (name + ".csv")
    if write:
        dest.write_text(text)
    else:
        assert dest.read_text() == text, name
