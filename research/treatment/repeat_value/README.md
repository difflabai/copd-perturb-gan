# Can we skip some repeat tests for COPD?

**A cap of ten usually saved us nothing. Cutting the list in half would have lost about four in ten signals that repeated.** Of 428 medicines, seven looked promising on a first plate. Two did again on a second plate. Both slowed cell growth.

For a [stricter comparison](../repeat_pattern/README.md), we held out entire lab plates as well as drug families. This left 376 medicines at 10 µM. Crizotinib and midostaurin repeated at 10 µM. Both had a growth warning and neither was covered by the earlier blood estimate.

![Keep every positive, up to ten or half. Retained 100%, 99.7%, 60.4% of double positives respectively.](../../../docs/repeat-value.svg)

[Look up the medicines](https://difflabai.github.io/copd-perturb-gan/#repeat-value) · [First and second readings](medicines.csv) · [Change the budget](expected.csv)

We measured how often a change in gene activity in lung cells showed up again. We compared medicines at the same concentration, 10 micromoles per litre (µM). This amount may exceed what reaches the blood. A positive means the gene change passed the lab threshold.

**Crizotinib and midostaurin both raised growth warnings. Among all 173 medicines with repeated readings at levels within the blood estimate, none reached our gene target on two plates at the same level.** The cells came from a lung cancer line. Even a repeated gene result wouldn’t show an improvement in breathing. [See the earlier growth and concentration checks](../equal_repeats/README.md).

## Would ten tests really be enough?

Choosing the ten strongest first readings in our original replay caught both double positives. That depended on which plate came first. We varied the order of the plates 5,000 times, keeping shared plates together. Each time we repeated only the strongest positive first readings up to the stated limit.

| Rule | Average repeat tests | Double positives kept | Replays missing at least one |
|---|---:|---:|---:|
| Check every positive | 6.2 | 100% | 0% |
| Up to ten | 6.2 | 99.7% | 0.34% |
| Stronger half | 3.4 | 60.4% | 44.36% |

Each replay uses the same experiments. We also calculated the answer directly if each medicine draws its plates independently. Taking up to ten retained 99.8% of double positives. [All the replays by rule](shuffles.csv) · [How we varied the order](SENSITIVITY.md)

## What did the models add?

Learning how much to trust the first reading reduced average squared error by **34%** compared with copying it. A regression using all the inputs improved on that simple forecast by 3%. It kept nearly the same accuracy when we replaced generated readings with measured ones. Neither ParticleGAN run beat both regressions. A more accurate forecast across all medicines doesn’t guarantee that we can find the few repeat positives.

| Forecast | Error × 1,000 ↓ | Double positives in first ten | Kept when repeating half |
|---|---:|---:|---:|
| Use the first score | 3.004 | 2 of 2 | 60.4% |
| First score and concentration | 1.981 | 2 of 2 | 60.4% |
| Other data only | 2.036 | 1 of 2 | 58.0% |
| Combine all inputs | 1.919 | 1 of 2 | 58.7% |
| Use measured replacements | 1.921 | 1 of 2 | 59.7% |
| ParticleGAN, precision check | 1.922 | 1 of 2 | 61.1% |
| ParticleGAN, second run | 1.933 | 0 of 2 | 54.3% |

The error uses **every possible first and next plate** at 10 µM, giving equal weight to each medicine. The ten choices use the one original order, including first negatives if fewer than ten passed. The last column uses the 5,000 replays. The method with other data only uses chemical features and predictions from other cells, including CellGemma. We tested ParticleGAN as a way to combine those with the first plate and drug concentration. The two runs used seeds 22 and 251.

The first run failed twice on the released library. We show a separate precision check with a more accurate matrix calculation. Only the second run finished on the unmodified release. We kept the failures and tested each run with generated inputs replaced by their measured counterparts.

[All forecasts and paired uncertainty](metrics.csv) · [Budgets and misses](budget.csv) · [Model checks](REPLAY.md)

## How much could we compare?

Of **484 medicines** with repeats somewhere, 429 had all the inputs for these models. At 10 µM, 428 had two or more plates, including 217 with plates from at least two archive projects. Below 10 µM, we could compare 260 medicines at 1,854 measured drug levels. Within the blood estimates the common set covered 149 medicines and 626 drug levels. The sets overlap.

These results let us compare forecasts today. They add no missing measurements to the [two-level treatment screen](../parent_levels/current.csv) and do not show that a medicine helps people. [Full counts](coverage.csv) · [Plan](PLAN.md) · [Replay and limitations](REPLAY.md)
