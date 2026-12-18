# Did a better way to match drugs uncover a treatment?

**No new drug passed both lab checks.** We compared 160 medicines across COPD, osteoporosis and Alzheimer’s. We checked every usable combination of two amounts for each drug in each study, 2,520 in all. Only pralatrexate in the bone study produced the repeated gene response. It did so at three combinations of amounts. All three had a cell growth warning.

[Compare two medicines](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare) · [Interactive results](https://difflabai.github.io/copd-perturb-gan/comparisons/#head) · [Plan](https://github.com/difflabai/copd-perturb-gan/commit/946949f2405b4cf89590cc22e8243ebac4ec279d) · [Predictions before scoring](https://github.com/difflabai/copd-perturb-gan/commit/22e31e739ed86d8675ab26bda1fc11a71c091370)

## What changed for each study?

| Study | Medicines with two usable amounts | Combinations checked | Repeat gene responses | Passed both checks |
|---|---:|---:|---:|---:|
| COPD | 112 | 1,221 | 0 | 0 |
| Osteoporosis | 122 | 1,260 | 3 from the same medicine | 0 |
| Alzheimer’s | 7 | 39 | 0 | 0 |

The 241 medicine and study results cover 160 different medicines. Of those, 159 had a partner in at least one study. The 5,156 comparisons cover 4,461 distinct pairs of drugs. We tested whether the earlier choice of amounts had hidden a stronger response. We found two more ways to see the same signal in pralatrexate. The three pairs reuse just three amounts, 0.37037, 1.11111 and 3.33333 µM. The measured and generated disease profiles agreed on all three. Neither gives us evidence of fracture prevention.

In the next step we asked the models which of two drugs had the stronger response. **Only 27 of the 5,156 comparisons had a drug that passed the repeat gene test.** All 27 involved pralatrexate. Both ParticleGAN runs, the average and the median all picked it in all 27. CellGemma alone picked it 25 times and regression on all inputs picked it 26 times. These are repeated checks of one drug. No method demonstrated that it could pick more treatments that work.

## Did ParticleGAN help?

**We couldn’t show an advantage.** We made 5,156 comparisons, up from 1,270 at the same standard. The new information mainly tells us how hard it is to tell two weak responses apart. Both measured drugs fell short in 5,129 comparisons.

| Study | Pairs | ParticleGAN 22 | ParticleGAN 251 | CellGemma alone | Regression on all inputs |
|---|---:|---:|---:|---:|---:|
| COPD | 2,503 | 49.4% | 52.7% | 56.1% | 53.3% |
| Osteoporosis | 2,633 | 54.0% | 53.8% | 53.9% | 55.9% |
| Alzheimer’s | 20 | 55% | 35% | 60% | 60% |

Here is the same comparison restricted to pairs that **could not be compared before**.

| Study | Added pairs | ParticleGAN 22 | ParticleGAN 251 | CellGemma alone | Regression on all inputs |
|---|---:|---:|---:|---:|---:|
| COPD | 1,841 | 48.5% | 52.0% | 55.7% | 52.5% |
| Osteoporosis | 2,032 | 54.0% | 53.5% | 53.9% | 55.4% |
| Alzheimer’s | 13 | 9 of 13 | 6 of 13 | 9 of 13 | 7 of 13 |

* **COPD.** Against regression using the same inputs, ParticleGAN trailed by 3.8 and 0.6 percentage points. The 95% ranges for the paired differences were −7.1 to −0.6 and −4.1 to +2.8. CellGemma alone averaged three predictions. Its 56.1% accuracy had a range of 48.8% to 63.5%. That includes chance.
* **Osteoporosis.** Regression got 55.9% right (50.7% to 61.3%). ParticleGAN’s differences from it were −1.9 and −2.1 points, with ranges of −5.8 to +1.9 and −5.2 to +1.1. The single positive drug had a growth warning. We would still set it aside.
* **Alzheimer’s.** Only six families contributed. A difference of one pair changes the estimate by five points. We need more measured drugs to judge these rankings.

Including CellGemma in the fixed ParticleGAN scores changed accuracy by −1.4 and +1.6 points for COPD and +0.2 and −0.5 points for bone. The ranges for all four changes include zero. Changing the rule to prefer more shared lines or giving each pair of families equal weight did not qualify a model. Neither did any subset below. We used the same two seeds as the prior study and reported both.

## Why more pairs can still leave us short of evidence

**The lab readings often changed order.** We compared each drug’s weaker response across two amounts on the first plate with its weaker response on the remaining plates. Only 3,061 of 5,156 comparisons gave the same order. That is a check on repeatability. It puts no fixed limit on model accuracy.

| Study | Pairs of families | Same order on repeat | Shared a target plate at each amount | Both drugs had growth support |
|---|---:|---:|---:|---:|
| COPD | 2,088 | 1,465 of 2,503 | 269 | 165 |
| Osteoporosis | 2,395 | 1,584 of 2,633 | 413 | 150 |
| Alzheimer’s | 15 | 12 of 20 | 10 | 4 |

We require two distinct growth readings within the earlier blood estimate and no nearby warning for each drug. **None of the 319 pairs meeting that requirement had a repeat gene response.** When we restricted the comparison to those pairs, ParticleGAN got 45% and 53% right in COPD and 45% and 42% right in the bone study. On shared plates it got 57% and 55% in COPD and 53% and 53% in bone. The [complete table](../../../docs/comparisons/head-scores.csv) gives each subset, including the four Alzheimer’s pairs with growth support and all other methods.

A useful next measurement would add an independent answer where the shortlists disagree. We would start with the [19 missing tests shared by two versions of the search](https://difflabai.github.io/copd-perturb-gan/comparisons/#why). A gene change alone would still leave the practical questions open. We want to know whether people can breathe and stay active, avoid fractures, or retain memory and independence with tolerable harms.

## Where did we get four times as many comparisons?

Our earlier method chose two amounts for each drug. Two drugs might happen to have been measured at different amounts, so the comparison stopped there. We looked through the rest of each drug’s measurements. If the lab had also tested both at the same two amounts, we could use those readings to compare the drugs directly.

For example, the neural study used 0.37 and 1.11 µM for olaparib and 0.12 and 0.37037 µM for vorinostat. The archive included both at **0.12 and 0.37 µM** in the target cells and 18 other cell lines. This is an example of matching existing data. We did not round 0.37037 down to 0.37. [See the comparison](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=alz&first=CHEMBL521686&second=CHEMBL98)

| Study | Earlier pairs | Now comparable | Added | Drugs in a pair | Chemical families |
|---|---:|---:|---:|---:|---:|
| COPD | 662 | 2,503 | 1,841 | 111 | 101 |
| Osteoporosis | 601 | 2,633 | 2,032 | 121 | 112 |
| Alzheimer’s | 7 | 20 | 13 | 7 | 6 |

Both columns require the same three or more other cell lines for both drugs at both amounts. The [earlier published ordering table](RESPONSES.md#what-if-we-hold-the-amounts-exactly-equal) required equal amounts but allowed different reference lines. That is why its counts differ. The comparisons here use medicines already present in the [241 checks](COVERAGE.md). Dacarbazine in the COPD study and darunavir in the bone study each have two usable levels but no qualifying partner. They remain in the check of all amounts.

Some previously comparable pairs also have a better match under the rule fixed in advance. The selected amounts changed for 205 COPD pairs and 192 bone pairs. We distinguish them from the 3,886 pairs for which we could make no comparison before. Within each study a drug pair contributes once to each analysis. Changing amounts or repeating a plate adds no new patients, donors or medicines.

## What was held back?

The [analysis plan](HEAD_TO_HEAD_PLAN.md) was committed after inspecting study coverage and prior results. The exact combinations and predictions were committed before scoring these matchups. The analysis is retrospective. Reusing data from earlier work limits what it can establish.

* **Same conditions.** Within each study we compared drugs from different chemical families at 24 hours. Each needed at least two passing plates in the target and in each of the same three or more other lines at both amounts. We excluded target plates and the target line from inputs, plus NEU for the neural study. Each reference line counted once.
* **Same amounts.** Both levels had to fit within each drug’s earlier free blood estimate and 10 µM. The higher was at least twice the lower. We selected the highest common upper level, then the highest compatible lower one, without consulting outcomes. Blood estimates do not establish the active amount in the lung, bone or brain. The concentrations describe cell experiments.
* **Same predictors.** We used the [locked models trained at more amounts](EXTEND.md). They include two ParticleGAN 0.18.1 unified_v17 searches, each using 24 examples and 1,200 steps, and three frozen CellGemma representations. We kept their fitted weights. No held family contributed training labels. We used 20,699 unique archived profiles for 1,152 combinations of study, compound and concentration. Of those, 670 needed additional CellGemma inference. All earlier predictions reproduced on the original inputs.
* **Same outcome.** We chose the drug with the stronger of the two drugs’ weakest predictions across both amounts. We checked it against the weakest measured response across the first plate and the pooled remaining plates at each amount. We gave ties in predictions half credit and left tied outcomes out of the accuracy calculation. Ranking responses differs from clearing the original threshold on all four readings. We applied the earlier cutoffs for measured and generated disease profiles separately.
* **Uncertainty.** We drew whole chemical families with replacement 2,000 times per study, sharing the draws across models and multiplying each pair’s two family counts. We give the middle 95% of valid draws for the fixed predictions. A draw containing no usable comparison contributes no estimate. We also counted each family pair once, prioritized more shared lines, and checked subsets with shared target plates, agreement between readings and growth measurements. These analyses do not create independent replications.
* **Decision.** To claim improved ordering we required at least 30 families and both ParticleGAN runs at least five percentage points ahead of five simple methods. These were the average, the middle reading and three regressions using measured data, all reference data or all inputs. The lower paired bounds had to clear zero against all five and against chance. We also tested the same weights after removing the three CellGemma inputs. The saved results include the uniform and Gaussian searches. We did not select a new model from this check.

## Check the numbers

[Methods and commands](REPLAY.md#compare-drugs-at-shared-amounts) · [Chosen amounts and lines](../../../docs/comparisons/head-design.csv) · [Predicted differences](../../../docs/comparisons/head-predictions.csv) · [All eligible amounts and readings](../../../docs/comparisons/head-observed.csv) · [Pair credits](../../../docs/comparisons/head-pairs.csv) · [Accuracy and uncertainty](../../../docs/comparisons/head-scores.csv) · [Paired differences](../../../docs/comparisons/head-gains.csv) · [Decisions](../../../docs/comparisons/head-decision.csv)

In the prediction file a positive difference favors drug a and a negative one favors b. In the pair file the method columns are credits for a correct choice. Filter on rule **highest** for the main comparison. In the score files use weight **drugs** and group **all** or **added**. Weight **families** gives every distinct family pair one vote. Raw counts in both rows refer to the original drug pairs. Columns for single hits count comparisons in which just one drug cleared the direct repeat threshold.
