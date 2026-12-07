# Survival without a recorded COPD readmission

Fifteen of 28 people assigned to the Taking Charge home session and 10/28 controls were alive at twelve months with zero recorded hospital-treated COPD exacerbations. The 17.9-point difference had a 95% interval from −7.8 to +40.5 points. Three intervention participants with this favorable recorded outcome withdrew. Allowing any of those three to have an unrecorded admission reduces the difference to as little as +7.1 points in this sample. That sensitivity analysis does not remove population sampling uncertainty. [Original trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC10024904/) · [Source data](https://doi.org/10.7910/DVN/GKH6X6)

Counting people and counting admissions answer different questions. Thirteen intervention participants and fifteen controls had at least one severe exacerbation. Five versus seven had repeated events. The intervention arm nevertheless accumulated 32 hospital-treated exacerbations, compared with 29 in controls. The original trial’s primary analysis of all moderate and severe exacerbations gave a rate ratio of 0.93 (95% CI 0.69–1.26). Keep first admission, recurrent admissions and death visible when judging this program.

## Randomized arm comparison

| Measure | Result |
| --- | --- |
| Participants meeting the goal, intervention / comparator | 15/28 and 10/28 |
| Observed intervention-minus-comparator difference | +17.9 percentage points |
| 95% Newcombe interval among individually known outcomes | -7.8 to +40.5 points |
| Difference allowing all feasible outcomes among the randomized allocations | +17.9 to +17.9 points |

The randomized bounds describe missing outcomes in this sample. The confidence interval describes sampling uncertainty among people with known outcomes. The source data and the separate randomized trials below were already public.

## Held-out forecasts

From the training participants, estimate how the second outcome varies with the original score. Apply this relationship to each arm’s score distribution. Held-out participants supply only their assignment for forecasting and their actual outcome for scoring. The direct baseline uses the goal outcomes observed in the training arm. Lower values are better for both metrics. The Brier score is the mean squared error of a forecast probability against the binary participant outcome. The arm-difference metric gives the two folds equal weight.

| Forecast | Participant Brier score | Mean error in the arm difference, percentage points |
| --- | ---: | ---: |
| ParticleGAN primary and the fitted score-to-goal relationship | 0.2451 | 7.71 |
| ParticleGAN challenger and the fitted relationship | 0.2451 | 7.61 |
| Observed score distributions and the same relationship | 0.2453 | 10.19 |
| Observed goal rate in each arm | 0.2411 | 7.14 |
| Arm rates halfway toward the pooled goal rate | 0.2425 | 8.93 |
| Pooled goal rate | 0.2481 | 17.86 |

The primary model predicted arm differences of +6.3 and +14.0 points. The held-out differences were +21.4 and +14.3. Direct arm rates had the smallest error on both metrics. The comparison provides no basis for prognostic use in individual patients. [Protocol](PROTOCOL.md) · [Fold predictions](results.json) · [Native outcome counts](native_counts.json)

## Independent randomized evidence

Benzo and colleagues randomized 215 people after a COPD admission. Their program combined motivational interviewing by phone, an action plan and exercise advice. Confirmed COPD readmission was 15.4% versus 27.7% at six months. The adjusted twelve-month odds ratio was 0.60 (95% CI 0.30–1.20). Aboumatar and colleagues evaluated another three-month hospital-initiated program. In their corrected report it **increased** six-month COPD-related hospitalizations and emergency visits by 0.68 events per participant (95% CI 0.22–1.15). These packages, comparators and endpoints differ from the single Taking Charge session. A generic self-management label is insufficient to predict readmission benefit. [Benzo et al., Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5027231/) · [Aboumatar et al., corrected trial](https://jamanetwork.com/journals/jama/fullarticle/2752467) · [Retraction of the reversed arm comparison](https://jamanetwork.com/journals/jama/fullarticle/2752474)

## Reproduce

Use the [parent study environment](../README.md#reproduce-the-comparison) to replay the eight ParticleGAN fits with the checked ALZ formulation. In this directory, run the following commands to download the pinned source, verify the original folds, rebuild the anonymous paired counts and reproduce the goal forecasts. Each command compares its output with the archive by default.

```sh
python -B pair_outcomes.py
python -B evaluate_goals.py
```
