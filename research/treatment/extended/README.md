# What did the extra measurements change for COPD?

**We could check 27 more medicines. All 27 fell short on gene activity.** No medicine passed both checks. These results do not support a new treatment.

[Look up all 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Results with reasons](current.csv) · [How to reproduce this](REPLAY.md)

This is the earlier comparison. [See which missing results we later resolved.](../bounds/README.md)

## We removed a requirement that was getting in the way

Our original model needed a measurement at one fixed drug level (10 µM). Some experiments had tested lower levels only. We went back to the original archive and kept the same rules for drug identity, cells, timing and quality. That brought in **89 more listed medicines** without guessing any missing results.

| What we found in the 89 additions | Medicines |
|---|---:|
| Two levels in range, gene change fell short | 27 |
| Only one level in range | 6 |
| No level in range | 27 |
| No estimate of the free drug level in blood | 29 |

We use the highest tested level up to the estimated peak in blood, then the highest at most half that level. A drug needs to move gene activity far enough at both levels and keep cell growth at least 80% of untreated growth. We stop at the first failed check. Missing growth data cannot turn a failed gene check into a pass. A missing reading by itself leaves the question open.

## Why we set pyrimethamine aside

We ranked the 27 new comparisons by the weaker of the two measured changes. **Pyrimethamine came closest.** We set the gene target at 0.06204 before this search. At 0.769 µM the score was 0.06741. At 0.0855 µM it was 0.06097. Both growth readings cleared the screen. Each concentration had only one gene profile, and neither had the archive’s high-quality flag. We kept the cutoff fixed.

That small difference at the cutoff is only part of the story. With separate groups of people matched for smoking history, the signal pointed the right way in **two of six comparisons** at the higher level and **one of six** at the lower one. These groups overlap. The second estimate of the free peak in blood was also too low to cover the pair (0.0805 versus 0.996 µM).

Across 828 in-range readings, 11 met our gene and growth targets at one level. **None of those 11** also met the smoking-history check. The [separate lung cell study](../levels/README.md) adds four comparisons under different conditions. We keep them separate because the two studies often disagreed.

**Most useful missing evidence.** A repeat in airway cells from people with comparable smoking histories would have to show both preserved cell function and a change in mucus clearance. These measurements are from a lung cancer cell line. They cannot show easier breathing or lung repair.

## Where the gap remains

Across all 529 listed medicines, 202 have no reading in the estimated range and 47 lack a second reading far enough apart. 136 lack a usable peak in the two reference databases. Even if the blood estimate were known, **none of the 29 additions without one** has an existing pair that could pass the gene check. See [all possible blood ranges](windows.csv).

## Did the models change the answer?

We compared the same measured drug effects with the original disease pattern and a [ParticleGAN 0.18.1 reconstruction](../repurpose/contrasts.csv.gz). All 11 gene and growth matches at individual levels also cleared the same threshold with ParticleGAN. The smoking-history check still ruled them out. The reconstruction uses the same underlying study. It adds no independent donors.

The [earlier model comparison](../levels/README.md) tested whether ParticleGAN could combine other measurements, chemistry and CellGemma representations to recover hidden results. We left the 440 original ranks and model tests unchanged. The added medicines have no rank.

## Beyond listed products

We kept all **4,563 structures** with eligible measurements, including 391 with an approval history in the catalog but no product match and 3,643 other compounds. Among these two groups, 66 had two qualifying levels and an exposure estimate. All fell short on gene activity. A research compound is not evidence of availability. Dapivirine could have cleared both checks only at a much higher peak than the mean total plasma level reported for the [vaginal ring](https://www.ema.europa.eu/en/documents/outside-eu-product-information/dapivirine-vaginal-ring-25-mg-product-information_en.pdf#page=15). We did not treat a local product as a systemic exposure.

The [product matches](products.csv) use ingredient names and documented aliases in the US and Canada. They do not guarantee supply, approval for this use or delivery to the relevant tissue. A full chemical match links measurements across datasets. Different salts, routes and formulations may change exposure.

## Check the numbers

We [saved the plan and eligible records](https://github.com/difflabai/copd-perturb-gan/tree/1f121bf0efa41055cafc281e8992c9f41440d384/research/treatment/extended) before scoring the added profiles. We used 18,903 [profiles](signatures.csv.gz) at 16,585 distinct drug and concentration combinations in A549. We [set aside 2,100 records](excluded.csv.gz) without an unambiguous parent match. We reproduced 4,213 previously scored combinations, including research compounds. The later [cross-checks](FOLLOWUP.md) are exploratory.

- [Enrollment and exposure sources](enrolled.csv) · [Two levels and both estimates](results.csv) · [Counts](summary.json)
- [Individual scores](single.csv.gz) · [Scores at each level](concentrations.csv.gz) · [Other reference patterns](signals.csv.gz)
- [All 828 listed readings in range](in_range.csv) out of 3,088 measured combinations for listed medicines. We keep repeated records and shared growth measurements separate from biological sample counts.

## What did we find beyond the product lists?

BIIB021 still needs a repeat and a reliable estimate of how much free drug reaches the airway. [Review all 4 compounds](../other_exposures/README.md)
