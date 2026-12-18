# What changes if we check single misses again?

**The model decision stays the same.** Reopening 12 uncertain negatives changes the range of answers in **42 of 84** comparisons. No study can meet all the [conditions for switching](EXTEND_PLAN.md) to the latest ParticleGAN lists. If deciding whether to switch is the sole aim, we don’t need to buy a single test.

For more precise scores, the cost depends on which negative results we accept. The original plan is the right count for completing the existing comparisons because it keeps every earlier measurement. For a fresh experiment we would also check results based on single readings.

| Goal across all 84 comparisons | Keep all earlier misses | Keep only repeat misses |
| --- | ---: | ---: |
| Rule out switching with the current growth evidence | 0 | 0 |
| Leave no more than two adjacent values for each difference | 55 | 66 |
| Know every difference exactly | 68 | 80 |

[Try the cautious plan](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#recheck) · [All 80 tests](../../../docs/comparisons/repeat-steps.csv) · [Original calculation](BUDGET.md) · [Plan recorded before solving](https://github.com/difflabai/copd-perturb-gan/commit/a7f352c517419cb414f6b13e384526db1efcb270)

## Where the extra 12 came from

Each list contains ten drugs. A hit must pass the gene test twice at each of two fixed amounts. We checked the individual plates for those exact amounts in that study. A single low reading at each of two different amounts is **not a repeat** at either amount. Neither is a repeat for the same drug somewhere else.

The three searches cover 162 drug and study questions. We matched **110 existing plate readings** at the selected amounts. They all fell short of the direct gene threshold. These readings include 63 in the lung study and 47 in the bone study.

* 114 questions have no measurement at either selected amount. Of these, 68 can change a score difference.
* 18 have repeat misses at a required amount. Twelve of those involve a disagreement. We keep their misses in both calculations.
* 30 have only singles at the amounts measured. Twelve of them can change at least one comparison. Nine had a single miss at both amounts, and three had one miss at the higher amount only. These are the 12 we reconsider.

The [earlier count of 75 repeat misses](SINGLE.md) covers a broader search using its own choice of amounts. We went back to the actual plates here. We never count extra plates as additional donors. We [kept every old reading](../../../docs/comparisons/repeat-questions.csv) and allow either answer in a separate experiment with four fresh readings. A new pass would leave the old miss in the record.

## How much could that change?

| Study | Additional tests for exact results | Comparisons affected | Biggest shift in a single difference | Best common lead for the latest model |
| --- | ---: | ---: | ---: | ---: |
| COPD | 7 | 19 of 28 | 4 hits | +1 |
| Osteoporosis | 5 | 23 of 28 | 3 hits | 0 |
| Alzheimer’s | 0 | 0 of 28 | 0 | +5 |

One new pass can move any affected difference by just one hit. For example, lacosamide in the bone study affects 14 different comparisons. Several changes can add up in the same comparison. In COPD, run 22 against CellGemma alone goes from a range of −2 to +8 to a range of −6 to +9. These extremes are possible answers, with no probability attached.

We also let each fresh result favor the latest model as much as possible, using one outcome per drug across all lists in the same study. The last column is the largest lead **both** runs could achieve against **every** required model. Those limits stayed the same. COPD and osteoporosis still cannot gain the required two hits. The Alzheimer’s lists still have an extra growth warning in one run. If we count hits only where existing growth data meet the separate check, even the most favorable assignment cannot give both runs a one-hit lead in any study. [Scores before and after](../../../docs/comparisons/repeat-bounds.csv) · [Impact of each drug](../../../docs/comparisons/repeat-effects.csv) · [Decision checks](../../../docs/comparisons/repeat-decisions.csv)

## How much of the previous plan can we keep?

**All of the first 55.** In the cautious scenario they would settle 22 differences, with a gap of six hits still possible in the widest range. Add nine fresh checks of single misses and two first tests at the selected levels, nevirapine in COPD and dabigatran etexilate in osteoporosis.

| Study | Keep | Add | Differences then settled | Add again to settle all |
| --- | ---: | ---: | ---: | ---: |
| COPD | 11 | 7 | 19 of 28 | 3 |
| Osteoporosis | 7 | 4 | 20 of 28 | 2 |
| Alzheimer’s | 37 | 0 | 8 of 28 | 9 |
| **Total** | **55** | **11** | **47 of 84** | **14** |

The 66-test plan leaves 37 differences with two answers one hit apart. It would require up to 264 new gene readings. The 80-test plan would require up to 320, covering 75 distinct medicines. These figures exclude controls, growth measurements, technical failures and further confirmation. No tests are assumed completed in these projections.

* If we already had the original 68 results, seven extra tests would suffice to get within one hit of every difference and 12 for exact differences.
* Starting from scratch also takes at least 66 to get within one hit. With the [same tie preferences](BUDGET_PLAN.md), that list includes three growth warnings and settles 37 differences exactly. Keeping the first 55 includes four warnings and settles 47. The 11 additions to those 55 include no growth warnings, although most lack adequate growth data. Among the 12 rechecks only famciclovir in COPD has two growth readings in the estimated range without a nearby warning. This is a check on model predictions. It gives us no reason to treat a patient with that drug.

We computed each minimum twice using the [original optimization and its complement](budget.py). We also enumerated every combination of the extra passes in each study directly from the ten-drug lists and independently checked the joint lead against the earlier specifications. The inputs are the frozen ParticleGAN 0.18.1 and CellGemma results. We didn’t train another model or collect a new biological outcome.

[All budgets](../../../docs/comparisons/repeat-coverage.csv) · [Which tests to add in each case](../../../docs/comparisons/repeat-plans.csv) · [Source](repeat_budget.py) · [Independent checks](test_repeat_budget.py) · [Reproduce](REPLAY.md#find-the-smallest-follow-up)
