# Does a protein match help us find a drug for COPD?

**We found no new lead for COPD.** Neither ParticleGAN list picked a drug whose gene change repeated. Of the 428 drugs we checked, four repeated. All four slowed cell growth in a separate test.

Crizotinib was one of the four. It also fell short when we took smoking history into account.

**What we can check now.** We were missing a fair comparison for 359 medicines. We found measurements of how 145 of them interact with a protein they act on. For 17, reports agreed closely enough for us to compare them with our blood estimates. None of the 13 with a repeat test cleared the gene cutoff twice. A protein measurement can flag an implausible experiment. It cannot tell us how the drug changes cells or whether it improves breathing, lung function or daily activity.

![Of 359 unresolved drugs, 145 had a measurement on the same protein, 71 had binding constants from at least two reports, and 17 met our stricter blood and source checks.](../../../docs/protein.svg)

[Find a medicine](https://difflabai.github.io/copd-perturb-gan/#proteinstable) · [Counts](reach.csv) · [Every measurement](measures.csv.gz) · [Sources](documents.csv)

## Could the protein data predict missing tests?

We tried two ways to learn from other drugs and cells. First we looked at how other drugs acting on the same protein had performed. Then we used published gene readings from cells where that protein’s activity had been changed. A drug can act on several proteins. A change in a protein’s activity may affect a cell differently from a drug.

* We had that second kind of evidence for **185 of 359** incomplete comparisons. We kept those results separate from measurements of the actual medicine.
* To check the idea, we hid the drug readings for **428 medicines** with repeated tests at the same concentration, 10 µM. We could match 45 to a training drug with the same protein and direction. We had other-cell data for 214. The earlier results were public, so this is a retrospective check.
* Each method got ten choices. A change had to clear our gene cutoff on the first plate and again on the rest combined. Overall, **4 repeated**. Of those, 4 had a growth warning, 0 lacked a growth result and 0 had no warning. One concentration cannot pass our two-level test.

**ParticleGAN did not improve the shortlist.** We asked it to combine 16 clues including our trained models, Google’s CellGemma and the new evidence. Both searches using the first seed finished on the planned retry. The second seed worked first time. Neither new top ten beat the earlier methods. A fresh search without the protein data picked crizotinib once. Swapping generated inputs for measured ones kept 19 of 20 places across the two runs. Removing the four new clues while keeping the weights kept 16. Neither change lost a repeat signal.

**Next decision.** Keep the direct drug measurements. A protein match alone would have missed the growth problem.

<details>
<summary>Which methods found repeat results?</summary>

| Ten picks per method | Repeated | No warning | Warning | Growth unknown | Squared error |
|---|---:|---:|---:|---:|---:|
| Earlier ParticleGAN repeat | 1 | 0 | 1 | 0 | 0.00243 |
| Earlier ParticleGAN retry | 0 | 0 | 0 | 0 | 0.002349 |
| Original Regression without ParticleGAN | 1 | 0 | 1 | 0 | — |
| Ridge all | 1 | 0 | 1 | 0 | 0.002535 |
| Ridge coverage | 1 | 0 | 1 | 0 | 0.002478 |
| Ridge original | 1 | 0 | 1 | 0 | 0.002355 |
| Target ParticleGAN repeat | 0 | 0 | 0 | 0 | 0.00241 |
| Target ParticleGAN retry | 0 | 0 | 0 | 0 | 0.002369 |
| Target uniform | 0 | 0 | 0 | 0 | 0.002486 |

The last column is the mean squared error on all 428 readings combined across plates. Earlier rankings lacked comparable calibrated predictions. “Original” refers to the earlier study. “Earlier ParticleGAN” fits a fresh search with the original 12 inputs. “Target” adds four protein features. “Repeat” denotes the second seed. A retry reverses the order of the training examples after a numerical error. “Supplement” denotes a separate [numerical check](NUMERICS.md). The primary comparison keeps its failures. In both runs the measured replacements and omitted features yielded the same repeat count as their paired full model.

The simpler regression with all 16 clues found 1 repeats. With 12 it found 1. Its mean squared error went up by 0.0001808 (95% family resampling interval 0.0000505 to 0.0003192). Of 200 trials with shuffled protein links, 189 found as many or more repeats than the full regression. See [the learning curve](curve.csv) and [the shuffled results](negative.csv).

[All primary results](performance.csv) · [Paired checks](contrasts.csv) · [Separate replays](supplement_performance.csv) · [Which picks changed](completed.csv) · [Measurements](evidence.csv)

</details>

## What counts as a match?

We matched the exact medicine and its recorded human protein. 116 had a binding constant. Of those, 71 had the same kind of measurement in at least two documents. For 39 medicines, some of those readings differed at least tenfold. A drug can have both a consistent and a disputed match at different proteins.

We kept a link if the action had a known direction, at least two reports agreed within a factor of ten, and even our lower estimate of the free peak in blood reached the largest report value. We took the median within each document first. The same link had to qualify using only journal publications and, separately, only the exact parent form of the drug. Two reports can reuse a laboratory or a dataset. The blood comparison cannot establish how much drug reaches the tissue. [What each filter changes](coverage.csv) · [By protein](potency.csv)

Our [earlier plans](plan_check.csv) would reuse growth data at two levels for 11 medicines. None had a consistent binding comparison supported by two documents at both proposed levels. These gaps remain open.

[Study plan](PLAN.md) · [Model rules](MODELS.md) · [Reproduce this report](REPLAY.md) · [What the main search found](../../../README.md)
