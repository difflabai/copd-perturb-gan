# What would help most in the COPD search?

**Earlier comparison.** See the [updated counts and blood studies](../clinical_levels/README.md) for the latest results.

**We resolved 13 more comparisons. All 13 fell short.** The main constraint is where the lab measurements were taken. Many tests used more drug than we expect to find in blood.

[Look up 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Every result and reason](current.csv) · [Which readings are missing?](opportunities.csv)

## What changed for two of the drugs?

**Belinostat** moved gene activity enough twice, but the growth check stopped it. In the separate cell panel, median growth was **73.8%** of untreated growth at the higher comparison, below 80%. The lung cell line alone reached 93.8%. The rule required both. We cannot infer growth in a person's airways from either number.

**Vandetanib** had two measurements, but at nearly the same level, 0.040 and 0.0412 µM. The lower one must be at most half the higher one. A different blood estimate admitted a pair for vandetanib and for fluvoxamine. Both then fell short on gene activity. We kept the original source order and both remain unresolved in the main result.

**What matters next.** Check a function people depend on, such as clearing mucus, in airway cells from donors with comparable smoking histories. In the [earlier check](../extended/README.md), none of the 11 single-level matches also passed the smoking-history comparison. Gene changes alone cannot show easier breathing.

## Why 372 medicines are still unresolved

| What we have | Medicines |
|---|---:|
| All gene tests above the blood estimate | 212 |
| One gene reading within range | 50 |
| Two readings too close together | 1 |
| A range of blood estimates without a reliable pair | 3 |
| No usable blood estimate | 106 |
| **Total** | **372** |

**We tried every possible blood level** for the 106 without a usable estimate. None could produce a passing pair with the measurements we have. This tells us where to spend time. Another blood reference alone cannot fix the problem for these medicines. A new gene measurement or a study closer to what happens in the body could change the answer.

For 263 of the 372, we have a specific estimate to use for planning. We checked every way one new level could change the comparison, even giving that new reading the best possible outcome. No single new reading would be enough to produce a passing pair.

We then looked for separate growth tests already in the archive. **41 medicines** have enough growth data for a plausible comparison if we can obtain the missing gene readings. Each needs two new gene readings. Select **Growth data for follow-up** in the [lookup](https://difflabai.github.io/copd-perturb-gan/#medicines) to see them. This filter shows which questions cost fewer measurements to answer. It does not predict a benefit.

**Can readings from other cells help?** We tried using other cells to estimate the missing gene readings. They missed the only two-level gene result among 148 medicines we could check. [See how we checked](../paired_cells/README.md)

## Where the 13 additional comparisons came from

| Source | New comparisons |
|---|---:|
| [Separating related chemical forms](identity.csv) | 4 |
| [Human exposure records for specific products](products.csv) | 7 |
| [Clinical reports for the same active ingredient](clinical.csv) | 2 |

For each drug, we took the highest tested level within the estimated free blood peak and the highest level no more than half as high. We kept the first reference when two disagreed. [All scenarios](ranges.csv) include the other estimates. We also repeated the calculation using the disease pattern from ParticleGAN 0.18.1. Every active scenario gave the same pass, miss or missing result. The models share the measured drug responses and do not create more independent evidence.

The cell studies cannot establish patient benefit, safety or drug levels in damaged airways. These are research comparisons. We did not change any model rank or fill in a missing score.

[Study rules](PROTOCOL.md) · [Audit trail and sources](REPLAY.md) · [Previous comparison](../extended/README.md) · [Earlier test of model predictions](../levels/README.md)
