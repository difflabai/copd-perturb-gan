"""Check all randomized arms and enumerate missing baseline exacerbation subgroups."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import write
from clinical_decision_transfer.clinical import difference
from records import participants


def summarize():
    data = participants()
    clinical = []
    for label, d in [
        ("all", data),
        ("prior exacerbations observed", data[data.prior_exac.notna()]),
        ("0–1 prior", data[data.prior_exac < 2]),
        ("2+ prior", data[data.prior_exac >= 2]),
    ]:
        a = d[d.arm == 1]
        c = d[d.arm == 0]
        ea = int(a.event.sum())
        ec = int(c.event.sum())
        _, lo, hi = difference(ea, len(a), ec, len(c))
        clinical.append(
            {
                "population": label,
                "active": ea,
                "active_n": len(a),
                "control": ec,
                "control_n": len(c),
                "active_minus_control": ea / len(a) - ec / len(c),
                "lower": lo,
                "upper": hi,
                "active_admissions": int(a.admissions.sum()),
                "control_admissions": int(c.admissions.sum()),
                "active_days": int(a.days.sum()),
                "control_days": int(c.days.sum()),
                "active_attacks": int(a.attacks.sum()),
                "control_attacks": int(c.attacks.sum()),
            }
        )
    write("clinical", clinical)
    unknown = data.loc[data.prior_exac.isna()]
    if unknown.arm.ne(0).any():
        raise ValueError("Expected missing prior strata only in the control group")
    nbad = int(unknown.event.sum())
    ngood = len(unknown) - nbad
    low, high = clinical[-2:]
    records = []
    for bad in range(nbad + 1):
        for good in range(ngood + 1):
            cn = high["control_n"] + bad + good
            ce = high["control"] + bad
            hn = low["control_n"] + len(unknown) - bad - good
            he = low["control"] + nbad - bad
            high_benefit = ce / cn - high["active"] / high["active_n"]
            low_benefit = he / hn - low["active"] / low["active_n"]
            records.append(
                {
                    "missing_admitted_assigned_high": bad,
                    "missing_not_admitted_assigned_high": good,
                    "high_control_n": cn,
                    "low_control_n": hn,
                    "high_reduction": high_benefit,
                    "low_reduction": low_benefit,
                    "interaction": high_benefit - low_benefit,
                }
            )
    write("missing_strata", records)


if __name__ == "__main__":
    summarize()
