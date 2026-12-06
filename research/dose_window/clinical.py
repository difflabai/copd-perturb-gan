"""Contrast nominal combination exposure with adult systemic dasatinib pharmacokinetics."""

import json

from prepare import ROOT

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
(ROOT / "clinical.json").write_text(json.dumps(result, indent=2) + "\n")
