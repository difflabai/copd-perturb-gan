# Does nutritional support after a COPD admission improve survival?

In NOURISH, 3/109 malnourished older adults admitted for COPD and assigned the high-protein drink died by day 90 after discharge, compared with 11/105 assigned placebo. That is 7.7 fewer recorded deaths per 100 (95% CI 1.0 to 15.3 fewer). Deaths were sparse, the COPD analysis was post hoc and readmissions showed no clear improvement. This warrants a dedicated survival and functional-recovery trial in malnourished patients after admission. A mortality benefit specific to COPD remains uncertain. [COPD subgroup](https://pubmed.ncbi.nlm.nih.gov/32921503/) · [Parent trial](https://doi.org/10.1016/j.clnu.2015.12.010)

## Who received what

All participants were at least 65 and malnourished by Subjective Global Assessment. The intervention began in hospital and continued for up to 90 days after discharge alongside usual care. Each prescribed serving provided 350 kcal, 20 g protein and 1.5 g calcium-HMB, alongside fat, carbohydrate and micronutrients. Placebo provided 48 kcal, 12 g carbohydrate and vitamin C. Both were prescribed twice daily. The trial tests that entire nutritional difference. The COPD subgroup showed a day-30 handgrip change of +1.56 versus −0.34 kg. The subgroup report gives no treatment effect by smoking history or cessation. In the parent trial, GOLD stage was unknown for 57/109 and 69/105 of the COPD participants. These data cannot establish lung repair or a change in airflow limitation. [COPD report](https://pubmed.ncbi.nlm.nih.gov/32921503/) · [Parent trial, Tables 1–2](https://doi.org/10.1016/j.clnu.2015.12.010)

## Is the mortality signal stronger in COPD?

The full study randomized 652. Its analysis included 313 versus 309 who received their allocation. The primary death-or-nonelective-readmission endpoint occurred in 84 versus 96 (26.8% versus 31.1%) and showed no clear difference. Mortality was a component, with 15 versus 30 recorded deaths. Outcomes were unavailable for 18 versus 19 participants. Serious adverse events were reported in 82 versus 92. [Parent trial](https://doi.org/10.1016/j.clnu.2015.12.010)

The parent trial identifies the same 109 and 105 patients by primary COPD admission diagnosis. Subtracting those patients and their deaths leaves 12/204 versus 19/204 among the remaining participants. The COPD risk ratio was 0.26, compared with 0.63 in the remainder. Their ratio was 0.42 (approximate 95% CI 0.10–1.74). This unadjusted interaction is compatible with a common relative effect. Smoking exposure, missing vital status by subgroup and participant-level covariates were unavailable for this calculation. A separate 81-person rehabilitation trial of another supplement in stable COPD with low muscle mass found no added benefit on its primary quadriceps strength outcome. [Subgroup arithmetic](subgroups.csv) · [Interaction](interaction.csv) · [Stable COPD trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5659064/)

## What the model predicted

Day 30 accounted for 2 versus 7 deaths. Only 1 versus 4 additional deaths were recorded by day 90, among 107 versus 98 people without a death recorded at day 30. ParticleGAN predicted a 1.3% chance of an additional recorded death in each arm. It had a lower Brier score (0.0246) than direct extrapolation (0.0284) or carrying counts forward (0.0251), but its confidence bounds included no improvement. The day-60 check overlaps the same patients. These forecasts provide no basis for selecting individual patients for treatment. [Forecasts](frozen.csv) · [Paired comparisons](comparisons.csv)

## Does nutrition improve recovery during an exacerbation?

In a single-center open-label Japanese trial, both groups received early pulmonary rehabilitation. The intervention added individualized nutrition support, including an oral supplement. Mean protein intake was 1.6 versus 1.2 g/kg and energy intake was 37.0 versus 28.3 kcal/kg. Of 42 randomized patients, 38 were analyzed, 19 per arm. At day 15 or earlier discharge, the additional gain in quadriceps strength relative to body weight was 5.5 points on the study’s %QS scale (approximate 95% CI 0.5–10.5). The six-minute walk difference was −8 m (−52 to +35). Limb strength improved, while a meaningful effect on walking remains uncertain. One person on the intervention reported diarrhea. Postdischarge mortality was outside the study’s follow-up. [Randomized rehabilitation trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10934675/) · [Welch intervals from reported changes](setting_effects.csv)

The EFFORT lower-respiratory-infection subgroup tested individualized nutrition support in nutritionally at-risk medical inpatients. At 30 days after enrollment, 18/198 versus 22/180 had died, a crude difference of −3.1 percentage points (95% CI −9.6 to +3.1). The published adjusted odds ratio was 0.47 (95% CI 0.17–1.27). Only 91 of the 378 had known COPD. This comparison provides context for general nutrition support during illness. Its population, treatment and time origin differ from the NOURISH postdischarge COPD comparison. Treatment effects by smoking exposure or cessation are unavailable for these comparisons. [EFFORT subgroup](https://pmc.ncbi.nlm.nih.gov/articles/PMC7547398/) · [Published arm data](setting_data.csv)

## Does fitting the two arms separately help?

The separate primary fits predicted 11.9 fewer cumulative deaths per 100 assigned the NOURISH drink at day 90, compared with 7.7 fewer recorded. Both active-arm seeds assigned zero probability to a death, despite two in the source arm and a further death during follow-up. The participant-weighted log loss worsened from 0.119 with the shared model to 0.221 with separate fits. The primary Brier score also worsened (0.0248 versus 0.0246). These small counts do not support using the fitted mortality difference for individual nutrition decisions. [Seed probabilities](arm_seed_risks.csv) · [Weighted scores](arm_weighted_scores.csv) · [Comparisons](arm_comparisons.csv)

This follow-up used the original source counts and eight fresh arm-specific fits. Each arm received 3,000 updates per variant and seed, doubling the total updates for a two-arm comparison. The subgroup and later trial outcomes were already public and the original forecast had already been scored when this comparison was designed. [Follow-up protocol](PROTOCOL.md) · [Model decision](arm_decision.json)

## Reproduction

The primary and challenger models use the ALZ Unified v17 recipe in ParticleGAN 0.16.2, 3,000 updates each and seeds 22 and 251. Changing the treatment arm changed the continuous generator scores in every fit. With the same random inputs for both arms, none of the 4,096 paired draws per fit changed its binary event classification. [Matched-draw check](arm_diagnostics.csv) For a same-cohort forecast the already recorded events can still produce different cumulative probabilities. The clinical comparisons use published counts. These retrospective forecasts use the source counts and duration alone. [Design](PROTOCOL.md) · [Formulation](../patient_outcomes/formulation.json) · [Fit receipts and learning curves](fits/) · [Per-seed probabilities](seed_risks.csv)

Run from the repository root using the treatment research environment.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/nutrition_outcomes/analyze.py freeze
python -B research/nutrition_outcomes/analyze.py score
python -B research/nutrition_outcomes/diagnostics.py
python -B research/nutrition_outcomes/arm_models.py freeze
python -B research/nutrition_outcomes/arm_comparison.py
python -B research/nutrition_outcomes/setting_effects.py
python -B research/nutrition_outcomes/clinical.py
python -B research/replay_treatment.py
```

To refit one arm from its original study counts, run `python -B research/nutrition_outcomes/arm_models.py fit active primary 22` in a fresh checkout. Use `comparator` for the control arm, `challenger` for the second variant, and `251` for the second seed.
