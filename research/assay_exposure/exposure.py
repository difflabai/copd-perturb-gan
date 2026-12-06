"""Trace the candidate to its original screen and published exposure measurements."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    prior = json.loads((ROOT.parent / "candidate_translation/panel.json").read_text())
    catalog = read_csv(REPO / prior["catalog"])
    m = json.loads((ROOT / "measurements.json").read_text())
    (row,) = [r for r in catalog if r["drug"] == "ivacaftor"]
    total_peak = m["copd_cmax_ng_ml"] / m["molecular_weight_g_mol"]
    result = dict(
        candidate=row["drug"],
        catalog_size=len(catalog),
        rank=int(row["rank"]),
        discovery_score=float(row["primary"]),
        transfer_score=float(row["GSE171541"]),
        passes_direction_gate=row["direction_gate"] == "True",
        measured_lines=int(row["measured_lines"]),
        total_peak_uM=total_peak,
        nominal_to_total_peak=m["basolateral_medium_uM"] / total_peak,
        transport_gain_um_per_s=m["treated_velocity_um_s"] - m["smoke_velocity_um_s"],
        transport_fold=m["treated_velocity_um_s"] / m["smoke_velocity_um_s"],
        copd_to_historical_cf_auc=m["copd_auc12"] / m["historical_cf_auc12"],
        cat_active_minus_placebo=m["cat_change_active"] - m["cat_change_placebo"],
    )

    (telmi,) = [r for r in catalog if r["drug"] == "telmisartan"]
    t = m["telmisartan"]
    total_peak = t["single_dose_80mg_cmax_ng_ml"] / t["molecular_weight_g_mol"]
    result["exploratory_telmisartan"] = dict(
        rank=int(telmi["rank"]),
        passes_direction_gate=telmi["direction_gate"] == "True",
        total_peak_uM=total_peak,
        nominal_to_total_peak=t["basolateral_uM"] / total_peak,
        estimated_unbound_peak_upper_nM=1000
        * total_peak
        * (1 - t["plasma_binding_lower_bound"]),
    )
    (ROOT / "case.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
