# Does inspiratory muscle training add walking benefit to COPD rehabilitation?

In the eight-week pilot, walking distance increased 42.25 metres with inspiratory plus endurance training and 29.75 metres with endurance training alone. A larger sham-controlled trial in people with inspiratory weakness found 0.3 metres of additional walking benefit on average (95% CI −13 to 14).

## What participants experienced

Tounsi and colleagues randomized 35 men with moderate to very severe COPD to endurance training three times per week, with or without daily inspiratory resistance training. The public workbook includes paired baseline and eight-week measurements for 16/17 and 16/18. Two participants left after exacerbations and one for personal reasons. Individual smoking exposure and cessation histories were unavailable. [Tounsi trial](https://doi.org/10.1371/journal.pone.0257595) · [Source workbook](https://doi.org/10.6084/m9.figshare.16606721)

Maximal inspiratory pressure rose 22.94 versus 1.69 cmH₂O. Fifteen of 16 versus zero of 16 gained at least 13.5 cmH₂O, an externally estimated threshold in severe COPD. Fifteen versus ten gained at least 30 walking metres. Fourteen versus zero crossed both thresholds, while ten controls walked at least 30 metres farther without crossing the pressure threshold. These paired measurements show how often the outcomes coincided. They cannot identify how far any individual would have walked under the other assignment. [Threshold study](https://pubmed.ncbi.nlm.nih.gov/37186772/) · [Linked outcomes](clinical.csv) · [Contrasts and missing-outcome bounds](responder_contrasts.csv)

Charususin and colleagues randomized 219 people with COPD and inspiratory weakness to active or sham inspiratory training during pulmonary rehabilitation. The primary walking endpoint included 89 versus 85 people. The 0.3-metre difference and its confidence interval exclude a 30-metre average incremental benefit in that setting. Respiratory muscle strength improved with active training. Secondary testing found 75 seconds more improvement in cycling endurance (95% CI 1 to 149), with less breathlessness at the same cycling time. Those outcomes support studying the add-on for sustained exertion in people with inspiratory weakness. Walking distance remains the direct endpoint for an ability to walk farther. [Charususin randomized trial](https://doi.org/10.1136/thoraxjnl-2017-211417)

## Can baseline prediction improve the treatment comparison?

Ridge regression had the lowest held-out prediction error, 16.68 versus 17.55 metres walked in six minutes for ParticleGAN. Ridge regression gave the smallest standard error for the treatment comparison (5.66 versus 5.90). Both ParticleGAN settings produced the same forecasts at the recorded precision. Neither passed the predeclared rule. Each participant’s forecast used the baseline endpoint and one additional baseline measure from that person, with all model parameters fitted on the other fold’s participants. The model learned change without treatment assignments. All forecasts were frozen before scoring. The two fits per setting used seeds 22 and 251. Each ran 3,000 updates on ParticleGAN 0.16.2 with the ALZ Unified v17 recipe and adapter. These are participant splits within a single trial. [Protocol](PROTOCOL.md) · [Frozen forecasts and weights](https://github.com/difflabai/copd-perturb-gan/commit/ba0f0ad42f0a2d25e60bc40a405c9b306eb26885) · [Results by fold](folds.csv)

In the table, prediction error (RMSE), benefit and standard error (SE) are in metres walked in six minutes. Positive contrasts favor the add-on. The residual contrasts and 95% intervals treat the forecasts as fixed. ANCOVA fits a common baseline slope and uses an HC3 standard error. It does not supply an independent prediction for a held-out participant.

| Method | RMSE | Benefit (95% CI) | SE | Analyzable per arm, normal / t |
| --- | ---: | ---: | ---: | ---: |
| Unadjusted follow-up | — | 10.62 (-73.09 to 94.34) | 40.86 | 233 / 234 |
| Change from baseline | 39.76 | 12.50 (0.79 to 24.21) | 5.73 | 5 / 6 |
| Training-fold mean change | 17.22 | 12.98 (1.09 to 24.88) | 5.82 | 5 / 6 |
| Ridge regression | 16.68 | 12.22 (0.64 to 23.79) | 5.66 | 5 / 6 |
| Observed-data kernel | 17.60 | 12.81 (0.59 to 25.03) | 5.98 | 5 / 7 |
| ParticleGAN primary | 17.55 | 13.70 (1.65 to 25.74) | 5.90 | 5 / 6 |
| ParticleGAN challenger | 17.55 | 13.70 (1.65 to 25.74) | 5.90 | 5 / 6 |
| Baseline ANCOVA (HC3) | — | 12.55 (0.27 to 24.83) | 6.00 | — |

The final column assumes equal allocation, two-sided 5% testing and 80% power for a 30-metre walking difference. The pilot gives 5 per arm from the ParticleGAN-adjusted variance under the normal approximation. Its conditional 95% bootstrap range is 3 to 8 after resampling participants within each arm 4,000 times. It excludes uncertainty from fitting in new participants, changes between trials and attrition. The pilot’s within-arm variability in walking change was unusually small. Charususin used a 60-metre planning SD, which gives 63 analyzable participants per arm for 30 metres or 84 for the study’s 26-metre target before attrition. With the t calculation those counts are 64 and 85. The large discrepancy makes the pilot’s six-per-arm t result unsuitable for sizing a new trial without independent variance data. [Pilot-based counts](planning.csv) · [Published design assumptions](https://doi.org/10.1136/thoraxjnl-2017-211417) · [Reference calculations](reference_planning.csv)

## Reproduce

From the repository root, install the study dependencies and run the commands below. The projection fetches the checksum-verified public source and stores participant records under the ignored local input directory. The freeze step loads the eight saved fits. For a fresh fit, run `train.py fit FOLD SETTING SEED` in place of the freeze step for each fold (0 or 1), setting (primary or challenger) and seed (22 or 251), then run the freeze step.

```sh
python -m pip install -r research/meaningful_change/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/prognostic_adjustment/project.py
python -B research/prognostic_adjustment/train.py freeze
python -B research/prognostic_adjustment/evaluate.py
python -B research/prognostic_adjustment/clinical.py
python -B research/prognostic_adjustment/linked.py
python -B research/verify_formulation.py --check-pypi
```
