"""Link the protocol-only eligibility review and study dates to the fixed lookup."""

import pandas as pd

from collect import local, selected_rows, snapshots
from registry import PROJECTS, cli, save, therapy


def item(row):
    proto = local(row.trial, "protocol")
    study = proto["statusModule"]
    ctx = local(row.trial, "context")
    if (
        study["lastUpdatePostDateStruct"]
        != ctx["statusModule"]["lastUpdatePostDateStruct"]
    ):
        raise ValueError("Eligibility snapshot changed")
    entry = ctx["eligibilityModule"]
    design = proto["designModule"]
    if design["enrollmentInfo"]["count"] != row.enrolled:
        raise ValueError("Enrollment changed")
    return {
        "trial": row.trial,
        "parent": row.parent,
        "name": row.name,
        "family": row.family,
        "primary_ordinal": row.primary_ordinal,
        "enrolled": row.enrolled,
        "count_type": design["enrollmentInfo"]["type"],
        "phase": "|".join(design["phases"]),
        "mask": row.mask,
        "status": study["overallStatus"],
        "min_age": entry.get("minimumAge", ""),
        "max_age": entry.get("maximumAge", ""),
        "sex": entry["sex"],
        "start": study["startDateStruct"]["date"],
        "primary_complete": study.get("primaryCompletionDateStruct", {}).get(
            "date", ""
        ),
        "complete": study.get("completionDateStruct", {}).get("date", ""),
        "results_posted": study["resultsFirstPostDateStruct"]["date"],
        "updated": study["lastUpdatePostDateStruct"]["date"],
        "registry": "https://clinicaltrials.gov/study/" + row.trial,
    }


def combine(rows, review):
    if (
        not rows.trial.is_unique
        or not review.trial.is_unique
        or set(rows.trial) != set(review.trial)
        or (review.population.str.strip() == "").any()
    ):
        raise ValueError("Missing or duplicate study group")
    return rows.merge(review, on="trial", validate="one_to_one").sort_values("trial")


def summarize(write):
    snapshots("context", False, False)
    roster = selected_rows()
    for study in PROJECTS:
        rows = pd.DataFrame(
            [item(r) for r in roster[roster.study.eq(study)].itertuples()]
        )
        review = pd.read_csv(therapy(study) / "groups.csv", keep_default_na=False)
        labels = pd.read_csv(therapy(study) / "measures.csv", keep_default_na=False)
        if (
            set(labels.trial) != set(rows.trial)
            or not labels.trial.is_unique
            or not labels.favors.isin(["higher", "lower"]).all()
            or labels.eq("").any().any()
        ):
            raise ValueError("Missing or duplicate measure")
        table = combine(rows, review).merge(labels, on="trial", validate="one_to_one")
        want_high = table.family.isin(
            ["density", "fev1"]
        ) | table.measure.str.startswith(("SIB ", "MMSE ", "HVLT-R ", "iADRS "))
        if not want_high.eq(table.favors.eq("higher")).all():
            raise ValueError("Direction differs from protocol")
        if study == "copd" and (table.smoking.str.strip() == "").any():
            raise ValueError("Missing smoking review")
        save(therapy(study) / "populations.csv", table, write)
        print(
            study,
            table.groupby(["family", "status"]).size().to_dict(),
            "smoking unresolved",
            sum(table.smoking == "Unclear"),
        )


if __name__ == "__main__":
    summarize(cli(__doc__))
