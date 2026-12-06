"""Contrast nominal combination exposure with adult systemic dasatinib pharmacokinetics."""

import json
import sys

from prepare import ROOT

sys.path.insert(0, str(ROOT.parent / "benefit_harm_transfer"))
from compare import difference

m = json.loads((ROOT / "clinical_source.json").read_text())
total = m["plasma_cmax_ng_ml"] / m["dasatinib_mw_g_mol"]
free = total * (1 - m["bound_fraction"])
result = {
    "total_plasma_peak_uM": total,
    "estimated_unbound_plasma_peak_uM": free,
    "nominal_culture_dasatinib_to_unbound_peak": m["dasatinib_uM"] / free,
    "relative_p16_decrease": 1
    - m["relative_p16_combination"] / m["relative_p16_vehicle"],
}
q = m["quercetin_comparator"]
rd, lo, hi = difference(
    q["trial_active_improved_CAT"],
    q["trial_active_CAT_evaluable"],
    q["trial_placebo_improved_CAT"],
    q["trial_placebo_CAT_evaluable"],
)
result.update(
    {
        "combination_to_single_agent_nominal_quercetin": m["quercetin_uM"]
        / q["single_agent_culture_uM"],
        "any_symptom_score_reduction_risk_difference": rd,
        "any_symptom_score_reduction_lower95": lo,
        "any_symptom_score_reduction_upper95": hi,
    }
)
(ROOT / "clinical.json").write_text(json.dumps(result, indent=2) + "\n")
