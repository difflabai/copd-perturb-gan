# Did itepekimab reduce exacerbations consistently in former smokers?

At 300 mg every two weeks, itepekimab reduced the annualized exacerbation rate by 27.1% in AERIFY-1 and 1.6% in AERIFY-2. ParticleGAN forecast a 30.4% reduction for both trials. Smoking history alone did not identify a reproducible benefit across these populations.

## What the randomized trials measured

The phase 2a trial tested added itepekimab against placebo in current and former smokers on maintenance inhalers. The overall moderate or severe exacerbation rate ratio was 0.81 (95% CI 0.61 to 1.07). The prespecified former-smoker subgroup had a ratio of 0.58 (0.39 to 0.85), compared with 1.09 (0.74 to 1.61) in current smokers. We used the former-smoker estimate because both phase 3 primary comparisons enrolled former smokers. [Phase 2a trial](https://doi.org/10.1016/S2213-2600(21)00167-3)

AERIFY enrolled former smokers with at least 10 pack-years, at least six months since cessation, persistent obstruction and recurrent exacerbations despite dual or triple inhaled therapy. On the two-week schedule, adjusted rates were 0.650 versus 0.891 events per person-year in AERIFY-1 (ratio 0.729, 95% CI 0.598 to 0.890), and 0.865 versus 0.879 in AERIFY-2 (ratio 0.984, 0.803 to 1.206). These correspond to about 24 and one fewer exacerbations per 100 patient-years. The primary observation window was up to 52 weeks. Serious treatment-emergent adverse events occurred in 18.2% versus 21.9% and 22.8% versus 22.4%, respectively. Neither measured rate establishes recovery of smoking-related structural damage. [Trial design](https://pubmed.ncbi.nlm.nih.gov/39319046/) · [AERIFY-1 results](https://clinicaltrials.gov/study/NCT04701983?tab=results) · [AERIFY-2 results](https://clinicaltrials.gov/study/NCT04751487?tab=results) · [Investigators’ safety report](https://doi.org/10.1093/ajrccm/aamag286.124)

## Could the earlier trial predict the later result?

Updating the historical prior with the early former-smoker result yielded a predicted rate ratio of 0.696. Directly using the four historical effects yielded 0.696 as well. Shrinkage improved on the phase 2 estimate in both trials. Across the two trials the zero-benefit forecast had the lowest average absolute log error. The identical forecasts cannot explain the contrast between the two phase 3 results. The historical priors use four trial effects from other drugs and update their forecasts using the earlier result for the new drug. The zero-benefit and own-trial forecasts serve as direct references. [Frozen numerical forecasts](frozen.csv) · [Trial-level errors](scored.csv)

| Forecast | Moderate or severe exacerbation rate ratio | Mean absolute error¹ |
| --- | ---: | ---: |
| Zero benefit | 1.0000 | 0.16611 |
| Earlier trial of the same drug | 0.5800 | 0.37862 |
| Gaussian historical prior | 0.6920 | 0.20206 |
| Four observed historical effects | 0.6960 | 0.19628 |
| ALZ unified_v17 primary | 0.6961 | 0.19617 |
| ALZ unified_v17 challenger | 0.6961 | 0.19617 |

¹ Errors use the log rate ratio. Both frozen transport settings produced the same forecasts to the recorded precision. The table averages within one external drug program. Public results were available when we selected this program, which limits inference about future trials. [Comparison](comparison.csv) · [Prespecified computation](PROTOCOL.md)

## Reproduce the comparison

Each project uses the same ALZ unified_v17 formulation and the released ParticleGAN 0.16.2. We reused both seeds from each of four historical training folds for each transport setting. Every historical drug appears in three of the four folds. We weighted the resulting distribution by the likelihood of the new drug’s early-trial estimate. The empirical reference applies the same weighting directly to the four observed historical effects. These draws all come from four historical trials. [Formulation](../patient_outcomes/formulation.json) · [Historical anchors](../trial_replication/anchors.csv) · [Checkpoint and draw hashes](checkpoint_receipts.csv)

From the repository root, use the pinned patient-outcomes environment and run the following commands. The first reads only the historical fit inputs, weights and early-trial observation. The second joins the frozen forecasts to the later outcomes. The integrated replay checks the generated files against the committed versions. [Early trial](early_trial.json) · [Later trials](later_trials.json)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/external_program/freeze.py
python research/external_program/score.py
```
