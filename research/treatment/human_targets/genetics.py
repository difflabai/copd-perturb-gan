"""Read the genetic evidence alone and lock the separate clinical question."""

from benchmark import frozen, score
from resources import (
    CHECKS,
    PROJECTS,
    TRAITS,
    cli,
    folder,
    freeze,
    percentile,
    read,
    save,
)


def combine(d, genetic):
    t = d.copy()
    t["genetics"] = t.target.map(genetic.groupby("targetId").score.max()).fillna(0)
    for name, feature in [
        ("pg", "separate"),
        ("measured", "direct"),
        ("popular", "popularity"),
    ]:
        t[name + "_genetics"] = (t.genetics + percentile(t[feature])) / 2
    return t


def pmids(v):
    if v is None:
        return ""
    return "|".join(sorted({str(x) for x in v if x}))


def genetics():
    traits = set(TRAITS.values()).union(*(s.values() for s in CHECKS.values()))
    q = read(
        "evidence_gwas_credible_sets",
        [
            "targetId",
            "diseaseId",
            "studyLocusId",
            "score",
            "resourceScore",
            "literature",
            "qualityControls",
        ],
        traits,
    )
    if (
        not q.score.eq(q.resourceScore).all()
        or not q.score.between(0, 1).all()
        or q.qualityControls.str.len().any()
    ):
        raise ValueError("L2G scoring or QC changed")
    q["pmid"] = q.literature.map(pmids)
    q["ref"] = q.studyLocusId
    rare = read(
        "evidence_gene_burden",
        [
            "targetId",
            "diseaseId",
            "pValueMantissa",
            "pValueExponent",
            "projectId",
            "studySampleSize",
            "oddsRatio",
            "beta",
            "directionOnTrait",
            "directionOnTarget",
            "qualityControls",
            "literature",
            "diseaseFromSource",
        ],
        traits,
    )
    rare["p"] = rare.pValueMantissa * 10.0**rare.pValueExponent
    rare["pmid"] = rare.literature.map(pmids)
    if rare.qualityControls.str.len().any() or not rare.p.between(0, 1).all():
        raise ValueError("Burden QC changed")
    return q, rare


def detail(study, d, q, rare, write):
    traits = {"disease": TRAITS[study], **CHECKS[study]}
    by_id = {v: k for k, v in traits.items()}
    data = d[["target", "gene", "lead"]].copy()
    sub = q[q.diseaseId.isin(by_id) & q.targetId.isin(data.target)].copy()
    burden = rare[rare.diseaseId.isin(by_id) & rare.targetId.isin(data.target)].copy()
    for db in (sub, burden):
        db["gene"] = db.targetId.map(data.set_index("target").gene)
        db["trait"] = db.diseaseId.map(by_id)
    for label, ref in traits.items():
        hit = sub[sub.diseaseId == ref]
        data[label + "_max"] = data.target.map(hit.groupby("targetId").score.max())
        data[label + "_sets"] = (
            data.target.map(hit[hit.score >= 0.5].groupby("targetId").ref.nunique())
            .fillna(0)
            .astype(int)
        )
        extra = burden[burden.diseaseId == ref]
        data[label + "_min_burden_p"] = data.target.map(
            extra.groupby("targetId").p.min()
        )
    root = folder(study)
    save(root / "genetic_coverage.csv", data, write)
    save(
        root / "credible_sets.csv",
        sub[
            ["gene", "targetId", "trait", "diseaseId", "score", "ref", "pmid"]
        ].sort_values(["gene", "trait", "ref"]),
        write,
    )
    save(
        root / "burden.csv",
        burden.drop(columns=["literature", "qualityControls"]).sort_values(
            ["gene", "trait", "p", "projectId"]
        ),
        write,
    )
    return sub[sub.diseaseId == TRAITS[study]]


if __name__ == "__main__":
    write = cli(__doc__)
    frames = {study: frozen(study, 0) for study in PROJECTS}
    q, rare = genetics()
    for study, d in frames.items():
        genetic = detail(study, d, q, rare, write)
        for threshold in [0.5, 0.8]:
            ev = genetic[genetic.score >= threshold]
            score(study, 0, d, set(ev.targetId), ev, write, alt=threshold > 0.5)
        freeze(combine(d, genetic), study, 1, write)
