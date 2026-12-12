"""Read versioned Open Targets tables, write only aggregates and frozen lists."""

import argparse
import gzip
import hashlib
import json
import os
import shutil
import time
import urllib.request
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
FTP = "https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.09/output/"
PROJECTS = {"copd": "LUNG", "osteo": "BONE", "alz": "NEURON"}
TRAITS = {"copd": "MONDO_0005002", "osteo": "MONDO_0005298", "alz": "MONDO_0004975"}
NAMES = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s disease"}
CHECKS = {
    "copd": {"emphysema": "MONDO_0004849"},
    "osteo": {
        "postmenopausal": "MONDO_0008159",
        "hip_fracture": "MONDO_0005327",
        "spine_density": "EFO_0007701",
        "hip_density": "EFO_0007702",
        "neck_density": "EFO_0007785",
    },
    "alz": {"late_onset": "EFO_1001870"},
}
LEADS = {
    "copd": ["HDAC6", "PTGDR2", "GSK3B"],
    "osteo": [
        "FFAR4",
        "FFAR1",
        "FFAR2",
        "GPR84",
        "GPR35",
        "GIPR",
        "FDPS",
        "SOST",
        "TNFSF11",
    ],
    "alz": ["EPHX2", "MAPK14", "PTGDR2", "FYN"],
}
STAGE = ("2026-12-12-risk-genes", "2026-12-12-clinical-targets")
K = 20
LABELS = {
    "separate": "Separate ParticleGAN",
    "conditional": "Joint ParticleGAN",
    "direct": "Measured change",
    "empirical": "Empirical reconstruction",
    "abundance": "Reference expression",
    "popularity": "Number of drugs",
    "google": "CellGemma residual",
    "combination": "Separate ParticleGAN and CellGemma",
    "genetics": "Human genetics",
    "pg_genetics": "Separate ParticleGAN and genetics",
    "measured_genetics": "Measured change and genetics",
    "popular_genetics": "Number of drugs and genetics",
}
PRIMARY = ["separate", "pg_genetics"]
BASE = ["direct", "empirical", "abundance", "popularity", "google"]
SCORES = list(LABELS)[:8]


def folder(study):
    return (
        Path(os.environ[PROJECTS[study]]).resolve() / "research/treatment/human_targets"
    )


def trial(study, stage):
    return folder(study).parents[1] / "rounds" / STAGE[stage]


def sha(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inputs(dataset, download=False, *, december=False):
    root = Path(os.environ["DECEMBER" if december else "TARGETS"]).resolve()
    index = HERE / ("december.sha256" if december else "inputs.sha256")
    site = FTP.replace("/26.09/", "/26.12/") if december else FTP
    found = []
    for line in index.read_text().splitlines():
        digest, file = line.split()
        rel = Path(file)
        if len(rel.parts) != 2 or rel.suffix != ".parquet" or rel.parts[0] != dataset:
            continue
        path = root / rel
        if download and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            for attempt in range(12):
                try:
                    with (
                        urllib.request.urlopen(site + file, timeout=240) as response,
                        temp.open("wb") as output,
                    ):
                        shutil.copyfileobj(response, output)
                    break
                except OSError:
                    if attempt == 11:
                        raise
                    time.sleep((attempt + 1) * 2)
            if sha(temp) != digest:
                raise ValueError("Download mismatch " + file)
            temp.replace(path)
        if sha(path) != digest:
            raise ValueError("Changed input " + file)
        found.append(path)
    if not found:
        raise ValueError("Unknown dataset " + dataset)
    return found


def read(dataset, columns, traits=None):
    # Apply the direct disease filter before conversion to pandas.
    filters = [("diseaseId", "in", sorted(traits))] if traits is not None else None
    return pq.read_table(
        inputs(dataset), columns=columns, filters=filters, use_threads=False
    ).to_pandas()


def save(path, data, write):
    if path.suffix == ".json":
        raw = (
            json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        ).encode()
    else:
        raw = data.to_csv(
            index=False, lineterminator="\n", float_format="%.17g"
        ).encode()
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)
    else:
        payload = path.read_bytes()
        if (gzip.decompress(payload) if path.suffix == ".gz" else payload) != raw:
            raise ValueError("Replay mismatch " + str(path))


def percentile(s):
    return s.rank(method="average", pct=True)


def picks(d, methods):
    if (
        len(d) < K
        or not d.target.is_unique
        or not d.gene.is_unique
        or not np.isfinite(d[methods]).all().all()
    ):
        raise ValueError("Invalid ranking frame")
    return {
        LABELS[key]: d.sort_values([key, "target"], ascending=[False, True])
        .gene.iloc[:K]
        .tolist()
        for key in methods
    }


def freeze(d, study, stage, write):
    methods = SCORES if stage == 0 else list(LABELS)
    path = trial(study, stage)
    save(path / "picks.json", picks(d, methods), write)
    suffix = [
        "retrieval of human genetic support",
        "retrieval of clinical development targets",
    ][stage]
    save(
        path / "round.json",
        {
            "title": NAMES[study] + " · " + suffix,
            "endpoint": [
                "Direct disease GWAS evidence with Locus-to-Gene score at least 0.5.",
                "Direct clinical precedence at Phase 2 or later, including preapproval and approval.",
            ][stage],
            "design": "Retrospective target prioritization on Open Targets 26.09. No qualifying record counts as a retrieval miss. A hit cannot establish therapeutic benefit.",
            "source": "research/treatment/human_targets/PROTOCOL.md",
        },
        write,
    )
    save(folder(study) / ["expression.csv.gz", "combined.csv.gz"][stage], d, write)


def cli(doc):
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("--write", action="store_true")
    return parser.parse_args().write


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--with-loci",
        action="store_true",
        help="Include the larger phenotype provenance audit",
    )
    parser.add_argument(
        "--december", action="store_true", help="Fetch the 26.12 check instead"
    )
    opts = parser.parse_args()
    index = HERE / ("december.sha256" if opts.december else "inputs.sha256")
    for name in sorted(
        {line.split()[1].split("/")[0] for line in index.read_text().splitlines()}
    ):
        if name != "credible_set" or opts.with_loci or opts.december:
            print(name, len(inputs(name, True, december=opts.december)))
