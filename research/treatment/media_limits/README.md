# Could drug binding explain the missing COPD results?

**100 of 101 possible additional comparisons still miss the gene target.** Only midostaurin could meet both checks, and only under different assumptions in the two blood studies. It failed when we accounted for smoking history. We found no new reason to try a drug in people.

We compared what was added to the dish with the peak amount of free drug in blood. Some of the drug in the dish may have bound to proteins. We asked what would change if cells actually saw less drug. **These are hypothetical comparisons.** We kept all [529 reported decisions](../exposure_gaps/current.csv) unchanged.

## What would help with the 360 open comparisons?

| First problem to solve | Medicines |
|---|---:|
| Need more lab readings at any blood level | 146 |
| Have two readings but no blood measurement | 42 |
| Need lower lab readings even if we use total drug in blood | 68 |
| Some existing blood estimates already cover two readings | 3 |
| Allowing for binding could bring two readings into range | 101 |
| **Still open** | **360** |

We assume the drug is at least as available in the dish as it is in blood. That can be wrong. We also checked every possible cutoff without that assumption. Among the 101 comparisons in the last group, 82 have at least one possible pair with usable samples from two or more plates at both levels. These repeat samples do not add people.

[Find a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Results for every medicine](limits.csv) · [Methods and checks](REPLAY.md)

## Why midostaurin still falls short

A drug can bind to proteins in the dish, leaving less of it available to cells. If enough binds, two midostaurin readings could be low enough to compare against a blood estimate. **One binding assumption cannot explain both studies.** The two [blood studies](../bounds/clinical.csv) would need different, nonoverlapping ranges in our simple model. The actual amount of free drug in the experiment is unknown.

* Gene activity and cell growth looked favorable together at 0.00950 and 0.0412 µM. ParticleGAN gave the same answer. At the higher level only one of two individual gene profiles met the target. A measurement between the two levels missed it.
* After grouping people by smoking history, the result pointed the right way in just **one of six comparisons at each level**. These comparisons overlap. [Scores by level](../extended/signals.csv.gz) · [How we compared smoking histories](../extended/FOLLOWUP.md)
* In an [unrelated blood cancer experiment](https://doi.org/10.1158/2643-3230.BCD-20-0119), adding human plasma changed midostaurin’s apparent potency by over 100 times. That shows why the medium matters. It does not tell us the amount available to these lung cells.

Even with no blood limit, only **two** of the 360 could pass both checks at any choice of peak. The other, neratinib, requires a level over 29 times the measured total. Rechecking only blood concentrations is unlikely to be enough. A more informative result would be better mucus clearance without loss of airway function in cells from donors with similar smoking histories.

For protriptyline, ParticleGAN alone could put two measurements over the gene threshold. Growth is missing there. The original gene test fell short. [All cases where the methods could change the next question](review.csv)

## Can we predict what was free in the dish?

**We do not have a reliable substitute for measuring it.** In 35 comparisons for 13 medicines, the observed fraction was lower in the dish than in blood five times. The simple binding estimate missed by a typical factor of 1.76. Using other drugs tested in the same medium did slightly better at 1.62. Neither can establish the missing measurements for these experiments.

[Measured values and predictions](errors.csv) · [Model comparison](benchmark.csv) · [Analysis plan](PLAN.md) · [What to measure next](../exposure_gaps/README.md)
