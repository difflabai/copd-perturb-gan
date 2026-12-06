# Does adding breathing training improve walking capacity in stable COPD?

Among 51 of 58 randomized participants with follow-up, 24 of 25 assigned additional breathing training and 16 of 26 on whole-body breathing exercise alone gained at least 30 m in the six-minute walk test by about 90 days. The baseline-adjusted difference in final distance was 19.5 m (95% interval 11.0 to 28.1). The added program took 30 minutes a day.

## What the participants experienced

Participants with stable COPD in Xiamen received 30 minutes of whole-body breathing exercise daily for about 90 days. The experimental group also received 30 minutes daily of active cycle of breathing technique, which includes controlled breathing, thoracic expansion and forced expiration. The added technique doubled prescribed daily practice, which limits attribution of its effect. Outcome assessors for the walk test were blinded. The report does not provide smoking exposure or cessation history, an arm-specific harms table, daily-life activity monitoring or long-term follow-up. The data support a short-term comparison of the two programs in this population. [Randomized study and protocol](https://doi.org/10.1371/journal.pone.0349597) · [Author’s participant workbook](https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0349597.s001)

The 30 m responder difference was +34.5 percentage points (95% interval +12.1 to +53.7). Mean gains were 53.9 and 34.2 m. The 30 m threshold describes change within a participant. The 19.5 m adjusted difference compares the trial groups. Dyspnoea-12 scores fell by 3.32 and 1.50 points on average. The trial does not resolve whether longer practice of the comparison exercise would produce a similar result. [ERS/ATS walking-test standard](https://publications.ersnet.org/content/erj/44/6/1428.full) · [Clinical estimates](clinical.json)

The inclusion criterion specified post-bronchodilator FEV₁/FVC below 70%. The workbook lists baseline ratios at or above 70% for six participants in the added-training arm and five in the comparison arm. It does not identify the bronchodilator timing of that column or supply screening values. In an exploratory sensitivity restricted to the 40 baseline ratios below 70%, 19/19 versus 14/21 gained 30 m. This cannot verify the original diagnoses or smoking exposures. [Eligibility criteria](https://doi.org/10.1371/journal.pone.0349597) · [Spirometry sensitivity](clinical.json)

Our absolute follow-up goal was 350 m, the boundary for the highest exercise-capacity category in the BODE index. Seventeen of 25 versus 11 of 26 reached it, a difference of +25.7 percentage points (95% interval −1.4 to +48.1). Two participants in each arm were already above the threshold at baseline. Among those initially below it, 15 of 23 versus 9 of 24 crossed it. Four of 29 assigned added training and three of 29 controls withdrew. The workbook has both walks for all 51 completers. Over all 58 assigned participants the 350-metre response difference could range from +10.3 to +34.5 percentage points, depending on the seven missing responses. This threshold describes functional capacity during testing. Its value as an individual treatment target has not been established. [BODE study](https://doi.org/10.1056/NEJMoa021322) · [Measured transitions](transitions.csv) · [Arm comparisons](clinical_differences.csv)

## Can a forecast identify people likely to fall short?

We forecast the risk of missing the functional goal using baseline walking distance and its distance from 350 m and the assigned treatment arm. Three folds held out whole people. All fitting, scaling and estimation of change distributions used the other two folds. The two ParticleGAN variants and the empirical reference learned how much the measurement typically changes within each arm. Logistic regression also used the person’s current distance to the goal. All 51 participants with released baseline measurements received forecasts. The seven withdrawals had no workbook rows. The Brier score uses the 51 with follow-up outcomes. Lower scores indicate more accurate probabilities. [Prespecified design](PROTOCOL.md) · [Scores by held-out fold](fold_scores.csv)

The primary ParticleGAN Brier score was 0.0606. Distribution of observed changes by arm had the lowest mean score (0.0444). The primary model did not beat both statistical references in every fold and overall. At a review capacity of one in three, each method selected the highest-risk participants in each fold, rounding the number of places up. Missing future assessments are counted explicitly among those selected. Tied forecasts use an outcome-independent ordering.

| Forecast | Brier score | People flagged | Documented shortfalls captured | Missing outcomes among flagged |
|---|---:|---:|---:|---:|
| Current measurement carried forward | 0.4706 | 18 | 8 of 23 | 0 |
| Distribution of observed changes by arm | 0.0444 | 18 | 18 of 23 | 0 |
| Ridge logistic regression | 0.0578 | 18 | 18 of 23 | 0 |
| ParticleGAN primary | 0.0606 | 18 | 18 of 23 | 0 |
| ParticleGAN challenger | 0.0608 | 18 | 18 of 23 | 0 |

The primary model flagged 18 documented shortfalls among 18 selected people, with all final outcomes known. This is an estimate of how many flagged participants fell short. No trial randomized extra follow-up on the basis of these scores, so there is no measured benefit from acting on a flag. The paired error differences cover the 51 workbook participants. No baseline predictions were possible for the seven without workbook rows. These missing-outcome bounds condition on the fitted forecasts and omit sampling uncertainty. Three overlapping training samples from one trial provide internal validation only. [Bounds for paired prediction errors](missing_score_bounds.csv) · [Flag counts by fold](review_folds.csv) · [Overall results](overall.csv)

## Reproduce

This study uses ParticleGAN 0.16.2 and the identical ALZ `unified_v17` formulation. The primary and challenger each use seeds 22 and 251 with 3,000 updates in each of three folds. Each seed supplies 512 changes per treatment arm. The public trial files are fetched and checked by SHA-256. The repository stores training receipts and hashes of the out-of-fold forecast series. [Release](https://pypi.org/project/particlegan/0.16.2/) · [Formulation](../patient_outcomes/formulation.json) · [Saved fits](fits) · [Forecast receipts](forecast_receipts.csv)

```sh
python -m pip install -r research/functional_followup/requirements.txt
python research/replay_treatment.py
```

For one fresh fit run `python research/functional_followup/train.py fit 0 primary 22` in the pinned environment with single-threaded CPU math. The full replay checks all twelve fits and regenerates the ten study outputs.
