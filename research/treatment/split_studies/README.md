# Which missing COPD tests could wait?

**We can put 68 readings on hold.** For 40 medicines, a repeated miss at one level means that measuring the other level can’t make that pair pass. **Keep all 11 planned follow-ups.** Each tests other levels. We found no new evidence of benefit for breathing or lung function.

![Of 930 plate readings needed for full coverage, 68 could be put on hold and 862 remain. This applies only if we keep the same drug levels.](../../../docs/split-studies.svg)

[Look up any of the 359 incomplete medicines](lookup.csv) · [Current follow-ups](../active_parent/README.md) · [Methods and checks](REPLAY.md)

## What does a repeated miss tell us?

A drug has to move gene activity far enough at **both** levels. We would put a pair aside only if at least two plates tested a level, every plate missed on both the original and ParticleGAN comparisons, and the combined result also missed on both. We keep the original levels and all their measurements. A different pair or a fresh study could give a different answer. [Missing results stay missing](../parent_levels/current.csv).

Lapatinib missed on both lung plates at 0.04 µM. A different lab supplied the lower level. The two plates disagreed there. Filling the gap gave us no reason to pursue that pair.

| Of the 359 incomplete medicines | Medicines |
| --- | ---: |
| Have a usable blood estimate and verified identity | 271 |
| Have any lung cell reading in range | 83 |
| At least one selected level missed repeatedly | 40 |
| Of those, miss repeated across two study projects | 5 |

28 need a second level and 12 need repeats at levels already tested. **28 × 2 + 12 = 68** readings that could wait. The same fixed comparisons still miss across the earlier blood range. Halving our lower blood estimate would leave only 15 of these decisions at the same higher level. The stricter check across projects leaves celecoxib, deferiprone, famciclovir, penciclovir and vandetanib.

## Could different plates change the answer?

At levels within the blood estimate, none of 53 medicines with enough plates had two positives to go with two misses at the same level. At higher levels that happened for 13 medicines. A new experiment could still disagree.

At all concentrations combined, 13 of 239 medicines with two initial misses could also give two positives at the same level in some ordering. We considered all orders of the existing observations. This is a warning about replacing an old experiment with a new one. One plate of cells cannot tell us how different people will respond.

[Replays by level and project](replay.csv) · [Other rules](costs.csv)

## Which model comparisons does that settle?

We checked each pair of 33 historical top tens, 528 comparisons. No additional pairs of model lists became guaranteed ties. Six of the 40 medicines appear in at least one top ten. These ties concern the gene and growth rules if we keep earlier misses fixed. They do not show that either model chose an effective treatment.

[All list comparisons](differences.csv.gz) · [Totals](methods.csv)

## Can another study supply the missing reading?

Of 58 relevant sample records across 15 medicines, 56 matched an existing well and concentration. The other two records were at levels already measured for lapatinib and vandetanib. We kept the old measurements separate and found no new level in that check. [Legacy audit](legacy.csv.gz)

**Two more pairs, neither convincing.** We matched the same lung cells and time across three platforms. For lapatinib, a second study supplied 0.01 µM twice. The two readings went in opposite directions. For raltitrexed, one Tahoe plate supplied 0.05 µM. This match relies on the PubChem structure to identify the chemical form. It drops out if we require both structure records to agree. The original 0.1 µM level missed and had a growth warning.

Requiring two plates per level added coverage for celecoxib and vandetanib too. Both already had readings at two levels, with only one plate at a lower level. Neither new combination held up. Different studies gave different answers often enough to make substitution risky. At exactly matched levels, sci-Plex agreed with the original direction test 29 times out of 39. Always guessing no directional match would have got 28 right.

[Four medicines](extra.csv) · [Compare studies](agreement.csv) · [Every split pair](split.csv.gz)
