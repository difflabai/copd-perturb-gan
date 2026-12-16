# Can an early test fill a missing result for COPD?

**No. A six-hour test missed 17 of 23 later signals and raised 10 false alarms.** We kept the [original decisions](../parent_levels/current.csv). These are gene measurements in a lab. This check found no new medicine to pursue.

![Of 644 matching drug levels, 10 met the gene target only at six hours, 6 at both times, 17 only at 24 hours and 611 at neither time.](../../../docs/times.svg)

We matched 644 tests of 369 medicines at six and 24 hours. Each match uses the same drug, amount and cell type. This first count includes levels higher than we’d expect in blood. Some drugs appear at more than one level.

## What fit our blood estimates?

**Selumetinib was the only one of the 359 incomplete medicines with two usable levels at another time.** At six hours neither met our target. Each had one plate. The lower blood estimate allowed just one reading. This leaves the original question open.

| Medicine | What we found within the original estimate |
|---|---|
| Modafinil | At 10 µM the six-hour average cleared the target. Only one of two plates did. The 24-hour average pointed the other way. We lack the growth check. |
| Gefitinib | At 0.0137 µM the average passed. Neither plate passed alone and correcting for the solvent put it below target. We lack an exact 24-hour match. |
| Sildenafil | At 0.0015 µM it met the target at 24 hours only. The first plate and the remaining plates taken together each missed. The ParticleGAN pattern also missed. |

The two early signals also missed the checks for smoking history. The different blood estimates would add one other incomplete drug with two readings, melatonin. It missed at both levels.

Across all times other than 24 hours, **72 medicines** had at least one reading in range. 30 had two levels far enough apart at the same time. None met the target at both levels. At six hours, we could match 129 readings in range with a 24-hour result. One met our direct target only at six hours and a different one only at 24 hours.

[Look up the 72 medicines](https://difflabai.github.io/copd-perturb-gan/#other-times) · [Download the 231 readings](medicines.csv) · [Compare other estimates](available.csv)

**What to do next.** Keep the [planned lower-level readings](../outside_growth/README.md) for medicines such as riluzole. Changing the time did not supply them. No one’s breathing, activity or lung function was tested.

## Could six hours help us choose ten medicines?

**ParticleGAN picked four later hits. None had clear growth.** Cabozantinib, mirdametinib and cobimetinib had warnings. Thioridazine lacked a matched growth check. None of these four cleared the target on the first plate and on the other plates together. The same ten medicines came from simply averaging the examples.

| How we chose ten | Later gene hits | Mean score | Hits that repeated on the split |
|---|---:|---:|---:|
| ParticleGAN with early measurements, run 2 | 4 | 0.0823 | 0 |
| Average of that run’s starting examples | 4 | 0.0823 | 0 |
| Same weights, measured inputs | 3 | 0.0693 | 0 |
| Regression with early measurements | 3 | 0.0970 | 1 |
| Regression without early measurements | 3 | 0.0848 | 1 |
| Earlier model with all measured inputs | 5 | 0.0903 | 1 |
| Six-hour result alone | 4 | 0.0655 | 1 |

We chose average score in advance. Adding early measurements to regression increased the average by 0.0122. The 95% interval ran from −0.0125 to +0.0572, which includes no improvement. The earlier full model picked five hits, all with growth warnings.

Run 1 stopped after a numerical error at step 757. Its retry stopped at 445. Run 2 finished 1,200 steps. The full two-run test is incomplete. Replacing generated inputs in run 2 changed just one of ten choices.

We scored 55 methods on the same 351 medicines at 10 µM. 14 cleared the direct gene target at 24 hours. The score measures how far the gene pattern moved in the direction we wanted. A large change can also occur when cells are harmed. For the split check we required a hit on one preselected plate and on the other plates taken together. Plates are technical repeats. No new patients or tissue donors entered this comparison.

[All methods](methods.csv) · [Ten choices each](picks.csv) · [Outcomes by medicine](observed.csv) · [How ParticleGAN combined the models](REPLAY.md)

## What else did we check?

We also matched 21 readings at three hours and 307 at 48 hours. At 48 hours we found 11 of the 20 that met the 24-hour target and flagged 12 that didn’t. No match at either time passed both gene checks at both times with clear growth.

Below 10 µM, allowing a linear adjustment learned on 84 other compounds reduced average absolute error from 0.0437 to 0.0389. Predicting the same average for every drug gave 0.0415. This small gain didn’t justify replacing a test.

The direct score uses the pattern measured in the disease study. We also used a pattern generated with ParticleGAN. Both rely on the same drug measurements. We cannot count them as independent evidence. Using the generated pattern at six hours flagged 17 readings. It still found only six later signals.

[All time comparisons](transfer.csv) · [Measurements for each match](matched.csv.gz) · [Solvent and repeat checks](plate_checks.csv) · [Plan](PLAN.md) · [Reproduce or audit](REPLAY.md)
