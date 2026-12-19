# Can we check the model with just one drug amount?

**Yes. We checked 90 more predictions. None met the gene target twice.** These are 79 distinct medicines across three diseases. Without a success to find, we can compare the order of the readings, but we cannot tell which method is best at finding successes.

**Keep the lab measurements from other cells.** In a separate check of 255 two-amount comparisons, the only repeat signal came from pralatrexate in the bone study. The middle reading across other cell lines ranked it first. Both ParticleGAN runs ranked it second, with or without CellGemma. CellGemma on its own ranked it twentieth, outside the ten choices. Pralatrexate also raised a cell growth warning. We found no reason to change treatment.

**Update.** With [more training examples](EXTEND.md), CellGemma alone moved pralatrexate from 20th to 5th. The original comparison follows.

[Read the short version](https://difflabai.github.io/copd-perturb-gan/comparisons/#gemma) · [90 one-amount results](../../../docs/comparisons/one-amount.csv) · [255 two-amount results](../../../docs/comparisons/gemma-pairs.csv) · [Reproduce this](REPLAY.md#match-cellgemma-to-concentrations-in-the-archive)

## Which comparisons did we gain?

| Study | Single amount tested | Distinct chemical families | Amount inside training range | Repeated gene signal | Already among the 710 gaps |
|---|---:|---:|---:|---:|---:|
| COPD | 50 | 48 | 33 | 0 | 42 |
| Osteoporosis | 33 | 32 | 12 | 0 | 31 |
| Alzheimer’s | 7 | 7 | 0 | 0 | 7 |

Families are the resampling unit. We grouped related drugs. They do not represent patients or independent laboratories.

We had results from at least two plates in the target cells at the same amount. The first plate and the combined remaining plates each had to clear the earlier threshold. Both the measured and ParticleGAN profiles gave **zero repeats**. Eighty records were already in the [136 conditional misses](REUSE.md). The other ten had fallen short in the original study. No extra test can be set aside. We still need the missing measurements to check both amounts.

Of the 80, **74** matched a level in the earlier plan to keep existing readings. **43** also had a prediction for two levels using other cells. Only **16** matched one of those two levels. A reading cannot settle a prediction made at a different amount. In 89 of the 90 comparisons, at least one other cell line shared a project with the target. Separate plates do not establish independent replication.

## Did combining the models help?

Each method had ten choices, or all seven for Alzheimer’s. We compared how closely the predicted order matched the order of the weaker measured response. The table gives Spearman correlation and 95% intervals from 2,000 paired draws of whole chemical families. Higher is better. Zero means no rank correlation.

| Study | Median of other cell lines | ParticleGAN run 1 | ParticleGAN run 2 | CellGemma alone |
|---|---:|---:|---:|---:|
| COPD | .49 (.22 to .70) | .46 (.19 to .69) | .40 (.10 to .64) | .02 (−.25 to .28) |
| Osteoporosis | −.19 (−.54 to .16) | −.12 (−.46 to .24) | −.11 (−.48 to .28) | .05 (−.32 to .40) |
| Alzheimer’s | .00 (−.87 to .89) | .36 (−.65 to 1.00) | −.71 (−1.00 to .09) | .14 (−.76 to .87) |

Removing CellGemma kept all ten lung picks and nine of ten bone picks in each run. All seven neural drugs were always selected. The paired intervals on changes in ordering included zero in all six comparisons. Keeping only drugs with at least three reference lines left 42, 33 and 7 drugs. No drug passed there either. Neither run qualified to replace the simpler methods. The comparisons could not have met the required gain of two repeat signals given the observed number of successes.

Growth warnings among the ten lung choices numbered four in each ParticleGAN run. Three further choices lacked a nearby growth reading. In the bone study the runs each picked one warning and lacked five or six readings. In the seven neural choices there was one warning and three unknowns. These checks cannot establish safety.

[All methods and intervals](../../../docs/comparisons/gemma-scores.csv) · [Paired differences](../../../docs/comparisons/gemma-gains.csv) · [Shared choices](../../../docs/comparisons/gemma-overlap.csv) · [162 unconfirmed pairs](../../../docs/comparisons/gemma-gaps.csv) · [Unresolved slots](../../../docs/comparisons/gemma-slots.csv)

## What changed in the model?

The earlier fixed 10 µM archive covered 190 of the 255 paired comparisons, 73 of the 90 single comparisons and 142 of the 162 unconfirmed pairs. We ran [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b) at the exact recorded concentrations for all of them. Each lower and higher amount produced different model states. This shows that the model received different inputs. It does not show that it learned a biological response to dose.

* We used 485 development pairs from the [earlier study](../paired_levels/README.md), with 970 drug amounts. We kept both amounts and all related drugs together in each fold. Each of the three CellGemma inputs predicted the weaker reading from other chemical families. “CellGemma alone” averages the predictions from drug information and the two disease contexts, without using the other cell lines’ responses for that drug.
* We combined the three predictions with 13 summaries of other cells, using the [0.18.1 release and ALZ formulation](https://github.com/difflabai/copd-perturb-gan/blob/888c9ed187d99d80be3c947cbb0be9406d703f58/research/treatment/current_v17/RELEASE.md). Each of six searches ran for 1,200 steps. Setting the three CellGemma contributions to their training averages keeps the other weights fixed. We also refit regression with and without those inputs.
* The 1,894 rows represent 1,878 distinct study, drug and amount combinations. Two contexts plus six blank checks produced 3,762 model inputs. We used 2,114 distinct other-cell RNA profiles for the single-amount check. Computational repeats add no new lab measurements.

This historical study used previously reported results. We froze the [plan](https://github.com/difflabai/copd-perturb-gan/commit/5ddce55a46e92056ed39d74dbf232b99be8e632d) before new inference and saved the choices for [COPD](https://github.com/difflabai/copd-perturb-gan/commit/bd1f8082a544ac6c85ac7a3b4b5f40c37e556f10), [osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/commit/69567171eacb22dafa1e0ddc6b21b2c9aeb86ebf) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/commit/db05503b7b73294c67046501593ccb0b89001f61) before scoring them. Any improvement needs a new test. These data do not measure breathing, fractures, memory or everyday independence.
