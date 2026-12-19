# Which drugs need a second growth check?

**Keep the growth curve as the benchmark.** In a separate Sanger screen, the curve caught seven growth warnings in ten choices. ParticleGAN caught six in both runs. Using just one growth reading caught three. The curve found every one of the same six problems and one more, at a particular level of erlotinib. We would check a suspicious growth result before spending scarce samples on a gene test.

[Look up a medicine or compare ten picks](https://difflabai.github.io/copd-perturb-gan/growth-check/) · [Study plan](COMPARABLE_PLAN.md) · [Replay](COMPARABLE_REPLAY.md)

## Does this change the treatment list?

**No.** We looked up two amounts per proposed experiment in NCI, CTRP and Sanger. Only **19 of 162** had both measurements within the same protocol. Some were already known. A match can expose a misleading gene result. It cannot establish benefit, tolerability or an effective dose.

| Study | Questions | At least one amount | Both amounts in one protocol | Both in the line used for the gene comparison |
|---|---:|---:|---:|---:|
| COPD | 68 | 15 | 4 | 4 in A549 |
| Osteoporosis | 26 | 9 | 6 | 6 in THP1 |
| Alzheimer’s | 68 | 23 | 9 | No corresponding nerve cell test |

There are 132 distinct medicines. A question is one medicine and one pair per disease. For each study and material we took the nearest amount within twofold, breaking ties toward the lower amount. A repeated reading cannot cover both. We counted 36 protocol pairs for the 19 questions. The full list includes partial pairs and 115 questions without either reading. This is a separate coverage check and includes drugs without usable model inputs. [Measurements](comparable/results/pairs.csv) · [Question summaries](comparable/results/by_question.csv)

* **COPD.** Papaverine has training examples from [138 related comparisons by cell line and amount](../measurement_plan/EXPANDED.md). One existing PRISM screen covered both proposed levels. The other studies here covered only the lower one. Lapatinib has measurements near both, but only 16 training families match its three fixed cell lines. A549 is a tumor line. A useful follow-up would need to show improved airway function at a tolerable exposure.
* **Osteoporosis.** Regorafenib has 32 matching training families. At 0.0081 and 0.032 µM, the THP1 readings were 118% and 101% of control. The higher amount exceeds the more conservative blood estimate of 0.0255 µM. For capivasertib the Sanger 2 median at the higher amount was 84% while THP1 fell to 62%. Keep the warning. THP1 is a leukemia line. We still need separate measurements of bone breakdown, formation and cell health before addressing fractures.
* **Alzheimer’s.** In Sanger 2 the medians for tretinoin were 96% and 100%. [Immature nerve cell counts](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/outside_growth/README.md) at nearby concentrations were only 76% and 79% of their reference. A reassuring average across other cells cannot dismiss that finding. No panel here establishes brain exposure or preserved memory.

The 162 pairs fit an earlier blood estimate. The column `under_peak` means the earlier screen also had a distinct pair of growth readings in range without a nearby warning. Of those, 21 remain open under the earlier direct gene rule. Nine also have two in-range median readings here, often reusing a prior experiment. None of the new panel or individual-line warnings was on a question without a previous growth warning. External safety, identity and exposure limitations still apply. No missing gene reading was filled by prediction.

## Did ParticleGAN improve the choice?

For the model test the original PRISM result had to be at least 80% of control. We counted a warning if the median in the next lab fell below 80% at the matched amount. A drop could reflect fewer cells, slower growth or a change in the test signal. One pick is one exact drug, protocol and level. A warning is a successful prediction of a problem. It is **not** a drug success.

| How we chose ten | NCI and CTRP | Sanger 2 | Sanger 1 |
|---|---:|---:|---:|
| Medicines with any warning | 45 of 104 | 13 of 34 | 20 of 43 |
| One reading | 4 | 3 | 2 |
| Full growth curve | 9 | 7 | 9 |
| Combine 14 predictions without generated cell profiles | 10 | 5 | 9 |
| Combine all 16 by regression | 9 | 6 | 9 |
| ParticleGAN run 1 | 9 | 6 | 9 |
| ParticleGAN run 2 | 10 | 6 | 9 |

These are the original training data with the new recipe. At the estimated free blood limit the two ParticleGAN runs found **six and seven** warnings at NCI and CTRP, **two and two** in Sanger 2 and **five and five** in Sanger 1. The 14-prediction regression found seven, two and five. Only two medicines in the Sanger 2 subset had any warning. A blood estimate is not a measurement in airway, bone or brain.

**What went right.** We reproduced the [two numerical failures](NUMERICS.md) on 0.19.0 with the older settings. Changing library version alone did not fix them. All 60 new searches finished with Unified v21 and a linear output. Each run used 24 examples, 64 learned particles and 1,200 steps. We varied the examples separately. The primary construction learned 24 sets of weights on differently weighted chemical families. The resulting 24 proposals gave **22 and 24 distinct ordered lists** on NCI and CTRP with the original training data. On the artificial example the two runs tracked the known answer with correlations above 0.999 and stayed below 0.012 in absolute value after shuffling. Direct regression was even more accurate there. [Controls](comparable/control/decision.json) · [Diversity](comparable/predictions/diversity.csv)

**Where we lost ground.** On Sanger 2, the two runs gave an average warning probability of 16.2% and 15.6%. We observed 9.7% when weighting medicines equally. The growth curve forecast 13.3%. Both runs selected nine of the same ten medicines and the same six warnings. Their squared probability errors were 0.0688 and 0.0681, versus 0.0548 for the curve. Each difference had a 95% interval spanning zero. In NCI and CTRP, errors were 0.0670 and 0.0649 versus 0.0660 for regression on all 16. Neither beat the fixed set of controls reliably. We kept every run including the poorer ones.

| Training families used | Run 1 · NCI and CTRP | Run 2 | Run 1 · Sanger 2 | Run 2 |
|---|---:|---:|---:|---:|
| 25% | .1074 | .1047 | .1006 | .1028 |
| 50% | .0802 | .0836 | .0708 | .0742 |
| 75% | .0711 | .0728 | .0606 | .0705 |
| 100% | .0670 | .0649 | .0688 | .0681 |

Lower is better. Both runs improved substantially as we added families. That trend did not always continue to the final quarter. These are the same evaluation medicines each time, with 10,000 whole-family resamples for the full-size comparisons. The original held medicines and chemical relatives were excluded from training. The pretrained inputs can have seen public compounds. Across panels there were just **105 distinct test drugs**. Do not add the denominators as independent samples.

## Could better matched data solve it?

We started with 991 training results on 155 drugs in 152 families. Sanger gave us **428 additional measurements, four additional drugs and three additional families**. Of 142 Sanger 2 training rows, 19 were warnings on 15 compounds. Of 286 in Sanger 1, 47 were warnings. The newer series uses solvent controls and the older one untreated controls. We kept the different protocols and unknown durations separate following the [Sanger raw data guide](https://cog.sanger.ac.uk/cancerrxgene/GDSC_release8.5/GDSC_Raw_Data_Description.pdf).

We found a mistake in the first implementation. One of the 16 predictors kept its old four inputs, missing the new lab indicators. We [documented the correction](SOURCE_FIX.md) after seeing the original results, changed that predictor alone, kept all 15 other inputs identical and **reran the 28 affected searches**. The 32 others had no changing indicator and reproduced their original predictions. On Sanger 2 after the correction, the runs found six warnings each. They had found five and six before the fix. We use the corrected version below.

| Training change on Sanger 2 | Run 1 · change in error (95% interval) | Run 2 |
|---|---:|---:|
| Include the extra Sanger data | +.0032 (−.0022 to +.0078) | +.0007 (−.0070 to +.0083) |
| First remove every shared plate | +.0083 (+.0014 to +.0156) | +.0074 (+.0004 to +.0142) |
| Train and test on opposite cell groups | −.0023 (−.0156 to +.0084) | +.0019 (−.0059 to +.0104) |

Positive means worse than using only the earlier training data on those exact evaluation rows. The third row averages errors across both directions by drug. A second comparison with separate lab indicators alone is in the [paired results](comparable/source/results/comparisons.csv.gz). No change met the prespecified consistency and hit criteria.

**A useful fix for missing data.** Dropping every shared scan left only 4 of 142 training observations in Sanger 2 and 31 of 286 in Sanger 1. Instead we [split 978 distinct Sanger cell lines](CELL_SPLIT_PLAN.md) into two groups by a fixed hash, trained on other drugs in one group, evaluated listed medicines on the other group and swapped. We kept **134 and 252 training observations** respectively in each direction. There were zero shared Sanger models or scans, with no guarantee about overlap outside Sanger. All test drugs remained. At least 100 lines in both halves were available for 184 of 192 and 355 of 401 concentration matches.

| How often did the two halves agree? | Both warned | Only one warned | Neither warned | Positive agreement |
|---|---:|---:|---:|---:|
| Sanger 2 | 16 | 1 | 167 | 97.0% |
| Sanger 1 | 29 | 4 | 322 | 93.5% |

Positive agreement counts twice the shared warnings divided by the sum of positive calls. The high agreement makes it possible to test across different cell lines without losing most of the data. These are two groups from the same lab. They do not demonstrate replication in another lab or in patients.

[Original predictions](https://github.com/difflabai/copd-perturb-gan/commit/aba87c78b4bd5bfc83024efbd8db2024dcdc71e2) · [Corrected predictions](https://github.com/difflabai/copd-perturb-gan/commit/dd99426c6803f5ea56746549ce0bcf0a9579b946) · [Corrections by method](comparable/source/results/correction.csv) · [All scores](comparable/source/results/scores.csv.gz) · [Every pick](comparable/source/results/picks.csv.gz) · [Agreement](comparable/results/agreement.csv) · [Earlier analysis](README.md)
