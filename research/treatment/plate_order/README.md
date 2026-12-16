# Can the lab reliably rank two COPD medicines?

**Sometimes.** On the same plates, the order repeated 64% of the time. ParticleGAN matched the lab order about 57% of the time. Simply averaging results from other cells did just as well. We found no new lead for breathing or lung function.

![At the high level the first and later plates agreed 64% of the time. At lower levels they agreed 57%. Both ParticleGAN retries matched 57% of the high-level comparisons.](../../../docs/order.svg)

We paired medicines tested at the same level on the same lab plates. We asked which drug moved gene activity further in the direction we wanted. The first row shows how often the plates agreed with each other. The other rows show how often a model matched the lab. **A larger gene change can reflect harm.**

## What did the ten choices buy us?

We trained ParticleGAN to propose ways to combine 16 scores so we could rank two drugs tested side by side. We gave each method the same medicines and ten choices. A signal had to clear the [gene threshold](../individual_wells/cutoffs.csv) on the first plate and again on the other plates taken together. The lower test uses each drug’s highest repeated concentration in the lower panel. This is a check on the models. Drug levels can exceed the blood estimates.

| Repeat signals in ten picks | High level · 428 drugs | Lower levels · 260 drugs |
|---|---:|---:|
| ParticleGAN 1 | 1 | 0 |
| ParticleGAN 2 | 1 | 0 |
| Average of other cells | 1 | 0 |
| Regression | 1 | 0 |

At 10 µM, all four repeat signals came with low growth. Both new ParticleGAN lists picked crizotinib. The [comparison accounting for smoking history](../shared_tests/README.md) went against it. Both original attempts stopped at steps 10 and 121. These two lists came from **retries**, using the same examples in reverse order.

The two repeat signals at any lower level came from **mirdametinib** and **vorinostat**. The former had low growth. The latter’s gene change at 3.33 µM came at more than three times its estimated blood peak. Neither repeated a change at a lower level inside the estimate.

[All methods and counts](yield.csv) · [Drug results at the selected levels](selected.csv) · [Every measured lower level](levels.csv)

## Where is the comparison still weak?

* At 10 µM we matched **427 of 428** medicines with at least one partner. The two drugs had to come from different chemical families and share at least two plates. The 15,954 comparisons used 352 chemical families and 155 lab plates. A drug gets equal weight however many partners it has. These are repeat measurements of cells. They add no new people.
* The order repeated **64%** of the time, with a 95% interval of 60–67% when varying the weight of whole chemical families. At lower levels, we could match 256 medicines. Only 143 of the 427 medicines could be compared after both moved to different positions on the plate. The order repeated 65% of the time there. For the 39 with a matched partner at lower levels within the blood estimates and adequate growth nearby, agreement was 52% (37–66%).
* Removing the measured drug responses in other cell types dropped agreement from 56.5% and 56.9% to 46.2% and 51.7%. Replacing generated cell profiles with measured ones gave 56.7% and 57.0%. The other cells helped here. We do not see an advantage for generating extra cell profiles. Against either regression or the simple average of other cells, the paired uncertainty intervals for the two ParticleGAN runs included zero at 10 µM.
* We also tested 297 previously ranked compounds outside our product lists. The two new ParticleGAN lists each found zero repeat signals. There was no reliable gain in repeat hits across the comparisons.

## Are two drug levels backed by two growth tests?

Of 1,727 lower gene measurements with repeats, **522 for 124 medicines** were within our estimates of free drug in blood. 198 had adequate growth recorded nearby. Those matches used only **116** different drug and growth-level combinations.

As an extra check, we examined all pairs at least twofold apart. 39 medicines had a pair with two different nearby growth readings at or above the minimum. Requiring both growth levels to be within the blood estimate and at least twofold apart left 37. Requiring each growth test to be within a factor of 1.25 of its gene test left **7**. No pair backed by two different adequate growth readings also met the repeat gene target twice.

[Check the growth matches](shared_growth.csv) · [Counts](growth_counts.json) · [Model comparisons](orders.csv) · [How we tested it](REPLAY.md)

**What would help next?** Measuring repeat responses in other cells can help choose what to check. The question that would change the decision is whether airways with comparable smoking exposure clear mucus better while maintaining their protective barrier.

[Full medicine search](../../../README.md) · [What the original 33 rankings found](../shared_tests/README.md)
