# What could we compare within blood estimates?

**We could compare 285 more drug pairs.** In the 72 new pairs with the biggest differences, neither drug met the gene target on the repeat test. No new lead for breathing or lung function.

![We can check 766 drug pairs at identical levels and 285 more at similar fractions of the two blood estimates.](../../../docs/blood-bands.svg)

[Look up all 1,051 pairs](lookup.csv) · [Which medicines had data?](coverage.csv) · [Gene results](levels.csv) · [Growth results](growth_sources.csv)

## What changed for COPD?

We matched 37 medicines in 627 pairs. The order held up in 65% of the clearest new comparisons. Drug-free samples sometimes looked just as consistent.

Among all 157 of the clearest pairs, the two repeat scores missed the gene target every time. Even the 96 correctly ordered pairs give us no positive result to pursue. The only direct signal anywhere in the growth review came from belinostat at 1.11 µM, below the quarter-peak floor. One of two plates cleared both the measured and generated thresholds.

Removing pairs with a growth warning in any of the additional screens left 178 new comparisons. The clearest 45 got the order right 64% of the time. Neither drug met the target in any of those 45 repeats.

We would need better airway function without impaired cell growth before treating this as a lead for breathing or activity.

## How did we get more out of the lab tests?

The same concentration can be too high for one drug and well within reach for another. We matched readings at similar fractions of the estimated peak level of free drug in blood. Both had to be between a quarter and the full peak. One fraction could be at most twice the other. Neither estimate tells us how much active drug reaches the tissue.

The exact comparison uses the same concentration for both medicines anywhere within their estimated limits. The new comparison can use a different concentration for each drug. A pair can qualify both ways. We counted 342 such pairs once. The chart combines both sets.

| Which pairs? | Clearest quarter | Drugs kept | All pairs correct | Quarter correct |
|---|---:|---:|---:|---:|
| Same concentration | 192 of 766 | 49 | 53.2% | 57.7% |
| Similar fraction of peak | 157 of 627 | 36 | 52.8% | 63.9% |
| New pairs only | 72 of 285 | 36 | 53.0% | 64.7% |
| Four different plates | 152 of 605 | 36 | 52.8% | 63.3% |
| Fits both peak estimates | 148 of 589 | 35 | 52.5% | 62.8% |
| Upper half only | 95 of 377 | 28 | 56.5% | 65.7% |
| No quarter floor | 280 of 1,118 | 56 | 56.1% | 63.1% |

The clearest quarter has the largest difference between the two first readings. We then checked which scored higher on another plate. Each drug gets equal weight. The 95% ranges for order agreement on the clearest new pairs were 31% to 87% across families and 30% to 78% in simulated drug-free samples. In 248 of 1,000 control draws the apparent accuracy was at least as high as the observed one.

## Could ParticleGAN improve the comparison?

On the same 558 eligible comparisons the measured scores got 62% right. The two fixed ParticleGAN searches got 57% and 61%. Neither showed a dependable gain.

| Method | All pairs correct | Quarter correct | Drugs kept |
|---|---:|---:|---:|
| Direct score | 52.3% | 61.7% | 34 |
| Solvent adjustment | 48.7% | 54.5% | 34 |
| ParticleGAN pattern | 53.2% | 61.1% | 34 |
| CellGemma measured | 46.3% | 45.6% | 35 |
| CellGemma generated | 44.3% | 46.8% | 35 |
| Other cells | 57.8% | 69.9% | 35 |
| Measured regression | 55.3% | 58.2% | 35 |
| Regression | 56.5% | 62.5% | 35 |
| ParticleGAN search 1 | 50.2% | 57.1% | 35 |
| ParticleGAN search 2 | 53.6% | 60.8% | 35 |

The pattern uses the ParticleGAN version of the disease score. The searches combine multiple signals, including CellGemma, with the weights already learned in the [high-level comparison](../close_calls/README.md). Each method could choose its own quarter. We kept missing predictions out of this table. A reliable order could help us decide which readings to repeat. It cannot fill in the missing drug tests.

[Study plan](PLAN.md) · [Additional checks](GROWTH.md) · [Drug-free pairs](background.csv) · [Uncertainty](ranges.csv) · [Reproduce](REPLAY.md)
