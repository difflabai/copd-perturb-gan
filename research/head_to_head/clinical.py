"""Extract active-only exacerbation comparisons and quantify the suspected pneumonia tradeoff."""

import csv
import json
import math
import sys
from compare import ROOT, save

sys.path.insert(0, str(ROOT.parent / "local_risk"))
from calibrate import observed_effect

COMPARISONS = [
    ("Briggs 2005", "primary", "Tiotropium", "Salmeterol", 12),
    ("Kardos 2007", "primary", "Fluticasone+Salmeterol", "Salmeterol", 44),
    ("Wedzicha 2008", "primary", "Fluticasone+Salmeterol", "Tiotropium", 104),
    ("vanNoord 2005", "crossover_descriptive", "Tiotropium", "Formoterol", 6),
]
CLASSES = {
    "Tiotropium": "LAMA",
    "Salmeterol": "LABA",
    "Formoterol": "LABA",
    "Fluticasone+Salmeterol": "ICS+LABA",
}


def direct():
    with (ROOT.parent / "patient_outcomes/baker.csv").open() as stream:
        source = {
            (r["study"], r["treatment"]): (int(r["exac"]), int(r["total"]))
            for r in csv.DictReader(stream)
        }
    arms = []
    for study, role, active, control, weeks in COMPARISONS:
        arms.append(
            (
                study,
                role,
                active,
                control,
                weeks,
                *source[study, active],
                *source[study, control],
            )
        )
    arms.append(
        (
            "POET-COPD 2011",
            "later_replication",
            "Tiotropium",
            "Salmeterol",
            52,
            1277,
            3707,
            1414,
            3669,
        )
    )
    rows = []
    for study, role, active, control, weeks, a, n, b, m in arms:
        difference = (
            {"difference": a / n - b / m, "lower95": "", "upper95": ""}
            if role == "crossover_descriptive"
            else observed_effect(a, n, b, m)
        )
        rows.append(
            dict(
                study=study,
                role=role,
                active=CLASSES[active],
                control=CLASSES[control],
                active_drug=active,
                control_drug=control,
                weeks=weeks,
                active_events=a,
                active_n=n,
                control_events=b,
                control_n=m,
                contrast=math.log((a / n) / (b / m)),
                **difference,
            )
        )
    return rows


if __name__ == "__main__":
    rows = direct()
    save("direct.csv", rows)
    # Kardos reports suspected cases, without requiring a radiograph. Do not assume
    # one case per person or independence between pneumonia and exacerbations.
    excess_cases = 23 / 507 - 7 / 487
    kardos = next(r for r in rows if r["study"] == "Kardos 2007")
    results = {
        "Kardos_suspected_pneumonia_cases": [23, 7],
        "Kardos_excess_suspected_cases_per_1000_randomized": 1000 * excess_cases,
        "Kardos_patients_with_exacerbation_averted_per_excess_suspected_case": -kardos[
            "difference"
        ]
        / excess_cases,
        "Kardos_annualized_moderate_severe_rates": [0.92, 1.4],
        "INSPIRE_reported_pneumonia": observed_effect(50, 658, 24, 665),
        "INSPIRE_annualized_exacerbation_rates": [1.28, 1.32],
        "POET_time_to_first_exacerbation_HR_and_95CI": [0.83, 0.77, 0.90],
    }
    (ROOT / "clinical.json").write_text(json.dumps(results, indent=2) + "\n")
