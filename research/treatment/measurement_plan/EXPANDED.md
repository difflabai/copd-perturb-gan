# More training data helped us compare drugs. Did it change the shortlist?

**No. We found enough comparable examples for 35 of 162 open questions, up from 21.** Keeping every earlier miss leaves 20, up from 13. Only two of those 20 also fit the recorded blood estimate and had no growth warning. Both still need the missing measurements. Neither cleared a new test here.

| Study | Questions | At least 30 matching families before → after | Still open if we keep earlier misses |
|---|---:|---:|---:|
| COPD | 68 | 15 → 26 | 13 → 17 |
| Osteoporosis | 26 | 6 → 9 | 0 → 3 |
| Alzheimer’s | 68 | 0 → 0 | 0 → 0 |

A match requires the same two concentrations on the same three cell lines from the question. **Papaverine** in the lung study went from 98 to 138 families. **Regorafenib** in the bone study went from 16 to 32. Require all the lines in each question and those counts drop to 7 and 18. The [counts for each question](expanded/support.csv) describe training coverage. A total blood estimate says little about free drug in a particular tissue.

[Study plan](https://github.com/difflabai/copd-perturb-gan/commit/210dba0cfb448fff24187a5f7db1b864f62b66e4) · [What happened without shared lab batches](BATCH.md) · [A larger test for neural cells](OUTSIDE.md) · [Reproduce](REPLAY.md#extra-families-and-batch-checks)

## Can we predict results on other compounds?

We found data we had left out by requiring inputs from an older experiment. We recovered **2,382 more compound and concentration records** and ran CellGemma on the missing inputs. We kept relatives of earlier compounds out of this first test. That left 1,901 records for 269 compounds in 239 chemical families across the three studies. Some lacked a comparable opponent.

We [saved the predictions](https://github.com/difflabai/copd-perturb-gan/commit/86722f2301b7889008f765fad2f4f3494b734107) before scoring. For each pair we ask which drug had the stronger gene response on its weakest reading across both amounts, on the first plate and the remaining plates combined. A coin flip averages 50%. The last column checks whether the lab itself gave the same order twice.

| Cells | Comparisons | Compounds / families | ParticleGAN runs | Mean of other cell responses | Regression on other cells | Lab order repeated |
|---|---:|---:|---:|---:|---:|---:|
| Lung | 34,401 | 115 / 110 | 55.5%, 54.9% | 58.1% | 57.9% | 57.3% |
| Bone | 17,484 | 93 / 88 | 53.4%, 51.4% | 57.1% | 58.7% | 54.9% |
| Neural | 42 | 7 / 7 | 41.4%, 41.9% | 41.4% | 56.2% | 62.9% |

The 650 pairs with a single repeat response in bone all came from **two compounds**, combretastatin A4 and omacetaxine mepesuccinate. Both carried growth warnings. The two searches picked the responder 496 and 407 times. Regression picked it 637 times. Copanlisib had no matched opponent at the amounts that passed. The result failed the every-plate check and growth was unknown. No compound passed in lung or neural cells. [Signals](expanded/transfer/signals.csv) · [All scores](expanded/transfer/results.csv) · [Uncertainty on the differences](expanded/transfer/contrasts.csv)

We weight amounts as in the earlier medicine comparison, then give each family pair the same weight within an amount pair. Two of 50 bone amount pairs were missing, accounting for six of 2,633 original comparisons. All 42 lung and both neural amount pairs were represented. Results with one vote per drug pair are included in the same files.

## Does including those compounds in training improve the original medicine test?

We then added the extra rows to **training**, rebuilt all the models, and [froze predictions](https://github.com/difflabai/copd-perturb-gan/commit/16b937d0eb94ab1501bd74b9b82783556961760f) on the same 5,156 medicine comparisons as [before](MATCHING.md). These results answer a separate question. Do not pool them with the first test.

| Cells | Training records | ParticleGAN before | ParticleGAN after | Direct fit to pairs after | CellGemma average after |
|---|---:|---:|---:|---:|---:|
| Lung | 3,774 | 55.0%, 56.0% | 54.1%, 55.5% | 56.3% | 55.4% |
| Bone | 2,277 | 53.7%, 52.9% | 53.7%, 54.8% | 55.6% | 48.9% |
| Neural | 636 | 55%, 40% | 55%, 65% | 50% | 60% |

The neural test still had only 20 comparisons from six families. None of the three studies met the [rule for a reproducible improvement](expanded/training/decisions.csv). When creating examples for the generator, **only 3 of 236 lung compounds, 3 of 187 bone compounds and 0 of 40 neural compounds** passed the repeat test at any eligible pair of amounts. All six had growth warnings. The broader search, including later training stages, recovered the [earlier laduviglusib signal](../wider_plates/README.md). It failed the stricter check on individual plates.

We used ParticleGAN 0.19.0, Unified v21, linear output and 1,200 steps per search, with fitted starting examples. Each pair of results lists seeds 22 and 251. Intervals resample whole families 2,000 times, holding the fits fixed. These are retrospective comparisons within the same archive. They cannot establish an effect on breathing, fracture risk or memory.

[Starting examples](expanded/training/examples.csv) · [Accuracy and intervals](expanded/training/primary.csv) · [Paired changes](expanded/training/changes.csv) · [Source data and splits](expanded/design.csv)
