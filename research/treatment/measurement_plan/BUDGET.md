# Which missing tests matter?

**We don’t need more gene results to decide whether to switch to the 18 December ParticleGAN rankings.** None of the three studies can meet the [rules we set for switching](EXTEND_PLAN.md) on these ten-drug lists with the existing growth data. If that’s the only decision, stop here.

If we want the score differences, **55 tests would narrow every difference to at most two adjacent values. All 68 would settle every difference.** That’s out of 710 gaps in the original drug search. These are lab checks. The other gaps may matter to a new search or to an individual drug. We have not measured any of the 68. Knowing which search found more gene hits cannot tell us whether a drug will help patients.

[Try your own results](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#try) · [Download the tests in order](../../../docs/comparisons/budget-steps.csv) · [Plan recorded before this calculation](BUDGET_PLAN.md)

**What if we question a single miss?** Keeping only repeated misses would require 66 tests to bring the scores within one hit or 80 to settle them. The model decision stays the same. [Check the 12 additional results](REPEAT_BUDGET.md)

## What stops us from switching?

Both runs of the new model had to beat each required alternative by at least **two extra repeat gene hits per ten picks**, without adding a growth warning. These are necessary conditions. A win would still require hits from different chemical families, sufficient growth data, better ordering with uncertainty accounted for and independent confirmation.

* **COPD.** Run 251 changed one pick. It chose moclobemide where its earlier version chose clotrimazole. Nine identical picks contribute equally to both totals. Even if moclobemide passes and clotrimazole misses, the new list wins by one at most.
* **Osteoporosis.** Both runs share nine drugs with the simple average. With the existing misses, run 251 can at best tie its earlier version. There are only 25 chemical families in this pool, below the required 30.
* **Alzheimer’s.** The gene counts could still favor both new lists. But run 251 selected mycophenolate mofetil, which has a growth warning. The regression on measured inputs had zero recorded warnings among its ten picks. A favorable gene response can’t remove the warning. Missing growth data leave additional uncertainty in all three studies.

For each study we asked how much both runs could lead by **at the same time**, using one outcome per drug for every list. We made even the most favorable combinations available. Each number below is the best possible value of the smallest lead across the 12 required comparisons. One generous assumption was to allow every old miss to change in a fresh experiment. Another, stricter score counts only gene hits with two currently usable growth readings within the estimated blood range and no nearby growth warning.

| Which gene hits count? | COPD | Osteoporosis | Alzheimer’s |
| --- | ---: | ---: | ---: |
| Keep earlier misses | +1 | 0 | +5 |
| Let every old miss change | +1 | +1 | +5 |
| Keep misses and require existing growth support | 0 | 0 | 0 |

These are ceilings on the smallest advantage. They say nothing about how likely each outcome is. The last row asks a different question. A missing growth reading does not count as a failed gene reading. An estimated blood level does not establish exposure in diseased tissue. [Best and worst cases](../../../docs/comparisons/budget-feasibility.csv) · [All 84 ranges](../../../docs/comparisons/budget-bounds.csv)

## If we need the scores, what do we measure?

One test checks one drug in a single study at two fixed amounts. All four gene readings must pass, two at each amount. We keep previous misses for this calculation. An incomplete or unusable test still leaves a gap. The 68 tests involve 66 different drugs. Repeating a drug in another study requires a separate test.

| Study | First group | Add to get within one hit | Add to settle every difference | Total |
| --- | ---: | ---: | ---: | ---: |
| COPD | 4 | 7 | 3 | 14 |
| Osteoporosis | 4 | 3 | 1 | 8 |
| Alzheimer’s | 11 | 26 | 9 | 46 |
| **All studies** | **19** | **36** | **13** | **68** |

1. **Start with the 19 shared tests** if we still want the earlier comparisons. All 19 help both earlier searches. Eighteen also check the third version. We’d know 19 of 84 differences exactly, up from three today. The widest remaining range would still span 13 hits.
2. **Add 36 tests for a total of 55.** We’d know 49 differences exactly, including 18 in COPD, 23 in osteoporosis and eight in Alzheimer’s. Each of the other 35 would have two possible values one apart, such as a tie or a one-hit lead. We can guarantee this before seeing any new results. If our goal were to finish as many comparisons as possible, a simpler order by number of comparisons affected would finish 63 at the same cost, but could leave some ranges three hits wide.
3. **Add 13 more only if exact differences matter.** Measuring all three sets separately would take 29 + 40 + 60 tests. Sharing the same results removes 61 duplicate tests. The two earlier searches need 50 distinct tests and the latest needs 60. They share 42. If the earlier 50 have already been run, we need 11 additional tests to get within one hit or 18 for exact differences.

With the [original first-miss rule](SINGLE.md), 55 complete binary answers could take 55 to 220 new gene readings. For 68 the range is 68 to 272. This excludes controls, growth, technical failures and follow-up. We [found cases where one low reading hid a later response](SINGLE.md). A decision to drop a drug from further research would require a different standard.

The first 19 include **clotrimazole in the lung study** and **rabeprazole in the bone study**. These affect 13 and 10 comparisons respectively and are the only two of the 19 with two usable growth readings in range and no nearby warning. Of the 68, nine meet that growth condition, five have a warning and 54 have insufficient support. The first 55 include eight with support, four warnings and six tests with only one or two other cell lines to guide predictions. We retain warnings in the score comparison. These are checks on predictions, with no basis here to use these drugs for the diseases.

## How much precision is worth buying?

For each allowed range width, we found the smallest number of tests from scratch. A width of two means three possible differences, such as −1, 0 and +1. Each column is a separate goal. Each row can involve a different set of drugs. The counts for all versions include both earlier versions and the latest comparisons on the same fixed pools as in each original search.

| Widest range allowed | Earlier versions | Latest only | All versions |
| --- | ---: | ---: | ---: |
| Three hits | 29 | 36 | 40 |
| Two hits | 36 | 43 | 46 |
| One hit | 43 | 49 | 55 |
| Exact | 50 | 60 | 68 |

Keeping the first 19 still permits the minimum of 55. If we drop that commitment, a different 55-test plan reduces growth warnings from four to three, with 38 differences settled exactly. [Every budget](../../../docs/comparisons/budget-coverage.csv) · [Alternative test lists](../../../docs/comparisons/budget-plans.csv) · [Earlier plans against the new comparisons](../../../docs/comparisons/budget-overlap.csv)

## What went into the calculation?

We fixed this [retrospective plan](BUDGET_PLAN.md) in [commit 2d19c22a](https://github.com/difflabai/copd-perturb-gan/commit/2d19c22ab837263b7624d8867e392f9327b41153) after seeing the earlier rankings and some overlaps. We reused the frozen [ParticleGAN 0.18.1 and CellGemma searches](EXTEND.md). This step uses no new inference or patient observations. Each study contributes 28 comparisons. We never compare raw hit totals from different candidate pools.

* The [original and corrected searches](RESPONSES.md) use 138 drug and study questions. In each version, two ParticleGAN runs compete with a median and two regressions. That gives 12 differences per study across the two versions.
* The [expanded search](EXTEND.md) uses 162 questions, including 68 in COPD, 26 in osteoporosis and 68 in Alzheimer’s. The two runs compete with the mean, median, three regressions and the earlier model with the same starting seed on this same pool. That gives 12 required comparisons per study. Four more ask what changes against CellGemma alone and with the three CellGemma features removed. Seeds 22 and 251 mark starting points for training. They add no biological samples.
* If we only include the two current runs, five simple models and CellGemma alone, we need 54 different tests. That set includes 17 of the original 19. Adding the previous runs and checks with CellGemma features removed brings the count to 60. It makes methocarbamol in Alzheimer’s relevant too, bringing the overlap to 18. Metformin in Alzheimer’s affects only the earlier comparisons.

For each [pair of lists](../../../docs/comparisons/budget-picks.csv), a pass on a drug exclusive to ParticleGAN contributes +1. A pass exclusive to the alternative contributes −1. A shared pick or a miss adds zero. We [match the drug, study and both amounts](../../../docs/comparisons/budget-questions.csv) before sharing any result. The width of each difference is the number of unanswered picks with a [nonzero contribution](../../../docs/comparisons/budget-effects.csv). We allow either outcome for each unknown. Ranges capture what the missing results could change. They are not confidence intervals and need not all reach their endpoints together.

The [solver](budget.py) minimizes how many tests we choose while keeping each width below or at the given limit. We break ties by preferring more growth support, fewer warnings, more tests backed by at least three other cell lines, then more comparisons affected, then chemical identifiers. We use binary integer optimization with a zero relative gap. A second formulation groups identical patterns and maximizes how many results can remain unknown. We separately verify the best simultaneous advantage by checking every assignment of the few results with conflicting directions. [Small examples checked by enumeration](test_budget.py) · [Calculator checks against individual picks](test_budget_page.py) · [Reproduce the results](REPLAY.md#find-the-smallest-follow-up)
