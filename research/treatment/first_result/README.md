# Can we answer more questions with fewer tests for COPD?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**Yes, when the two levels are fixed in advance.** Both must change gene activity enough. If the first misses, the second cannot make that pair pass. A missing measurement by itself tells us nothing.

**51 of 51 incomplete comparisons** already missed the gene target at the higher level. Adding only a lower reading cannot rescue those pairs. All 51 still count as incomplete. A repeat or different levels could give another answer.

In two cases, papaverine and ketoprofen, we have a plan for two new levels. They would change the higher level too. Changing only the lower level would leave the initial miss in place.

[See the 51 partial results](partial.csv) · [Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [See the planned comparisons](stages.csv)

## What if we had stopped after one result?

We replayed 166 comparisons with both readings. **156 would have needed only one** if we had checked the lower level first. Checking the higher level first would have saved 153. We would have reached the same decision about each pair. The ParticleGAN disease pattern gave the same counts.

Every one of these 166 comparisons eventually fell short. This makes stopping early especially effective here. We cannot promise the same savings for a new set of drugs. We would still need both gene readings and growth results for any success.

14 of the 51 partial results have two blood estimates. In 10, the same higher reading missed across the range. For the other 4, the estimates change which levels we can use. The shortcut should not decide those cases without settling exposure first.

## Did a model pick the better level to test first?

91 pairs from 84 chemical families had predictions for **both** levels before the hidden results were compared. Each method could choose which reading to request first. We counted a saving only when the measured first reading missed the gene target.

| Which level first? | Second readings saved out of 91 |
|---|---:|
| Always lower | 83 |
| Always higher | 83 |
| ParticleGAN 0.18.1 | 85 |
| CellGemma drug, measured or generated profile | 82 each |
| Linear combination of predictions (ridge regression) | 86 |

ParticleGAN saved two extra readings. It saved three the simple rule missed and lost one the simple rule saved. The difference ranged from −2.2 to +6.7 per 100 pairs in the family resampling check. The repeat saved 85 too. Across all three projects, ParticleGAN and lower first each saved **151 of 162** second readings. Ridge regression saved 156. These counts describe different projects, with some medicines in more than one. No method supplied missing evidence.

[All methods and uncertainty](order.csv) · [Each decision](choices.csv) · [Historical pairs](pairs.csv)

## Where would new evidence help compare the models?

Of the 41 [possible follow-ups](../common_levels/README.md), **11** appeared in at least one of the 33 original top tens. All 11 need two new gene levels. The first ParticleGAN list includes lurasidone and riluzole. Its repeat includes cabozantinib. No drug appears on both lists. The alternate blood estimate changes the proposed levels for riluzole. It also leaves melphalan outside the wider set of 41.

To compare the first ParticleGAN list with chemical neighbors we can cancel one shared medicine. With the unknowns, ParticleGAN could finish anywhere from **8 fewer to 7 more** successes in ten selections. We cannot tell which list is better for the full lab check. [The original one-level question](../repurpose/README.md) has different results.

[All differences between lists](bounds.csv) · [Which drugs distinguish them](slots.csv) · [Rules and inputs saved before the replay](https://github.com/difflabai/copd-perturb-gan/commit/559bc0e18f144970cab0706daf324c9384d184c5) · [How to check this](REPLAY.md)
