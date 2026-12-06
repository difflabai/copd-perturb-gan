"""Express trial rate ratios as repeat exacerbations per 100 patient-years."""

import json
import pandas as pd
from evaluate import ROOT


def main():
    inputs = json.loads((ROOT / "clinical_inputs.json").read_text())
    results = []
    for r in inputs["contrasts"]:
        if r["unit"] != "rate ratio":
            continue
        # Matched overall rates come from the randomized trial registry. Baseline
        # rates for the subgroup are explicitly hypothetical.
        measured = inputs["continuation_rates"].get(r["outcome"])
        scenarios = [("scenario", p) for p in [0.25, 0.50, 1.0]]
        if measured is not None:
            scenarios.append(("published continued-arm rate", measured))
        for basis, p in scenarios:
            results.append(
                dict(
                    outcome=r["outcome"],
                    basis=basis,
                    continued_rate=p,
                    extra_attacks_per100=100 * p * (r["estimate"] - 1),
                    lower_conditional=100 * p * (r["lower"] - 1),
                    upper_conditional=100 * p * (r["upper"] - 1),
                )
            )
    pd.DataFrame(results).to_csv(
        ROOT / "sensitivity.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    main()
