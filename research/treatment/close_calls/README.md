# Can we trust the biggest differences in the COPD search?

**Even the clearest comparisons fell short.** Keeping the quarter of drug pairs with the biggest differences improved our accuracy from 57% to 63%. We needed 70% to use this shortcut.

![At the high level, accuracy went from 57 to 63% on hidden tests, 59 to 67% on separate repeats and 53 to 56% in another cell type.](../../../docs/close-calls.svg)

At levels that fit both blood and growth checks, keeping the clearest quarter gave us just 50% right on the hidden tests. We still need direct evidence that an airway treatment helps people breathe or stay active.

[See the 3,320 comparisons](examples.csv) · [All methods](comparison.csv) · [What we set in advance](PLAN.md) · [Reproduce](REPLAY.md)

## What did we compare?

Which of two drugs moved gene activity further in the direction we wanted? We took separate readings at the same high concentration, 10 µM, after 24 hours. We kept the quarter with the biggest gaps and checked whether the order held up. A drug could score higher than its partner while both missed the gene target.

| Check | Pairs kept | Drugs kept | All pairs | Quarter kept | 95% range |
|---|---:|---:|---:|---:|---:|
| Hidden test | 3,320 of 13,280 | 414 | 57.4% | 62.7% | 55–70% |
| Separate repeats | 13,548 of 54,191 | 367 | 58.5% | 66.6% | 60–73% |
| Other cell type | 8,216 of 32,861 | 289 | 53.2% | 55.8% | 49–63% |
| Other families | 493 of 1,970 | 175 | 54.9% | 61.0% | 48–72% |

* **Hidden test.** We knew the two drugs had also been measured together. We hid that result until after making our predictions.
* **Separate repeats.** No shared plate. Each drug had another measurement on a different plate. Four different plates per pair.
* **Another lab.** We compared with the [Ginkgo VCPI study](../borrow_cells/REPLAY.md) at the same time and concentration. The first two checks used lung cancer cells. The other lab used leukemia cells. Each drug gets equal weight. Chance averages 50%.
* **Other families.** We repeated the hidden test on a separate group of medicines with a [history of approval](../borrow_cells/HISTORY.md). Some may no longer be available.

The clearest 3,320 pairs involved 414 drugs. Only 18 pairs fit both blood estimates. None of those 18 had adequate growth recorded for both drugs. Counting each pair once, 2,063 of 3,320 matched. Some drugs have many more partners than others. We give every drug equal weight in the table. The ranges describe the clearest quarter when we vary the mix of chemical families.

The high-level check on 175 other drugs with an approval history reached 61%. Within the blood and growth estimates the clearest quarter of separate repeats got 62% right. That result came from 34 medicines, and varying the mix of chemical families gave a range of 42% to 81%. Neither result meets the rule.

## Did the models help?

The ParticleGAN runs got 60% and 64% right on hidden tests. Regression got 65%. The 56% result from the other lab used leukemia cells, so it cannot tell us whether the lung cell result repeats.

| Method | Hidden test | Separate repeats | Other cell type |
|---|---:|---:|---:|
| Separate readings | 62.7% | 66.6% | 55.8% |
| Drug-free adjustment | 62.4% | 66.1% | 56.4% |
| Other cell scores | 64.0% | 59.6% | 53.3% |
| CellGemma | 55.8% | 55.5% | 51.4% |
| Regression | 64.9% | 69.2% | 56.9% |
| ParticleGAN 1 | 60.4% | 64.7% | 56.2% |
| ParticleGAN 2 | 64.2% | 68.3% | 56.0% |

Each method chose its own quarter. On [the same pairs](same_pairs.csv) we can isolate the effect of changing the predicted order. No model consistently beat the simple alternatives by our required margin. None used the second lab’s gene measurements for these predictions.

## What happens at more realistic levels?

We applied the rule again within each group. Blood requires a lab level within the earlier free blood estimate for both drugs. Growth also requires at least 80% growth in nearby tests for both. Each drug pair can occur at several levels.

| Group | Check | Comparisons kept | Drugs | Correct |
|---|---|---:|---:|---:|
| Lower | Hidden test | 1,892 of 7,568 | 208 | 66.6% |
| Lower | Separate repeats | 6,763 of 27,051 | 206 | 59.5% |
| Blood | Hidden test | 183 of 731 | 90 | 64.7% |
| Blood | Separate repeats | 722 of 2,888 | 93 | 58.2% |
| Blood and growth | Hidden test | 39 of 154 | 30 | 50.3% |
| Blood and growth | Separate repeats | 126 of 501 | 34 | 61.6% |

The limited data here do not support filling any treatment gaps.

[All growth checks](growth.csv) · [Missing repeats](eligibility.csv) · [Uncertainty by family and plate](ranges.csv) · [Before filtering](../plate_references/README.md)
