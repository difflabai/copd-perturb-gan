# Does inspiratory muscle training improve confidence in everyday balance?

Tounsi and colleagues randomized 35 men with moderate-to-very-severe COPD to eight weeks of endurance training with or without additional inspiratory muscle training. Extra training required two sets of 30 loaded breaths daily. Sixteen of 17 allocated to the add-on and 16 of 18 controls completed assessment. One participant per arm stopped after an exacerbation and one control stopped for personal reasons. GOLD stage is recorded in the public workbook. Pack-years, smoking cessation and women’s outcomes are unavailable there. The endpoint is confidence about balance during everyday activities, rated from 0 to 100. [Trial and CONSORT figure](https://doi.org/10.1371/journal.pone.0257595) · [Participant workbook](https://doi.org/10.6084/m9.figshare.16606721)

Final confidence averaged 88.1 with the add-on and 80.3 with endurance training alone. The raw difference was +7.8 points (95% CI −0.5 to +16.1). Adjusting for baseline gave **+7.3 points (+4.7 to +9.8)**. Possible scores for the three unobserved participants give an unadjusted sample difference ranging from +0.4 to +17.4. These bounds describe missing scores and omit sampling uncertainty. The investigators used blinded assessors. Participants knew whether they trained with the device, which matters for self-reported confidence. [Trial](https://doi.org/10.1371/journal.pone.0257595) · [Arm summaries](arms.csv) · [Estimates](clinical.json)

A separate COPD study estimated that a 19-point gain in the confidence scale could be perceived by patients and exceed measurement error. Applying that external threshold after the primary analysis, **1/16** assessed participants receiving the add-on and **0/16** controls reached it. Only 11 and 12 respectively had room to gain 19 points at baseline. A modest average shift can coexist with few large gains. The trial did not measure a reduction in falls. [Independent threshold study](https://pubmed.ncbi.nlm.nih.gov/26203790/) · [Threshold counts](arms.csv)

In this small trial, change in six-minute walking distance favored the add-on by 12.5 m (95% CI +0.4 to +24.6). In a separate double-blind multicentre trial, 219 people with COPD and inspiratory muscle weakness were randomized to rehabilitation with active or sham inspiratory training. The prespecified walking-distance difference was **+0.3 m (−13 to +14)**. That trial found better inspiratory strength and greater cycling endurance. The decision to add the daily device sessions should depend on the specific goal. A durable gain in walking or fewer falls is unestablished. [Multicentre randomized trial](https://pubmed.ncbi.nlm.nih.gov/29914940/)

## Can a baseline-only model predict the follow-up score?

Within each randomized arm, a salted hash of the participant key assigned people to two held-out folds. We fit both ParticleGAN settings to the pooled baseline and follow-up scores of complete participants in the other fold. Each fit was blinded to treatment assignment. The kernel readout used 4,096 generated pairs per fit to estimate the follow-up score conditional on baseline. We averaged seeds 22 and 251 within each setting. The empirical kernel uses the same readout on observed training records. All reported errors use actual participants. Lower root mean squared error (RMSE) is better.

| Method | Fold 1 RMSE | Fold 2 RMSE |
| --- | ---: | ---: |
| Training mean | 7.59 | 14.43 |
| Baseline carried forward | 9.01 | 10.93 |
| Linear regression | 3.64 | 6.01 |
| Empirical kernel | 6.48 | 10.92 |
| Primary | 8.32 | 10.39 |
| Challenger | 8.32 | 10.39 |

Neither ParticleGAN transport setting beat all four simple methods in both folds. The lowest-error simple methods were linear regression in fold 1 and linear regression in fold 2. Across the four matched seed-and-fold comparisons, 4 produced identical saved tensors when the transport settings changed. The primary model’s treatment-blinded residual contrast among 32 paired participants was +8.07 points, compared with +7.78 before adjustment. This cross-fitted contrast is exploratory. The clinical estimates above report their own sampling and missing-data uncertainty. [Protocol](PROTOCOL.md) · [Errors, coverage and absolute deviations](scores.csv) · [Residual contrasts](residuals.csv) · [Forecast hashes](prediction_hashes.csv) · [Training curves and weights](fits)

## Reproduce

Use the existing Python 3.11 [participant-outcomes environment](../participant_outcomes/requirements.txt), with the spreadsheet reader `openpyxl` for workbook sources. Run from the repository root. The trial reader downloads the published source, checks its SHA-256 and caches it under `PARTICIPANT_SOURCE_CACHE` when that variable is set.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/everyday_function/clinical.py
python -B research/everyday_function/score.py
```

To train one fit in a separate checkout, run `python -B research/everyday_function/forecast.py fit 0 primary 22`. The two folds, two shared transport settings and two seeds give eight fresh 3,000-update fits. The full treatment replay includes this study. [ALZ Unified v17 formulation](../patient_outcomes/formulation.json)
