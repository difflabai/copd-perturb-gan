# Did connecting the networks improve the choice of airway experiments?

**No demonstrated improvement.** We combined new information from eight human airway donors with [existing trained networks](../mechanisms/README.md), then scored the fixed lists against measured A549 responses. The primary ParticleGAN rule missed every 10 µM hit. Its second-ranked compound, BIIB021, was interesting for a **different** measurement at lower concentrations. It was already on the radar from earlier data. The simpler average retained it.

## Before looking at the drug changes

We used eight paired vehicle and IL-13 RNA differences, then set aside all seven annotated HSP90 compounds and their families. Four moved out of training. We kept the original 256 held drugs. This was a new target for pre-existing measurements. The [registered forecasts and rankings](https://github.com/difflabai/copd-perturb-gan/commit/176bab6) were committed before scoring that target or computing human drug responses. The 978-output regressions used 1,050 training parents. For preference selection 510 fitted provisional forecasts, 173 scored the 64 initial proposals, 187 screened new proposals and 180 selected finalists. No approval or geographic filter.

The generator used ParticleGAN 0.18.0 with ALZ Unified v17. Both primary seeds kept 20 examples. The 24-example sensitivity for the first seed failed on [two numerical backends](failure-particlegan-24-at-1200-22.json). We left it out. The stored single-precision matrix at update 19 failed Cholesky while rebuilding it in double precision succeeded. No change was made to the installed library. Of 32 planned lists, 31 ran. Across 24 distinct generated vectors the primary settings produced only **one unique set of ten on the screening families for each seed**. The [alternative settings](diversity.csv) yielded 15 and 21.

## What did ten slots buy?

There were 16 hits in 260 and no missing high-concentration measurements. A random ten would average 0.62. At 1–1.2 µM there were 157 measurements, 16 hits at that concentration and exactly **one** hit at both. The additional four compounds did not add a hit. The corresponding figures in the 256 were 16 high, 155 lower measurements and one hit at both.

| Method | 10 µM hits | Both | Rank of BIIB021 | Rank of luminespib |
|---|---:|---:|---:|---:|
| ParticleGAN main | 0 | 0 | 2 | 174 |
| ParticleGAN second seed | 0 | 0 | 246 | 98 |
| Mean of best 20 | 0 | 0 | 3 | 151 |
| Generated state removed | 0 | 0 | 3 | 154 |
| Measured state substituted | 0 | 0 | 2 | 152 |
| Alternative generator settings | 1 | 0 | 168 | 161 |
| Linked prediction with ParticleGAN | 1 | 0 | 257 | 133 |
| Linked prediction with measured state | 1 | 0 | 259 | 148 |
| Fingerprint | 1 | 0 | 240 | 72 |
| Neuronal assay networks | 1 | 1 | 180 | 101 |

The main rule had a margin of −1 versus the best declared alternative with either seed. The two-dose hit, [harmine](HARMINE.md), failed at the next step. Of the 16 high-concentration hits, six had a primary growth screen without warning and ten lacked coverage. The single hit at both concentrations lacked coverage. [All 31 lists and HSP90 ranks](yield.csv) · [Study counts](screen.csv) · [Measured hits](hits.csv)

## Does predicting a specific treatment help in human tissue?

The published human intervention was **geldanamycin**. For each donor, take the centered cosine across 971 shared landmarks between the drug response during IL-13 and the predicted or measured A549 response. The range below is a 95% percentile interval over the eight paired people. Per-person normalization gives equal weight to large and small tissue changes.

| Direction | Mean | Interval | Positive people |
|---|---:|---:|---:|
| Linked with ParticleGAN | −0.054 | −0.068 to −0.041 | 0/8 |
| Linked with measured state | −0.052 | −0.067 to −0.038 | 0/8 |
| Fingerprint | +0.022 | +0.001 to +0.041 | 6/8 |
| Measured geldanamycin in A549 | +0.062 | +0.036 to +0.083 | 7/8 |
| Measured luminespib and BIIB021 at high concentration | +0.093 | +0.066 to +0.121 | 8/8 |
| Same pair at lower concentration | +0.082 | +0.049 to +0.113 | 7/8 |

The linked forecast ranked near the 25th percentile of predictions for other drugs. The two measured HSP90 profiles together had eight positive signs at high concentration. The exact two-sided sign-flip tail area was 0.0078 and 0.0234 using the maximum absolute t statistic across 48 directions. But **51 of 465** pairs of non-HSP90 compounds with growth warnings matched better. The pair reached only the 89th percentile, below the required 95th. Removing the mean warning direction increased it to the 92nd percentile. On the raw projection scale it reached the 88th percentile. Neither the linked forecast nor the measured pair passed the [registered criteria](transfer_result.json).

[All contrasts](comparison.csv) · [Individual paired projections](paired.csv) · [Paired differences](gains.csv) · [Comparison sets and warning rates](specificity.csv) · [Separate lower concentration analysis](README.md)
