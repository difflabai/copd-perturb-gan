# Did adding data help us choose a medicine?

**We found training examples at 578 of 600 tested drug amounts, up from 393. This gave us no new treatment lead.** The only drug that met the gene target twice at both amounts was still pralatrexate in the osteoporosis study. It raised a cell growth warning.

[See the chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#training) · [What we set out to test](EXTEND_PLAN.md) · [Reproduce the comparison](REPLAY.md#train-at-more-amounts) · [All ranks](../../../docs/comparisons/training-results.csv)

## What did we recover?

Earlier we used one pair of amounts per training drug. We looked for discarded measurements in the same archive. We first added 304 examples at lower amounts. We then added another 1,522 at the missing test concentrations. Each example pairs a drug and amount with measurements in the target and other cell lines for that study.

| Study | Amounts to predict | Had examples before | With lower amounts | With all new matches | At least three training families after |
|---|---:|---:|---:|---:|---:|
| COPD | 296 | 224 | 224 | 283 | 236 |
| Osteoporosis | 277 | 158 | 227 | 274 | 270 |
| Alzheimer’s | 27 | 11 | 15 | 21 | 20 |
| Total | 600 | 393 | 466 | 578 | 526 |

These are the 255 two-amount and 90 one-amount comparisons from the [previous test](GEMMA.md). We count a match if a different training family in that study has the exact concentration. All 600 now fall inside the range, including the 22 without a match. This doesn’t tell us which amount reaches a person’s lungs, bones or brain. The data measure gene activity in cell lines.

## Did the models learn to order drugs better?

**We couldn’t show that they did.** We chose one low amount per drug below the old training range and compared each prediction to the weaker of two readings. No drug in this check passed the gene threshold twice. That leaves us able to judge the order, with no successes to use for comparing the number picked.

* **Osteoporosis** had 56 drugs from 55 families. Adding only lower amounts changed the two ParticleGAN rank correlations by +0.009 and +0.023. The paired 95% intervals were −0.078 to +0.103 and −0.043 to +0.093. Both included zero. The runs kept eight and nine of their ten original choices. Five of the 56 had a nearby growth warning and 24 had incomplete growth information. These counts can overlap.
* **Alzheimer’s** had four drugs. All fit in the top ten. **COPD** had none below its original training range. Neither study could support a conclusion here. The minimum was 30 families.
* **Holding the amount fixed**, even the largest low-amount group in the bone study had just 25 families. The two refitted searches had correlations of −0.187 and −0.252 there, and +0.274 and +0.232 in the next largest group. Individual amounts can look very different.

There were 69 low-amount readings to predict for bone and four for Alzheimer’s. The main analysis uses the lowest per drug. These 60 drugs are already among the 345 comparisons above. We retained each exact recorded concentration separately, including similar values with different rounding.

[Scores and errors](../../../docs/comparisons/training-scores.csv) · [Paired changes and intervals](../../../docs/comparisons/training-gains.csv) · [One amount at a time](../../../docs/comparisons/training-by-amount.csv) · [All amounts and outcomes](../../../docs/comparisons/training-readings.csv)

## What changed for the one signal?

| Pralatrexate among 122 in the bone study | Original rank | After lower amounts | After all new matches |
|---|---:|---:|---:|
| Middle reading across other cell lines | 1 | 1 | 1 |
| ParticleGAN with CellGemma, both runs | 2 | 2 | 2 |
| Same weights with CellGemma switched off, both runs | 2 | 2 | 2 |
| CellGemma alone | 20 | 11 | 5 |

CellGemma alone moved the signal into the top ten. A single known signal cannot establish a general gain. No method found another. The larger refit is a secondary comparison. Neither check justifies changing the search or treating patients.

## Which gaps can we compare next?

Among the [162 incomplete comparisons](../../../docs/comparisons/training-gaps.csv) with two usable amounts in other cells, both amounts now fit the training range in 139, up from 99. Exact matches at both amounts rose from 65 to 119. Requiring at least three training families at each amount leaves [56, up from 26](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=several). Of those 56, 26 are in COPD, 25 in osteoporosis and five in Alzheimer’s. The families at the two amounts can differ.

* Of the [19 shared tests](../../../docs/comparisons/training-tests.csv), five meet that three-family description. Only **rabeprazole in the bone study** also passed the limited growth check. We now have 43 training families at its lower amount and 86 at its higher amount, up from zero at both. In this separate 26-drug ranking CellGemma alone places it sixth. Both ParticleGAN runs place it 23rd. This is a useful disagreement to check in the lab. It gives no evidence to take it for osteoporosis.
* For the 68 unresolved pairs in the Alzheimer’s study, the refitted ParticleGAN top tens retained zero and four previous picks. We cannot tell which lists are better without independent measurements. [Shortlist changes](../../../docs/comparisons/training-slots.csv)
* Of 415 comparisons with no target reading under the original blood estimate, the number below the lowest training amount dropped from 314 to 182. The number with room for two amounts at least twofold apart rose from 85 to 201. That is a range calculation only. Of 32 [existing plans](SUPPORT.md), six now lie within the training range, up from four. Just one of the 64 exact planned amounts has a training match. No pair has both. All 710 incomplete comparisons remain open.

[Every training match](../../../docs/comparisons/training-levels.csv) · [Find the remaining gaps](https://difflabai.github.io/copd-perturb-gan/comparisons/#missing)

## How we checked

We saved the [plan](https://github.com/difflabai/copd-perturb-gan/commit/59f680d97cfcba68405e9e2f04dd2d7855173bd5) and then archived [all predictions](https://github.com/difflabai/copd-perturb-gan/commit/993e2dc8b872da076ac5923c96de9f61e57af1dc) and the [bone](https://github.com/difflabai/osteoporosis-perturb-gan/commit/82f95760d3044bb211274fb12714abc9ffe5b47c) and [neural](https://github.com/difflabai/alz-perturb-gan/commit/e4bb8adfb382449ef25015dd493921d002bda1f8) choices before joining scores to responses. The earlier responses were public and familiar. This is a retrospective comparison.

* Each study used its own development families. We kept related drugs and all amounts in one fold, excluding held families entirely from fitting. The archive needed two plates per line at the same amount and time. We removed the target line and its plates from the inputs and excluded NEU for the neural target. Plate repeats, multiple amounts and model runs add no donors. Drugs with more qualifying amounts can now contribute more training rows.
* We kept 970 original training rows. The [added rows](extension/design.csv) cover 533 distinct drug identifiers. They use 46,239 distinct [other-cell RNA profiles](extension/reference_samples.csv), with some used in several studies. We ran the frozen Google CellGemma model on 3,658 inputs, including two contexts per amount and six blank checks. We refitted predictors that use those representations. We kept CellGemma’s weights fixed.
* We refitted [ParticleGAN 0.18.1 with the ALZ settings](../current_v17/RELEASE.md) twice per training set and disease. All 12 searches reproduced. Three searches needed another example order. In the secondary COPD analysis one exhausted all three standard orders. We [recorded those failures and the retry rule](RETRY.md) before scoring. The third circular shift was the first to finish. The [complete log](extension/copd/lower/training_251.json) includes partial attempts.
* We compared the two seeds to earlier versions, simpler rules, regression, CellGemma alone and controls. We used the same 2,000 resamples by chemical family for paired differences. For two amounts we used the weaker prediction and the weakest of the four readings. Single amounts stay separate. Each repeat compares the first plate with the combined remaining plates. The scoring files give the number of usable draws and the exact shortlist overlap. Correlations describe ordering. A better rank alone cannot establish a treatment effect.
