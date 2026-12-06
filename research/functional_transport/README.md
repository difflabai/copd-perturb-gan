# Can one rehabilitation trial predict who will fall short of a 30-metre walking gain in another?

When 26 of 51 COPD rehabilitation participants could be reassessed, the original ParticleGAN forecast found **4 of 11 documented shortfalls**. Prioritizing worse earlier function found 7. The most accurate simple score forecast had a mean absolute error of 14.6 metres, compared with 135.2 for ParticleGAN.

Continue to measure walking distance after rehabilitation. Anchoring brought the mean error down substantially but still identified only four of the eleven participants who gained less than 30 m. Ranking by shorter baseline walking distance found seven. The independent trial supports a short-term walking benefit from the more time-intensive program.

## Treatment and measured function

Tounsi and colleagues randomized 35 men with moderate-to-very-severe COPD to eight weeks of endurance training with or without additional inspiratory muscle training. Thirty-two completed the walking measurements. The source workbook records GOLD stage, with no individual smoking exposure. The baseline median walking distance in this cohort was 453 m. [Tounsi et al.](https://doi.org/10.1371/journal.pone.0257595) · [Participant workbook](https://doi.org/10.6084/m9.figshare.16606721)

The independent Xiamen trial randomized 58 people with stable COPD to whole-body breathing exercises with or without an extra daily 30 minutes of active cycle of breathing technique for approximately 90 days. The target baseline median was 310.5 m. A gain of at least 30 m occurred in 24/25 assigned the added program and 16/26 controls. The public workbook contains the 51 completers. Four of 29 assigned added training and three of 29 controls withdrew. Across all randomized participants the possible difference in 30-metre response ranges from +17.2 to +41.4 percentage points, depending on those seven outcomes. The greater prescribed exercise time limits attribution to the technique itself. Smoking history, individual cessation status and an arm-specific harms table were unavailable. Test performance measures exercise capacity. The trial did not establish longer-term daily activity or lung repair. [Target trial and data](https://doi.org/10.1371/journal.pone.0349597) · [Walking-test standard](https://publications.ersnet.org/content/erj/44/6/1428.full)

## What a follow-up service could detect

The measured shortfall was gaining less than 30 metres on the six-minute walk test. For interpretation, the 30-metre threshold applies to within-person change. We froze the half-capacity ranking before extracting the target outcomes for scoring. The records had already been public. Training used the source cohort alone. No participant contributed to both cohorts. Treatment assignment was excluded from the model. A ranking determines who would be called in this exercise. The study did not randomize reassessment or measure a benefit caused by making the call. [Frozen order](https://github.com/difflabai/copd-perturb-gan/commit/1a3d90a) · [Protocol](PROTOCOL.md)

| Forecast | Endpoint error, metres | Found | Known missed | Maximum missed if all unassessed unknowns had a shortfall |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN primary | 135.23 | 4 | 7 | 7 |
| ParticleGAN challenger | 135.23 | 4 | 7 | 7 |
| Earlier measurement | 43.89 | 6 | 5 | 5 |
| Earlier measurement plus mean change | 14.64 | 6 | 5 | 5 |
| Linear regression | 16.17 | 7 | 4 | 4 |
| Empirical kernel | 31.05 | 7 | 4 | 4 |
| Source mean | 113.49 | 4 | 7 | 7 |
| Worse earlier function first | — | 7 | 4 | 4 |

The primary order needed 45, 48, 50 assessments to capture 80%, 90% and all recorded shortfalls, respectively. Worse earlier function first needed 44, 47, 50. These workload figures are specific to the observed participants. All 51 workbook participants had paired measurements for absolute-error scoring. The clinical analysis retains all randomized arms and reports missing-status bounds. [Allocation counts](allocation.csv) · [Arm contrasts](decision.json) · [Alternative functional outcomes](secondary.csv) · [Workload](workload.csv)

## Does anchoring to measured function improve transport?

After seeing the initial COPD error, we tested a correction in all three diseases. The ordinary model averages generated follow-up measurements from people with similar starting scores. The corrected version instead averages their changes, then adds that change to the target participant’s observed starting score. We kept the generated pairs, kernel, seeds and training formulation fixed. Applied to this original target, the correction gave an error of **16.02 metres**, compared with 135.23 before correction. Reversing which cohort trained the model gave **18.39** with the correction and 106.23 without it. Both cohorts had been examined before this additional test.

| Readout | Original direction MAE | Reverse direction MAE | Original direction found / observed shortfalls in the paired subset |
| --- | ---: | ---: | ---: |
| ParticleGAN | 135.23 | 106.23 | 4/11 |
| ParticleGAN, anchored | 16.02 | 18.39 | 4/11 |
| Challenger, anchored | 16.02 | 18.39 | 4/11 |
| Empirical kernel | 31.05 | 74.78 | 7/11 |
| Empirical kernel, anchored | 15.10 | 23.26 | 7/11 |
| Linear regression | 16.17 | 19.70 | 7/11 |
| Earlier measurement plus mean change | 14.64 | 15.56 | 6/11 |

The middle 90% of measured starting scores in the source cohort spanned 180.0–564.9. The corresponding generated interval was 448.4–455.4 after pooling equal draws from the two seeds. It contained 0 of 51 measured external starting scores, compared with 51 inside the source cohort’s interval. The generated pairs concentrated near 452 m and poorly represented the starting distances of the target group. Anchoring restored the measured starting distance in the forecast. [Observed and generated starting-score distributions](support.csv)

Each direction trains four fits on paired observations. At 300, 1,000 and 3,000 updates, the original fits’ average distances between the generated and training means in standardized units were 0.255, 0.317 and 0.301. Both transport settings gave the same primary-direction predictions to the recorded precision. Reversing the cohorts changes the population, intervention and follow-up setting. Numerical agreement across seeds and settings is a reproducibility check. Sampling intervals use actual participants. Neither direction estimates an individual treatment effect. [Both directions](anchor_scores.csv) · [Paired bootstrap error differences](paired_errors.csv) · [Source and target measurement ranges](coverage.json)

## Reproduction

Use the participant-outcomes environment with the published study readers. The protocol uses the released ParticleGAN 0.16.2 wheel, the exact ALZ Unified v17 formulation, two settings, seeds 22 and 251 and 3,000 updates per fit. The downloaded public study data are checked against their recorded SHA-256 values. Committed input projections allow the primary predictions to be reproduced without the target follow-up measurements. The workbook and data links above identify the original investigators. [Input definitions and hashes](design.json) · [Formulation](../patient_outcomes/formulation.json)

```sh
python -B research/functional_transport/forecast.py
python -B research/functional_transport/anchor.py freeze
python -B research/functional_transport/anchor.py score
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
