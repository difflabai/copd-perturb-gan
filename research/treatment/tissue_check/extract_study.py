"""Recover trial contrasts from the verified airway array studies."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bronchial"))
from sources import pairs, study


def datasets(folder):
    m, x = study(folder, False)
    for key, arms, control, month, drug in [
        ("fluticasone_6mo", [1, 3], 0, 6, "fluticasone propionate"),
        ("fluticasone_30mo", [1], 0, 30, "fluticasone propionate"),
        ("combination_6mo", [2], 0, 6, "fluticasone and salmeterol"),
        ("combination_30mo", [2], 0, 30, "fluticasone and salmeterol"),
        ("withdrawal_30mo", [3], 0, 30, "fluticasone then placebo"),
        ("salmeterol_6mo", [2], 1, 6, "salmeterol"),
        ("salmeterol_30mo", [2], 1, 30, "salmeterol"),
    ]:
        # Include the pre-withdrawal fluticasone arm at month six.
        extra = [3] if key == "salmeterol_6mo" else []
        q, d = pairs(m, x, "month", 0, month, arms + [control] + extra)
        treated = q.arm.isin(arms).to_numpy()
        yield (
            key,
            "GSE36221",
            drug,
            "independent",
            "original",
            d,
            treated,
            {
                "month": month,
                "all_active": m[m.arm.isin(arms)].id.nunique(),
                "all_reference": m[m.arm.isin([control] + extra)].id.nunique(),
                "arm": "/".join(map(str, arms)),
                "reference": "/".join(map(str, [control] + extra)),
                "sample": "bronchial biopsy",
            },
        )
    m, x = study(folder, True)
    q, d = pairs(m, x, "treatment", "Placebo", "Budesonide")
    if len(d) != 11:
        raise ValueError("Pair count")
    yield (
        "budesonide_6h",
        "GSE83233",
        "budesonide",
        "paired",
        "original",
        d,
        np.ones(len(q), int),
        {
            "all_active": 11,
            "all_reference": 11,
            "arm": "budesonide",
            "reference": "placebo",
            "sample": "bronchial biopsy",
        },
    )
