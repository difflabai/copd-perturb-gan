# How much did adding formoterol to aclidinium ease breathlessness?

ACLIFORM and AUGMENT enrolled adults aged 40 or older with moderate-to-severe COPD, current or former cigarette use of at least 10 pack-years, and post-bronchodilator FEV₁ of 30% to less than 80% predicted. Each trial compared aclidinium 400 micrograms, formoterol 12 micrograms, the fixed combination of those doses, and placebo, twice daily over 24 weeks. The lower combination dose is a separate randomized arm outside this comparison. [ACLIFORM](https://clinicaltrials.gov/study/NCT01462942?tab=results) · [AUGMENT](https://clinicaltrials.gov/study/NCT01437397?tab=results)

| At week 24 | ACLIFORM | AUGMENT |
| --- | ---: | ---: |
| Combination minus aclidinium, Transition Dyspnea Index (higher is better) | +0.396 | +0.459 |
| Combination minus placebo, TDI (95% CI) | +1.293 (0.728 to 1.859) | +1.436 (0.854 to 2.018) |
| Combination minus aclidinium, St George’s Respiratory Questionnaire (lower is better) | −1.363 | −0.130 |
| Completed, combination versus aclidinium | 351/385 vs 335/385 | 272/338 vs 268/340 |
| Withdrew for an adverse event, combination versus aclidinium | 12/385 vs 11/385 | 21/338 vs 16/340 |

Both trials found modest average incremental relief of breathlessness. The pooled report also found higher mean TDI on the combination than on aclidinium at week 24 (P < 0.05). Among assessed participants, ≥1 unit of individual TDI improvement occurred in 61.9% on the combination, 55.7% on aclidinium, 57.0% on formoterol and 40.3% on placebo. The adjusted odds ratios of reaching that threshold versus each single drug were about 1.3 and statistically uncertain. For an add-on decision, the direct symptom measurements support a modest average benefit with variable individual response. The withdrawal counts concern events that led people to leave the trial. [Registered symptom contrasts](symptom_contrasts.csv) · [Pooled symptom analysis, Figure 2 and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4531806/)

The event modeled below is all-cause noncompletion. The four categories distinguish completion, adverse-event withdrawal, lack-of-efficacy withdrawal and other reasons for leaving. Completion and dyspnea measure different outcomes. The equal-trial average change in completion with the add-on was +2.9 percentage points (approximate 95% CI −0.9 to +6.7). These 24-week results leave long-term function and survival unresolved. [Completion comparisons](completion_replication.csv) · [ACLIFORM arm contrasts](acliform/contrasts.csv) · [AUGMENT arm contrasts](augment/contrasts.csv)

## Forecasting the combination arm

The previous four-arm study, TORCH, supplied one development case. We used its combination outcomes to choose a ParticleGAN weight for each empirical rule. We locked these weights before training on the new trial arms. Only placebo and the two single-treatment arms entered the new fits and forecasts. Within each source arm, two seeds and two settings used the ALZ Unified v17 formulation on ParticleGAN 0.16.2 for 3,000 updates and 4,096 draws per fit. All comparisons use randomized participants as the unit of evidence. [Frozen protocol](PROTOCOL.md) · [Development losses and weights](calibration.csv) · [ALZ formulation](../patient_outcomes/formulation.json)

The additive rule sums each drug’s change in outcome probabilities. The odds rule multiplies the category odds ratios. The calibrated rule mixes predictions from observed counts and ParticleGAN. The guarded rule gives the model zero weight if it misses a documented source category or predicts a source event rate outside the Wilson interval for the observed proportion. Lower absolute event-rate error and lower multinomial log loss are better. All loss intervals condition on the frozen forecasts.

### ACLIFORM

| Forecast | Model weight | Predicted event rate | Absolute error (percentage points) | Log loss |
| --- | ---: | ---: | ---: | ---: |
| Empirical, additive | 0 | 7.57% | 1.260 | 0.36002 |
| ParticleGAN, additive | 1 | 0.00% | 8.831 | 2.44014 |
| Calibrated, additive | 0.25 | 5.68% | 3.153 | 0.36695 |
| Guarded, additive | 0 | 7.57% | 1.260 | 0.36002 |
| Empirical, multiplicative odds | 0 | 9.11% | 0.280 | 0.36167 |
| ParticleGAN, multiplicative odds | 1 | 2.17% | 6.660 | 0.46629 |
| Calibrated, multiplicative odds | 0.25 | 7.38% | 1.455 | 0.36562 |
| Guarded, multiplicative odds | 0 | 9.11% | 0.280 | 0.36167 |

The observed combination event rate was 8.83%. For the aclidinium-only arm the model predicted 4.46% versus 12.99% observed (Wilson interval 9.99% to 16.71%). Neither guarded forecast improved both metrics over its matched empirical rule. [All empirical benchmarks and both model settings](acliform/scores.csv) · [Source-arm checks](acliform/source_checks.csv) · [Paired loss differences](acliform/matched.csv)

### AUGMENT

| Forecast | Model weight | Predicted event rate | Absolute error (percentage points) | Log loss |
| --- | ---: | ---: | ---: | ---: |
| Empirical, additive | 0 | 12.09% | 7.436 | 1.01818 |
| ParticleGAN, additive | 1 | 5.64% | 13.882 | 0.81237 |
| Calibrated, additive | 0.25 | 10.48% | 9.048 | 0.71744 |
| Guarded, additive | 0 | 12.09% | 7.436 | 1.01818 |
| Empirical, multiplicative odds | 0 | 14.47% | 5.056 | 0.67753 |
| ParticleGAN, multiplicative odds | 1 | 9.47% | 10.059 | 0.71427 |
| Calibrated, multiplicative odds | 0.25 | 13.22% | 6.307 | 0.68090 |
| Guarded, multiplicative odds | 0 | 14.47% | 5.056 | 0.67753 |

The observed combination event rate was 19.53%. For the aclidinium-only arm the model predicted 14.76% versus 21.18% observed (Wilson interval 17.17% to 25.83%). Neither guarded forecast improved both metrics over its matched empirical rule. [All empirical benchmarks and both model settings](augment/scores.csv) · [Source-arm checks](augment/source_checks.csv) · [Paired loss differences](augment/matched.csv)

The previous COPD trial concerned mortality. These trials concern completion and withdrawal reasons. Reusing a weight across different clinical outcomes is an exploratory test. In both trials the 25% additive mixture increased absolute noncompletion error versus observed source frequencies. In AUGMENT it still lowered multinomial loss by improving the distribution across withdrawal reasons. The source check reverted both trials to the empirical forecast. The symptom comparisons come from separate measurements. A weight learned from one prior trial cannot establish a generally reliable treatment rule.

## Reproduce

From the repository root, use the [shared study environment](../clinical_response_replication/README.md). The calibration reads only the preceding study. Freeze reads the three source arms and their saved fits. Score opens the reserved combination outcomes.

```sh
python research/verify_formulation.py --check-pypi
python research/calibrated_combination/calibrate.py
python research/calibrated_combination/validate.py freeze
python research/calibrated_combination/validate.py score
python research/calibrated_combination/symptom_effects.py
```

To retrain a saved fit, run `python research/calibrated_combination/fit_regimen.py acliform neither primary 22`. To verify source counts, download the registry JSON and pass its local path to `python research/calibrated_combination/verify_source.py`. [Study NCT01462942](https://clinicaltrials.gov/api/v2/studies/NCT01462942) · [Study NCT01437397](https://clinicaltrials.gov/api/v2/studies/NCT01437397)
