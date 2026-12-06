# Does diaphragmatic stimulation add a measurable daily-activity benefit in COPD?

In a 24-person COPD workbook, active diaphragmatic stimulation added to myofascial release improved the daily-activity limitation score by 3.0 points more than sham after baseline adjustment (95% CI 1.7–4.4). All 12 participants in each arm improved by at least three points. The difference concerns the size of improvement.

The dataset authors describe computer-randomized assignment to active or sham transcutaneous electrical diaphragmatic stimulation, with myofascial release in both arms. The active arm started with more limitations (37.25 versus 34.67 LCADL points). At follow-up scores averaged 26.58 and 27.00. Within-person improvements averaged 10.67 and 7.67 points. The difference in change was 3.00 points (95% CI 1.79–4.21). The public file has 12 complete records per arm. It supplies no longer-term activity, exacerbation, smoking exposure, adherence or adverse-event data. It also lacks a separate participant identifier, so the split uses row positions in the checksummed original file. [Original workbook and allocation method](https://doi.org/10.17632/dd887vgs6j.1) · [Observed arm means, with the scale oriented toward benefit](arms.csv)

A separate pulmonary-rehabilitation study estimated a three-point decline in total LCADL as important to an individual. Here all participants improved by at least three points and all also improved by at least four. The three-point responder-rate difference was zero (95% CI −24.2 to +24.2 per 100). A different randomized comparison in 60 men with stage II–III COPD found diaphragm thickening with stimulation and no clear exercise-capacity benefit. That study compared stimulation with active inspiratory muscle training. The 24-person result supports an independent sham-controlled test with follow-up activity and tolerability outcomes before routine use. [LCADL important difference](https://www.sciencedirect.com/science/article/abs/pii/S0031940618302773) · [Responder counts](events.csv) · [Independent randomized comparison](https://pubmed.ncbi.nlm.nih.gov/40478627/)

## How much does baseline function explain?

The endpoint was improvement on the London Chest Activity of Daily Living scale (LCADL). ANCOVA adjusted for baseline London Chest Activity of Daily Living score and baseline FEV1. Positive differences favor the first arm. For LCADL the code reverses the sign before modeling. The intervals use HC3 robust standard errors. They describe complete records and do not correct for selection, multiple outcomes or missing participants.

| Comparison | Difference in change (95% CI) | Baseline-adjusted difference (95% CI) |
|---|---:|---:|
| Active stimulation versus Sham stimulation | 3.00 (1.79 to 4.21) | 3.03 (1.68 to 4.37) |

Nine of 12 actively treated participants had a baseline score and FEV1 jointly within the sham group’s range. Equally good pretreatment matches gave 3.11 to 3.22 points of additional improvement. The interaction with baseline limitations was close to zero and imprecise. The data support replication of a mean difference and provide no established subgroup rule. [All clinical contrasts](effects.csv) · [Baseline overlap and matching sensitivity](overlap.csv)

## Did ParticleGAN improve prognosis?

The test forecast each reserved comparison participant’s follow-up using only pretreatment measures. Each fold’s training data contained comparison participants from the opposite fold. The analysis used 12 distinct comparison participants across the two test folds. A participant’s post-treatment outcome never entered their own forecast. Errors below are in LCADL points, lower is better. Smaller values indicate more accurate forecasts. [Errors by fold](scores.csv) · [Arm-level differences after prognostic adjustment](residuals.csv)

| Forecast | Mean absolute error | Root mean squared error |
|---|---:|---:|
| Carry baseline forward | 7.67 | 7.75 |
| Baseline plus mean control change | 1.00 | 1.25 |
| Mean control follow-up | 6.72 | 8.98 |
| Linear regression | 1.07 | 1.33 |
| Kernel on the observed controls | 3.86 | 5.19 |
| ParticleGAN primary | 3.74 | 5.13 |
| ParticleGAN challenger | 3.74 | 5.13 |

The primary model failed the requirement to beat every simple method on both metrics overall and in each fold. For each paired seed in both folds, the primary and challenger yielded exactly equal generator, critic and prior tensors. Their agreement provides no independent confirmation. The models estimate prognosis under comparison care. Identifying who benefits from assignment requires a credible treatment interaction. [Model decision](decision.json) · [Paired tensor comparisons](fit_comparison.csv) · [Interaction estimates](effects.csv)

## Reproduction

The two seeds (22 and 251) and two configurations use the shared ALZ Unified v17 trainer on ParticleGAN 0.16.2 for 3,000 updates each. Install the study requirements, then run the commands below from repository root. The reader fetches the original workbook and checks its SHA-256 digest. The repository stores aggregate results, model weights and their training receipts. The prognostic comparison was retrospective. The linked event counts and the range over equally good matches are exploratory. [Registered analysis and amendments](PROTOCOL.md) · [Sources and field definitions](design.json) · [ALZ model settings](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/baseline_prognosis/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/baseline_prognosis/clinical.py
python -B research/baseline_prognosis/patient_events.py
python -B research/baseline_prognosis/evaluate.py
python -B research/baseline_prognosis/compare_fits.py
python -B research/verify_formulation.py --check-pypi
```

To refit a single checkpoint, run `python -B research/baseline_prognosis/learn.py fit 0 primary 22` in an isolated checkout. The two folds, variants and seeds are listed in the training receipts.
