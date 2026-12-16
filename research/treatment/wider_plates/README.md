# Did the wider search find a drug to pursue for COPD?

**We’d set BIIB021 aside.** At the two levels that first looked promising, only one of six plates met the gene target. At higher levels the gene change repeated, but cell growth fell and the smoking comparison disagreed.

Of 72 compounds we could check at two levels within the blood estimate, none met the gene target twice. Six of the 72 had too little data before. This search covers compounds outside our two product lists. We cannot assume they are sold today.

[Results by compound](drugs.csv.gz) · [Earlier leads, plate by plate](earlier.csv) · [How to verify this](REPLAY.md)

## What changed?

BIIB021 passed on **one of three** plates at 0.123457 µM and **zero of three** at 0.0411523 µM. The two averages missed too. One result per level in the [first report](../other_exposures/README.md) combined readings from several plates. Opening those up answered the repeat question without a new experiment.

At 3.33 and 1.11 µM all six plates passed. At the nearest growth test to the higher level, the lung cells showed only **24% of control**. The gene result also failed our comparison of people with similar smoking histories. We have no evidence that this would help clear mucus or preserve lung function.

## How much could we compare?

We looked for two lab concentrations that the estimated peak of free drug in blood could cover. We used the highest such level and the highest one no more than half as large. We counted each compound once per row.

| How far we got | Compounds |
|---|---:|
| Searched beyond the product lists | 4,034 |
| Had a blood estimate | 158 |
| Had a usable gene reading within that estimate | 94 |
| Had two suitably spaced readings | 72 |
| Had at least two separate plates at each level | 35 |
| Met the gene target on average at both levels with repeats | 0 |

Even when we accepted one plate per level, none met the gene target twice. [All blood comparisons](blood.csv) · [Counts including the earlier approval records](counts.csv)

Urapidil, nimesulide, guanethidine, tacrine, stavudine and romidepsin now have a pair. Each still lacks a repeat at one or both levels. Romidepsin also raised a growth warning. We had to change the pair for 14 more compounds when we recovered intervening levels.

A plate repeats a laboratory measurement. Several plates can come from the same cell line and tell us nothing about how responses vary between people. Even a positive result would need confirmation in airway tissue from people with comparable smoking histories, including improved mucus clearance without impaired cell function.

## Could a missing blood measurement hide a lead?

We tried every pair that **any** blood estimate could select. This tests the effect of missing information. It cannot tell us those levels are attainable.

| What would be possible | Compounds |
|---|---:|
| At least one pair with repeats | 1,509 |
| Gene target met on both averages, allowing single plates | 42 |
| Gene target met on both averages and every plate, with repeats | 4 |
| Also had cell growth at least 80% of control at both checks | 0 |

Four compounds had a repeat gene signal at some pair. **None agreed with the smoking check at both levels.** Torin1, WYE-125132 and BIIB021 had growth warnings. The fourth, BRD-K42918627, had no matched growth data. Its name suggests GSK-2126458, but the archive structure differs from [omipalisib](https://pubchem.ncbi.nlm.nih.gov/compound/25167777). We kept the [lab identity](labels.csv) separate.

[Pairs that met both averages](signals.csv) · [All possible pairs](windows.csv.gz) · [What the drug names tell us](labels.csv)

## Did the models find repeatable changes?

We had frozen rankings for 305 compounds with an earlier approval record. At 10 µM we could compare the first plate with the remaining plates together for **297**. This asks about a gene change at one high lab concentration. A change on this test can fail at lower concentrations or on individual plates.

Rociletinib and hexachlorophene cleared the first plate and the remaining plates together. Only rociletinib passed every plate. Both had growth warnings and both missed the smoking check. None of the 33 lists of ten included either. Eight other compounds lacked a repeat. Both ParticleGAN lists had complete results.

We found no reliable advantage for either ParticleGAN run. We checked all 33 lists of ten without replacing missing results. A small count leaves large uncertainty. [Every method](methods.csv) · [All choices and unknowns](historical.csv) · [Pairwise uncertainty](differences.csv)

[Original plan](PLAN.md) · [Main report](../../../README.md)
