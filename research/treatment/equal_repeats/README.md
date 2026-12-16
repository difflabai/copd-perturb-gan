# Would repeating the lab tests help with COPD?

**240 of 359 incomplete comparisons need at least one new drug level.** For 31 others we could fill in the repeats without changing levels. Every reading we have at those levels missed the gene target. We found no new candidate for breathing or lung function.

![Of 359 incomplete comparisons, 188 need two new levels, 52 need a second level, 31 need repeats and 88 need a blood or identity check.](../../../docs/repeat-cost.svg)

[Look up the medicines](https://difflabai.github.io/copd-perturb-gan/#repeat-cost) · [Download the missing tests](medicines.csv) · [Original results](../parent_levels/current.csv)

**Riluzole still needs two new levels.** It has [growth checks in two labs](../outside_growth/README.md), so a new gene test could change what we know. Repeating an old high level wouldn’t answer that question. We’d still need to verify exposure in airway tissue and measure an improvement in mucus clearance with healthy cells.

## How much work is missing?

We counted individual lab plates at 24 hours, including usable samples that were missing from the original combined data. Each medicine needs readings at two amounts that fit our estimate of free drug in blood. The lower amount must be at most half the higher one. Here we asked for two plates per level.

| What’s missing | Medicines |
|---|---:|
| Two new levels | 188 |
| A second level, including some that also need a repeat | 52 |
| Repeats at levels already tested | 31 |
| A blood measurement | 55 |
| A positive lower estimate, where we only have a range starting at zero | 30 |
| A check of which form of the drug was tested | 3 |
| Total | **359** |

Amiloride is one plate short of complete repeats. All six plates already measured at the two levels missed the target. We’d use new results to check a negative finding.

For the 271 with a usable estimate and verified identity, full coverage would require **at least 930 additional drug readings**. That’s 428 new levels measured twice and 74 repeat readings at existing levels. One lab plate can carry many readings. We didn’t count controls, failed tests, cell growth or checks in different donors. This is a minimum for coverage, not a proposal to run every test.

## Did anything hold up in range?

Across all 529 medicines, 201 had two suitable levels in individual samples. 96 had repeats at both. In 81 cases we could check both levels on at least two of the same plates. We found no medicine that met the target on two plates at even one level in this range. Bupropion stood out on its only plate at one level. Only one of six [checks accounting for smoking](../individual_wells/README.md) pointed the same way.

[All individual results](testing.csv) · [Every pair with two hits per level](all_signals.csv) · [How we counted](REPLAY.md)

## How often did a hit repeat?

At a common high concentration of 10 µM, we had between two and 91 plates per drug. We gave each medicine the same weight and tried every way to draw two different plates. When the first plate met the target, the second did so **21% of the time**. The 95% range across chemical families was 11–31%. This high level can exceed the amount in blood.

| Same amount in the same cell type | Medicines | How often a positive repeated |
|---|---:|---:|
| Any two plates | 428 | 21% |
| Any two plates, limiting the list to drugs in more than one project | 217 | 24% |
| Same list, drawing from different projects | 217 | 22% |

Only 8 drugs had a hit in at least two projects. A project code groups experiments in the same archive. It doesn’t establish independent labs or donors. The 95% range for the last row was 7–34%. We can’t tell how much changing projects affected agreement.

For 336 medicines we could hold a third plate aside. When the average gene pattern of the first two passed, the third passed 29% of the time. When both passed separately, the third passed 30% of the time. Both rates depend on which medicines were tested.

## Did ParticleGAN help?

**We wouldn’t change the ranking method.** We trained on 449 other compounds. Each method chose ten medicines from the same 428. The main score averages the weaker reading from two plates. A higher number is better. A double hit means both plates met the target. The expected count averages over every way of choosing two plates per medicine.

Run 1 picked two drugs with at least two positive plates, cabozantinib and selumetinib. Both raised growth warnings. Replacing the generated inputs with the measured versions gave the same ten names.

| How we chose ten | Weaker score | Expected double hits |
|---|---:|---:|
| ParticleGAN, run 1 | 0.0179 | 0.21 |
| ParticleGAN, run 2 with a numerical repair | 0.0246 | 0.31 |
| Regression | 0.0246 | 0.26 |
| Best weights from a random search | 0.0443 | 0.63 |

Run 2 stopped at step 12. Higher precision on that operation let it finish. We kept this result separate and the two-run test incomplete. Every double hit found by these four methods raised a growth warning.

The same fix let us finish both previous attempts that stopped in the [six-hour study](../other_times/README.md). Each found one later hit. Neither repeated on the first plate and the others separately. The mean scores were 0.0420 and 0.0703, below regression at 0.0970. [Check the two retries](earlier_check.csv)

The drug readings, training data and comparison scores are historical. We kept the original decision for every medicine. The experiment can compare predictions about gene activity, not effects on people.

[All 50 methods](methods.csv) · [Ten picks per method](picks.csv) · [What repeated](confirmation.csv) · [Plan](PLAN.md) · [Reproduce the checks](REPLAY.md)
