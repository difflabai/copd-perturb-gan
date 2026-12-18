# Where can we use the models?

**We can use measurements from other cells to make predictions for 258 of 710 missing comparisons.** We can compare two amounts for 162. For another 96 we have one usable amount. None of those predictions completes a missing experiment.

[See the chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#support) · [Find a medicine](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all) · [All 710](../../../docs/comparisons/available-inputs.csv) · [Reproduce](REPLAY.md#find-measurements-in-other-cells)

| What we can use in the original screen | COPD | Osteoporosis | Alzheimer’s | Total |
|---|---:|---:|---:|---:|
| Two amounts in the same other cells | 68 | 26 | 68 | 162 |
| One usable amount | 48 | 33 | 15 | 96 |
| No qualifying repeat in other cells | 155 | 69 | 70 | 294 |
| Check blood level or drug identity first | 88 | 40 | 30 | 158 |
| All incomplete records | 359 | 168 | 183 | 710 |

Each comparison covers one medicine and disease. The table uses the earlier estimate for free drug in blood and the original material review. [Five subsequent blood estimates](EXPOSURE.md) are separate. Blood levels do not establish exposure in the target tissue.

**We then added more training examples.** Of the 162 incomplete pairs, 119 now have examples at both amounts, up from 65. [What the extra data changed](EXTEND.md)

## What would we measure next?

For answering whether a search method finds more hits, [19 shared tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#why) still inform both versions. For checking the model **at the levels in the earlier test plans**, there is just one exact match.

* **Imatinib in the Alzheimer’s study.** We have repeated measurements at both planned amounts in 11 other cell lines. Both amounts are below the training range of the original model. The missing neural measurements would test this transfer. Neither model agreement nor a gene response would establish a memory benefit.
* **Baricitinib and nevirapine in COPD, thalidomide in Alzheimer’s.** We found seven, four and nine other cell lines respectively within the earlier 1.25-fold allowance for both amounts. Baricitinib is particularly close. The lower amount in the archive is 0.00976562 µM and the plan uses 0.009765625 µM. Rounding could explain this. We kept the recorded amounts separate.
* All 32 plans still lack target measurements at both planned amounts. Only four lie fully within the original training range. We computed the three CellGemma predictions and their average for every plan. The combined searches also require a pair in other cells. Their scores are blank when this is unavailable. The three nearby pairs are recorded in their own rows.

[Exact match](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=exactplan) · [Nearby only](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=nearplan) · [32 plans and three nearby pairs](../../../docs/comparisons/plan-inputs.csv)

## How we found 59 more predictions

We kept the [earlier 162 pairs](COVERAGE.md). Of the 96 with one usable amount, 37 were in the [90 repeat checks](GEMMA.md). For the other **59** we selected the amount with the most repeated reference lines, breaking ties toward the higher amount. We used prior project and plate exclusions, the same parent material, 24 hours, an upper limit of 10 µM and the earlier free peak. For 12 of the 96, two recorded amounts were too close together for a twofold comparison.

| New predictions | Cases | One target reading there | No target reading there | Inside original training range |
|---|---:|---:|---:|---:|
| COPD | 31 | 12 | 19 | 31 |
| Osteoporosis | 14 | 8 | 6 | 0 |
| Alzheimer’s | 14 | 0 | 14 | 0 |
| Total | 59 | 20 | 39 | 31 |

We recovered 592 distinct source RNA profiles for these additional inputs. Fifty-five cases have at least three other cell lines. Both ParticleGAN 0.18.1 searches used the original ALZ unified_v17 settings and frozen weights. We rechecked the previous held predictions before applying the models. No labels from these gaps entered training. We ran CellGemma at the recorded amounts for the new cases, planned amounts and nearby pairs. The 20 single readings all missed both gene thresholds. A lone miss cannot establish a repeated failure. Two drugs with readings at a different amount, cobimetinib and nilotinib, are among the 39.

[59 predictions](../../../docs/comparisons/one-predictions.csv) · [20 single readings](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=once) · [39 with no reading at that amount](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=nonehere)

## Why we stopped loosening the matching rules

We tried letting different cell lines supply each amount, or keeping just one plate in a line. Neither yielded another pair. The single-plate rule gave just three extra single amounts. The rows in available-inputs.csv include the number of distinct amounts with at least one or two plates per reference line and whether the highest and lowest amounts span a twofold range.

Of the **415** with no target reading in range, 84 have a pair in other cells, 37 have one usable amount and 294 have no usable reference line. In 314, even the estimated free peak lies below the minimum used to train the original predictor for that disease. Only 85 could fit two amounts at least twofold apart within that training range. Even an amount inside the range may lack an exact training example.

These figures describe a retrospective application. They do not show that a model is reliable for a specific medicine, that it is safe to take or that it would change a patient outcome.
