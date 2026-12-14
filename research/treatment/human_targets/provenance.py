"""Audit the original phenotypes under each ontology match. Keep selections fixed."""

import pandas as pd
import pyarrow.parquet as pq

from benchmark import assess, frozen, projected
from resources import PROJECTS, TRAITS, cli, folder, inputs, save

# Post hoc. Narrow source labels and non-zero case/control counts.
# A source label alone cannot exclude indirect case definitions within a meta-analysis.
NARROW = {
    "copd": {
        "copd",
        "chronic obstructive pulmonary disease",
        "chronic obstructive airways disease",
        "chronic obstructive airways disease copd",
    },
    "osteo": {"osteoporosis"},
    "alz": {"alzheimer's disease", "alzheimer disease"},
}


def flat(values):
    return "" if values is None else "|".join(sorted(str(x) for x in values))


def narrow(study, d):
    return (
        d.trait.eq("disease")
        & d.nCases.gt(0)
        & d.nControls.gt(0)
        & d.diseaseIds.eq(TRAITS[study])
        & d.traitFromSource.str.strip()
        .str.lower()
        .str.replace("’", "'", regex=False)
        .isin(NARROW[study])
    )


def orig(ids):
    columns = [
        "studyLocusId",
        "studyId",
        "studyType",
        "variantId",
        "pValueMantissa",
        "pValueExponent",
        "beta",
        "finemappingMethod",
        "confidence",
        "qualityControls",
        "subStudyDescription",
    ]
    a = pq.read_table(
        inputs("credible_set"),
        columns=columns,
        filters=[("studyLocusId", "in", sorted(ids))],
        use_threads=False,
    ).to_pandas()
    a = a.rename(columns={"studyLocusId": "ref", "qualityControls": "locus_flags"})
    if set(a.ref) != ids or not a.ref.is_unique or not a.studyType.eq("gwas").all():
        raise ValueError("Missing, duplicated or non-GWAS locus")
    a["locus_flags"] = a.locus_flags.map(flat)
    fields = [
        "studyId",
        "traitFromSource",
        "diseaseIds",
        "nCases",
        "nControls",
        "nSamples",
        "qualityControls",
        "analysisFlags",
        "pubmedId",
        "projectId",
        "discoverySamples",
    ]
    b = pq.read_table(
        inputs("study"),
        columns=fields,
        filters=[("studyId", "in", sorted(set(a.studyId)))],
        use_threads=False,
    ).to_pandas()
    for key in ["qualityControls", "analysisFlags", "diseaseIds"]:
        b[key] = b[key].map(flat)

    def ancestry(samples):
        if samples is None:
            return ""
        return "|".join(sorted({str(s.get("ancestry", "")) for s in samples}))

    b["ancestry"] = b.pop("discoverySamples").map(ancestry)
    if set(b.studyId) != set(a.studyId):
        raise ValueError("Missing study")
    return a.merge(b, on="studyId", validate="many_to_one")


def report(study, d, links, write):
    root = folder(study)
    z = d.merge(links, on="ref", validate="many_to_one", how="left")
    if not z.apply(lambda r: r.diseaseId in r.diseaseIds.split("|"), axis=1).all():
        raise ValueError("Disease mismatch")
    if not z.pmid.eq(z.pubmedId.fillna("")).all():
        raise ValueError("Literature mismatch")
    z["narrow_label"] = narrow(study, z)
    save(root / "source_traits.csv.gz", z, write)
    direct = z[z.trait == "disease"]
    hits = direct[(direct.score >= 0.5) & direct.narrow_label]
    print(
        study,
        "retained",
        len(hits),
        hits.gene.nunique(),
        sorted(hits.gene.unique())[:16],
    )
    core = frozen(study, 0)
    y = core.target.isin(hits.targetId).to_numpy()
    out, selected = assess(core, projected(core, 0), 0, y, hits)
    save(root / "narrow_scores.csv", out, write)
    coverage = direct.groupby("targetId").ref.nunique()
    data = core[["gene", "target", "lead"]].copy()
    data["loci"] = data.target.map(coverage).fillna(0).astype(int)
    data["narrow_max"] = data.target.map(
        direct[direct.narrow_label].groupby("targetId").score.max()
    )
    data["narrow_pass"] = y
    save(root / "narrow_coverage.csv", data, write)
    print("retested", dict(zip(out.method, out.hits, strict=True)))
    print(
        selected.loc[
            selected["pass"]
            & selected.method.isin(["separate", "google", "conditional"]),
            ["method", "gene"],
        ].to_dict("records")
    )


if __name__ == "__main__":
    write = cli(__doc__)
    tables = {
        s: pd.read_csv(
            folder(s) / "credible_sets.csv",
            dtype={"pmid": str},
            keep_default_na=False,
            float_precision="round_trip",
        )
        for s in PROJECTS
    }
    links = orig(set().union(*(q.ref for q in tables.values())))
    for study, q in tables.items():
        report(study, q, links, write)
