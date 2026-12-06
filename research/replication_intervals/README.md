# Does overnight oxygen delay death or long-term oxygen use in COPD?

In INOX, **48/123** people assigned overnight oxygen and **50/119** assessed controls died or qualified for long-term oxygen by three years. The estimated benefit was 3.0 fewer events per 100 (95% CI −9.1 to +15.1). Recruitment stopped after 243 of the planned 600 randomizations.

## What the trials measured

The 76-person Chaouat trial studied sleep-related desaturation with mild-to-moderate daytime hypoxemia. Over a mean 35 months, 19/41 participants receiving nocturnal oxygen and 14/35 controls died or required long-term oxygen. The trial reported nine versus seven deaths and 12 versus ten long-term oxygen starts. Those components overlap. The composite counted each person once. [Chaouat trial, pp. 1005–1006](https://publications.ersnet.org/content/erj/14/5/1002.full.pdf)

INOX enrolled people with COPD who spent at least 30% of a night below 90% saturation and did not qualify for long-term oxygen while awake. It compared overnight oxygen with ambient air from a sham concentrator. The protocol required a smoking history and six months without smoking before enrollment. Twelve people resumed smoking during the study. Among 123 assigned oxygen and 120 assigned sham, one control was lost after 2.5 years. If that person did or did not meet the composite by year three, the all-randomized point difference would be 2.6–3.5 fewer events per 100. Sampling uncertainty was much larger. The trial’s 95% interval still allows a benefit of ten events per 100, as well as a small increase in events. [INOX trial and flow diagram](https://www.nejm.org/doi/full/10.1056/NEJMoa2013219) · [Smoking and oxygen eligibility](https://pubmed.ncbi.nlm.nih.gov/28069009/) · [Missing outcome](sensitivity.csv)

Oxygen users averaged seven hours of concentrator use per night while receiving the intervention. During the first three years 27 assigned oxygen and 26 assigned sham stopped the intervention. The published evidence does not establish a survival or progression benefit for routine treatment of isolated nocturnal desaturation. Severe chronic daytime hypoxemia is a different decision, with separate randomized survival evidence for long-term oxygen. In LOTT, a separate trial of moderate resting or exertional desaturation, investigators recorded 23 trips over equipment and six fires or burns. Those events illustrate equipment burden and do not provide an INOX-specific harm rate. [INOX adherence](https://www.nejm.org/doi/full/10.1056/NEJMoa2013219) · [MRC severe hypoxemia trial](https://pubmed.ncbi.nlm.nih.gov/6110912/) · [LOTT safety report](https://www.nejm.org/doi/full/10.1056/NEJMoa1604344)

## How well did the pilot predict the next trial?

The pilot’s standardized effect was outside the training range. An unrestricted ParticleGAN forecast nevertheless gave 15.4 fewer events per 100. The earlier range check instead carried forward the pilot estimate of 6.3 more events per 100. The later trial recorded 3.0 fewer. Predicting no difference had the smallest point error, while the range-check rule had the lowest interval score. The range-check forecast extended only to 6.3 fewer events per 100, below the illustrative ten-event benefit. INOX’s confidence interval for the treatment effect extended to 15.1 fewer. Covering the observed trial estimate provides too little evidence to dismiss a clinically important underlying benefit. [Decision thresholds](decisions.csv)

All entries below are in percentage points. Positive estimates favor treatment. The 80% range predicts the later trial estimate. A lower interval score rewards a narrower range and penalizes missing the observation.

| Method | Forecast | 80% range | Absolute error | Interval score |
| --- | ---: | ---: | ---: | ---: |
| No effect | 0.0 | -47.0 to 47.0 | 3.0 | 94.0 |
| Repeat pilot effect | -6.3 | -20.0 to 7.3 | 9.3 | 27.3 |
| Half the pilot effect | -3.2 | -30.0 to 23.7 | 6.2 | 53.7 |
| Linear regression | 14.6 | -19.3 to 48.5 | 11.6 | 67.8 |
| Observed-data kernel | 26.9 | 3.4 to 50.3 | 23.9 | 50.7 |
| ParticleGAN primary | 15.4 | -16.2 to 47.0 | 12.4 | 63.2 |
| ParticleGAN challenger | 15.4 | -16.2 to 47.0 | 12.4 | 63.2 |
| ParticleGAN with range check | -6.3 | -19.0 to 6.3 | 9.3 | 25.3 |

The model used four existing ParticleGAN 0.16.2 checkpoints from the ALZ Unified v17 training workflow, with two settings and seeds 22 and 251. Eight drug programs from the other two disease areas supplied the training examples. Four historical drug programs in this disease supplied the calibration errors. The largest absolute error sets the 80% range. Four programs cannot support a finite 90% range by the same rank calculation. The nominal percentage assumes the new program and calibration programs have comparable error distributions. The intervals cover estimates in other trials, which include sampling error. They do not describe variation in individual treatment benefit. [Training and calibration design](PROTOCOL.md) · [Four calibration programs](calibration.csv) · [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/9fe5d55d3a809f51864af7b0b6077dc4d529fe8f)

We also applied the widths to the earlier vitamin D and RSV vaccination validation results. The summary gives each program equal weight and averages multiple cohorts within a program first. These three programs per disease provide a retrospective check on calibration. They cannot establish a reliable long-run coverage rate. Neither ParticleGAN setting beat every simple method on both point error and interval score for the new trial. [All external estimates](external_checks.csv) · [Program-weighted summary](external_summary.csv) · [Clinical decision thresholds](decisions.csv)

## Reproduce

From the repository root, run the following commands. The forecast reads calibration outcomes from earlier programs. It runs without the new trial outcome file.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/replication_intervals/forecast.py
python -B research/replication_intervals/evaluate.py
python -B research/replication_intervals/sensitivity.py
python -B research/verify_formulation.py --check-pypi
```
