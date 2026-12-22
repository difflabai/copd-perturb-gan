# Did the cell prediction make our COPD estimates more accurate?

**No. We would keep airflow as the starting estimate and check how people actually felt.** With eight fresh training runs, adding the drug score missed the benefit by 1.63 points on average. Airflow alone missed by 1.43. The apparent gain in the [first two runs](MOLECULE_FORECAST_METHODS.md) disappeared. This test cannot tell us which inhaler to prescribe.

**What went wrong?** For formoterol, both trials favored treatment on a questionnaire about breathing and daily life. The combined model predicted worse scores in both. For glycopyrronium it came closer in [GLOW7](MATCHED_EVIDENCE.md), predicting a 3.49-point benefit against an observed 4.92. The simpler estimate was 3.25. Across the glycopyrronium trials, both methods missed by about 1.19 points.

![Average error of 1.63 points using each drug’s predicted cell response, 1.31 with that input held constant, 1.41 after training without it and 1.43 using a simple line.](../../../docs/forecast-stability.svg)

## What did we learn from changing the inputs?

We used the measured change in airflow and a prediction from Google’s CellGemma using generated lung tissue. ParticleGAN learned from trials of other drug families and proposed additional examples linking these inputs to reported relief. We fitted a straight line to those examples. Each drug family stayed out of training when it was being tested. We knew the outcomes from earlier work.

| What the estimate used | Average miss in survey points |
|---|---:|
| Drug score and airflow, first two runs | 1.30 |
| **Drug score and airflow, eight new runs** | **1.63** |
| Same eight fits with the drug score fixed at its training average | 1.31 |
| ParticleGAN trained with airflow alone | 1.41 |
| **Airflow alone, fitted directly to trial results** | **1.43** |
| No difference between groups | 2.29 |

Lower is better. We averaged the predictions across starts, calculated the absolute error for each trial and counted each of the 14 medicines equally. The 40 comparisons are the same ones in each row. A smaller average miss does not tell us how many people benefited.

* **The drug score was unreliable.** Holding it constant helped in all eight starts. Moving the scores to the wrong drugs gave lower average error in 11 of 13 rotations. The rotations are checks on the score, never alternative predictions. Training again with incorrect drug assignments also gave lower error, 1.42. [All swaps](forecast_stability/rotations.csv)
* **Most of the extra error came from one family.** The model missed by 3.61 points on formoterol and 3.08 on arformoterol, compared with 1.29 and 1.22 using airflow. Omitting the family that includes those two changed the overall gap from 0.20 points worse to 0.13 better. We kept the family in the main result. [Each medicine](forecast_stability/drugs.csv) · [Leave out each family](forecast_stability/omissions.csv)
* **The sign changed during repeat runs.** In every training split at least one fitted line put a positive weight on the drug score and at least one put a negative weight on it. In one split the weight ranged from −0.44 to +3.28 in standardized units. That is a reason to investigate whether a small training set lets the line rely too much on one input. [Fitted weights and numerical checks](forecast_stability/coefficients.csv)
* **A different time during training didn’t rescue the result.** Average errors at 0, 750, 1,500 and 3,000 steps were 2.21, 2.15, 1.52 and 1.63. At 3,000 steps the model got the direction right for 31 of the 34 positive differences and one of the six negative differences. The airflow line got 34 and zero. [Every start and average](forecast_stability/scores.csv)

## What should change?

The eight new runs all lost individually to the simple airflow line. The combined prediction was closer on eight medicines and worse overall. The uncertainty range for the average gap ran from 0.42 points better to 0.68 worse when we resampled the six families. We required a 10% gain plus consistent wins. None of the nine comparisons passed the full rule.

The 1.31 result is worth checking on fresh data. Training with the drug score and then ignoring it for a new medicine changes how much weight airflow gets. It gave a smaller error here, but only three of eight starts beat the simple airflow rule. It gives us no way to distinguish two medicines with the same airflow result.

Three [other placebo comparisons](forecast_stability/transfer.csv) gave a mixed answer. The full model came closer than the airflow line for ensifentrine and missed by more for indacaterol. In a separate comparison with tiotropium, both predicted the wrong direction for glycopyrronium. The observed estimate alone does not establish superiority. We would check direct results on symptoms, activity, attacks, side effects and treatment stops before prioritizing an inhaler.

[Study plan](https://github.com/difflabai/copd-perturb-gan/blob/ecf95b80519c3fc3fb0ddc399eb317b586308d7a/research/treatment/current_v17/FORECAST_STABILITY_PLAN.md) · [All predictions saved before grading](https://github.com/difflabai/copd-perturb-gan/tree/4b2be469b45d6b5ec906d97ad4a74f03476fb52f/research/treatment/current_v17/forecast_stability) · [Nine comparisons and nearby examples](forecast_stability/contrasts.csv) · [All errors](forecast_stability/errors.csv)

## Reproduce this check

All 128 fits completed on ParticleGAN 0.19.1, Unified v17, with seeds 401–408, four training splits and four versions of the inputs. We kept 4,096 generated examples per fit at each checkpoint. These do not add patients or trials. Follow the [installation and data notes](MOLECULE_FORECAST_METHODS.md). Start in this directory with the published wheel path in WHEEL. The first three commands after setup check the archive. The final two refit in an empty external directory MODELS and compare against the archive.

```sh
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B stability_predict.py --wheel "$WHEEL"
python -B stability_eval.py --check
python -B -m unittest test_forecast_stability test_molecule_forecast

python -B stability_fit.py --wheel "$WHEEL" --root "$MODELS" --fit $(seq 0 127)
python -B stability_predict.py --wheel "$WHEEL" --root "$MODELS"
```
