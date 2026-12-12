"""Audit the frozen second round and trace the approved-drug shortlist."""

from benchmark import frozen, score
from rank_targets import mechanisms
from resources import PROJECTS, TRAITS, cli, folder, read, save

AT_LEAST_TWO = ("PHASE_2", "PHASE_2_3", "PHASE_3", "PREAPPROVAL", "APPROVAL", "PHASE_4")


def precedence():
    records = read(
        "evidence_clinical_precedence",
        [
            "targetId",
            "diseaseId",
            "clinicalStage",
            "clinicalReportId",
            "drugId",
            "qualityControls",
            "directionOnTrait",
            "directionOnTarget",
            "studyStartDate",
            "trialStopReasonCategories",
            "diseaseFromSource",
        ],
        TRAITS.values(),
    )
    if (
        records.qualityControls.str.len().any()
        or records[["clinicalStage", "targetId", "clinicalReportId", "drugId"]]
        .isna()
        .any()
        .any()
    ):
        raise ValueError("Clinical evidence QC or identifiers changed")
    records["ref"] = records.pop("clinicalReportId")
    records["stop"] = records.pop("trialStopReasonCategories").map(
        lambda v: "|".join(sorted(v)) if v is not None else ""
    )
    return records.drop(columns="qualityControls")


def approved_mechanisms():
    m = read("drug_molecule", ["id", "name", "parentId", "maximumClinicalStage"])
    d = m.loc[
        (m.maximumClinicalStage == "APPROVAL") & m.name.notna() & m.name.ne("")
    ].rename(columns={"id": "drug"})
    return mechanisms().merge(d, on="drug", validate="many_to_one")


def matches(eligible, stage):
    phase = "APPROVAL" if stage else None
    m = (
        eligible.clinicalStage.eq(phase)
        if phase
        else eligible.clinicalStage.isin(AT_LEAST_TWO)
    )
    return eligible[m]


def novel(d, records, meds):
    # Use the more restrictive interpretation of the novelty screen.
    # Even phase 1, unknown or withdrawal excludes a target here.
    search = d.loc[
        (d.genetics >= 0.5)
        & ~d.target.isin(records.targetId)
        & d.target.isin(meds.target)
    ]
    top = search.sort_values(["pg_genetics", "target"], ascending=[False, True]).head(2)
    return (
        top[["target", "gene", "genetics", "pg_genetics", "change_separate"]]
        .merge(meds, on="target", validate="one_to_many")
        .sort_values(
            ["pg_genetics", "target", "drug", "actionType", "mechanismOfAction"],
            ascending=[False, True, True, True, True],
        )
    )


def evaluate(study, d, records, meds, write):
    ev = records.loc[
        (records.diseaseId == TRAITS[study]) & records.targetId.isin(d.target)
    ].copy()
    ev["gene"] = ev.targetId.map(d.set_index("target").gene)
    for alt in [False, True]:
        support = matches(ev, alt)
        score(study, 1, d, set(support.targetId), support, write, alt=alt)
    rows = ev.drop_duplicates().sort_values(
        [
            "gene",
            "drugId",
            "clinicalStage",
            "ref",
            "directionOnTarget",
            "directionOnTrait",
            "stop",
            "studyStartDate",
            "diseaseFromSource",
        ]
    )
    save(folder(study) / "clinical_evidence.csv.gz", rows, write)
    top = novel(d, ev, meds)
    save(folder(study) / "investigate.csv", top, write)
    print(
        study,
        "trace",
        top.groupby("gene").name.unique().map(lambda v: list(v[:6])).to_dict(),
        flush=True,
    )


if __name__ == "__main__":
    write = cli(__doc__)
    frames = {s: frozen(s, 1) for s in PROJECTS}
    records = precedence()
    meds = approved_mechanisms()
    for s, d in frames.items():
        evaluate(s, d, records, meds, write)
