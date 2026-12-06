# How much time does home ventilation add before a first readmission or death?

HOT-HMV randomized 116 people with severe COPD who still had PaCO₂ above 53 mm Hg and hypoxemia when reassessed 2–4 weeks after resolution of respiratory acidemia. Adding nocturnal home noninvasive ventilation (NIV) to home oxygen delayed the first readmission or death. The 12-month risks were **63.4% versus 80.4%**, an absolute reduction of 17.0 percentage points (95% CI 0.1 to 34.0). The adjusted hazard ratio was 0.49 (95% CI 0.31 to 0.77). Death alone occurred in 16/57 versus 19/59, a difference of 41 fewer per 1,000 (unadjusted 95% interval 203 fewer to 124 more). Among participants assessed, median ventilator use was 4.7 hours per night at six weeks and 7.6 hours at 12 months. [HOT-HMV randomized trial](https://doi.org/10.1001/jama.2017.4451)

**Time gained before the first event.** We integrated the two published Kaplan–Meier step curves up to each horizon. Over 12 months, that yields **6.42 versus 3.57 months alive before first readmission or death**, a difference of 2.85 months (about 87 days). The corresponding gains through months three and six were 19 and 43 days. The extracted curves reproduce the published medians of 4.3 versus 1.4 months and both one-year risks to their reported precision. This summary ends at the first event. It cannot estimate total hospital days or additional days of life. Individual event and censoring records were unavailable for estimating uncertainty in the area difference. The trial’s confidence intervals above describe its reported treatment effects. [Original Figure 2](https://discovery.ucl.ac.uk/id/eprint/1555708/7/Rehal_jama_Murphy_2017_oi_170040.pdf#page=7) · [Curve steps](curve_steps.csv) · [Integrated times](clinical.json)

**When to reassess.** In the earlier-selection RESCUE trial, eligibility began after more than 48 hours off acute ventilatory support, with a lower PaCO₂ threshold. Respiratory readmission or death occurred in 65% versus 64% at one year. HOT-HMV and RESCUE differed in eligibility, background oxygen and endpoint definition. They did not randomize patients to early versus later reassessment. The American Thoracic Society conditionally suggests reassessment at 2–4 weeks after resolution and screening for obstructive sleep apnea before long-term NIV. HOT-HMV excluded clinically significant sleep apnea and BMI above 35. [RESCUE randomized trial](https://doi.org/10.1136/thoraxjnl-2014-205126) · [ATS guideline](https://doi.org/10.1164/rccm.202006-2382ST)

## How accurately did the model predict later events?

The training trial observed 12/102 versus 31/93 deaths at one year in stable hypercapnic COPD. The primary model produced the same mortality forecast in both arms (21.6%), while transferring the trial’s measured rates predicted 11.8% versus 33.3%. The pooled source risk had the best point Brier score in HOT-HMV. Because both trials use a one-year horizon, carry-forward and the empirical time-based reference coincide. The mortality model did not generate the readmission-free time estimate above. [Stable hypercapnic COPD trial](https://pubmed.ncbi.nlm.nih.gov/25066329/)

| Evaluation | Arm | Recorded events in scored interval | Primary | Challenger | Empirical constant rate | Carry-forward |
|---|---|---:|---:|---:|---:|---:|
| HOT-HMV | NIV | 16/57 (28.1%) | 21.6% | 20.8% | 11.8% | 11.8% |
| HOT-HMV | control | 19/59 (32.2%) | 21.6% | 20.8% | 33.3% | 33.3% |

In the independent trial the score includes all randomized participants. The conditional generator used one source trial, two arms and no participant-level covariates. It gave identical binary event frequencies in both arms at each seed. [Forecasts by seed](seed_risks.csv) · [Evaluation counts](evaluation.csv)

Against the empirical constant-rate forecast, the primary model’s difference in equal-arm Brier loss was -0.00565 (95% bound -0.03595 to +0.02444). Against carry-forward it was -0.00565 (95% bound -0.03595 to +0.02444). Lower is better. The prespecified rule required the upper paired bound to be below zero for both comparisons. The model did not pass. The bounds treat the forecasts as fixed. [All six forecasts and scores](metrics.csv) · [Paired comparisons](comparisons.csv) · [Frozen protocol](PROTOCOL.md)

## Reproduce

The four new fits use released ParticleGAN 0.16.2 with the same ALZ `unified_v17` formulation, primary and challenger settings, and seeds 22 and 251. Each fit ran 3,000 updates. The event probability is the fraction of 4,096 draws above zero per arm and seed. Synthetic draws add no trial participants. The target reports were public when this retrospective protocol was written. [Exact formulation](../patient_outcomes/formulation.json) · [ParticleGAN 0.16.2](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay loads the fitted weights and checks all seven new outputs. To refit one model, run `python research/treatment_timing/train.py fit primary 22` in a separate checkout.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

To regenerate the curve data, download the linked UCL PDF and run `python research/treatment_timing/read_figure.py paper.pdf steps.csv` with Poppler installed. The extractor checks the PDF’s SHA-256 digest. An independent reading of the colored curves from a 288 dpi page rendering matched both one-year areas within 0.01 month.
