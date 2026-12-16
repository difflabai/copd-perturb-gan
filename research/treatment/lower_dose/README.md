# Can we skip the lower test?

**We can’t rely on it. Four drugs cleared the gene target when we combined the plates. None did it twice.** The shortcut would have skipped diazoxide. It looked promising only when we combined the readings. Neither part cleared the target on its own.

We hid a real measurement near 1 µM, about a tenth of the higher concentration. We tested the shortcut on 229 of 428 medicines in lung cells. Each had at least two plates at both levels. These tests measure gene activity after 24 hours. They cannot establish a benefit in people.

![13 drugs passed the earlier method, 4 when combining plate readings and 0 on both parts of the repeat check.](../../../docs/lower-dose.svg)

## What changed when we checked the same samples?

We matched 227 drugs by identity and exact concentration to our [earlier analysis](../levels/README.md). Caffeine and osimertinib had no exact match in that analysis. It used a published summary of gene changes. Here we combined gene measurements with one vote per plate, then calculated the score. We also scored the first plate and the rest combined separately. We call that a repeat only if both pass. These are technical checks on related data.

Of 13 above the earlier cutoff, **3** also cleared the new one on the combined reading and **0** passed all three checks. We used the two methods’ own development cutoffs (0.0620 and 0.1115). Both the scoring and the cutoff changed. This comparison was added after looking at the test results. [Match each drug](overlap.csv) · [Earlier rankings on the same drugs](earlier_methods.csv)

Diazoxide was the only one of the four with a clear fit to the lower blood estimate. It missed on the first plate (0.069) and on the remaining plates together (0.099). Combining all the gene measurements gave 0.116, just above 0.112. Sirolimus lacked a firm exposure estimate. Trametinib and cobimetinib had growth warnings at the lower test level and were above our earlier estimates.

## Would we lose a signal?

We tried skipping a test only when the entire prediction range fell below the cutoff. We would have skipped **182 of 229**. We would have missed one of 4 signals on the combined readings. There were no repeats to test whether we would keep them. At the lower concentration’s own cutoff the shortcut skips 79 instead of 182. It misses one of 11 combined signals and none of three repeats.

A missed signal matters even if it later falls short. We’d keep the lower test. The range covered the combined readings for 222 of 229 medicines and every member of 191 of 198 chemical families. We used the worst error per family in 47 separate calibration families to set a nominal 90% range. Coverage of typical drugs says little about the few that pass.

Among 166 incomplete cases with a high reading and no qualifying repeat test near 1 µM, that level fit 28 lower blood estimates. The shortcut would set aside 26 of them. Those are projections. **Zero gaps were filled.** The blood estimates are earlier estimates for free drug. They do not establish sustained exposure in tissue. [Check every reading and gap](cases.csv) · [Try the other thresholds](screening.csv)

## Did ParticleGAN help?

The simple regression on the higher reading had smaller mean squared error than either full ParticleGAN run. Neither difference excluded zero in the [family resampling check](contrasts.csv). Replacing generated inputs with measurements left both sets of ten picks unchanged. Seed 251 stopped at step 5 and finished with the planned reversal of the example order. Seed 22 finished on its first run.

| Model | Mean squared error | Mean absolute error | Combined signals in ten | Repeats in ten |
|---|---:|---:|---:|---:|
| Training mean | 0.001929 | 0.03389 | 0 | 0 |
| Copy high | 0.003476 | 0.04646 | 1 | 0 |
| High regression | 0.001810 | 0.03382 | 1 | 0 |
| Ridge | 0.001953 | 0.03479 | 1 | 0 |
| Extra trees | 0.001811 | 0.03346 | 2 | 0 |
| Dose ParticleGAN | 0.001891 | 0.03456 | 3 | 0 |
| Dose measured substitute | 0.001890 | 0.03455 | 3 | 0 |
| Dose ParticleGAN retry repeat | 0.001984 | 0.03511 | 2 | 0 |
| Dose measured substitute retry repeat | 0.001981 | 0.03506 | 2 | 0 |

Smaller error is better. The mean predictor ties every drug, so its ten use the frozen key order. “Retry” uses the same seed with the example order reversed. “Repeat” in a model name denotes seed 251. The first run uses seed 22. These are two searches on one data set.

227 of 229 drugs shared at least one plate between the high and low levels. The correlation in ranks was 0.221 between the combined readings. It was 0.099 comparing the first high plate with separate lower plates (227 drugs), and 0.213 between the first low plate and the remaining low plates. Plate and drug effects can be hard to separate.

[All 61 rankings](performance.csv) · [Learning curves](curve.csv) · [Plate checks](plates.csv) · [Plate IDs](matches.csv) · [Study plan](PLAN.md) · [How to verify](REPLAY.md)
