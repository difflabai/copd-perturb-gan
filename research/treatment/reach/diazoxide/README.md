# Does diazoxide merit a COPD transport study?

**Deprioritize on current evidence.** The [two-level RNA result](../README.md) depends on which series supplied the observations and on the plasma reference. We lack evidence of improved mucus transport at an active concentration in human airways. The case came from measured RNA during the broader ParticleGAN and CellGemma study. Diazoxide was already in development data and cannot count as a new model discovery.

![RNA by study and dose, alongside counts of people with paired channel transcripts.](diazoxide.png)

[Study plan](PROTOCOL.md) · [Reproduction](REPLAY.md) · [Assay observations](record.csv) · [Human cells](evidence.csv) · [Question for investigators](share.md)

## What the apparent hit depends on

In A549 cancer cells at 24 hours, all six diazoxide signatures from REP.A023 crossed the COPD opposition cutoff of 0.05424. **None of five** from the interleaved REP.B023 series crossed. The series used different concentrations. This association cannot identify the cause. At 10 µM two sources gave opposite signs (+0.066 in REP.A023, −0.062 in CPC011). We preserved both records alongside the earlier concentration-level calculation.

| Nominal concentration | Series | Score | After subtracting the other drugs’ mean profile | Positive smoking-matched contrasts |
|---|---|---:|---:|---:|
| 1.11 µM | REP.A023 | 0.0872 | 0.0908 | 3/4 |
| 2.31 µM | REP.B023 | 0.0018 | 0.0069 | 1/4 |
| 3.33 µM | REP.A023 | 0.0582 | 0.0526 | 4/4 |

The two original selections (1.11 and 3.33) each combined three samples and neither carried the source high-quality flag. At the lower level the score for one [former-smoker comparison](../../hsp90/BACKGROUND.md) was −0.031. At the higher level six of 41 other compounds from the same series and dose scored at least as high. The adjusted score falls below the original threshold, a sensitivity check with no recalibration. In [primary PRISM](growth.csv), A549 growth at 2.5 µM was 79% of vehicle and the median over 556 lines was 104%. The former clears a 50% floor but misses 80%. The separate two-dose growth check was unavailable.

## What concentration reached people?

The [reference used in screening](https://www.nature.com/articles/s41467-023-40064-9) gave a total peak of 43.4 µM, or 4.34 µM at 90% binding. In a [single-dose crossover study, Table 2](https://link.springer.com/article/10.1186/s41120-017-0013-x) of 36 healthy adults, the two 100 mg formulations had geometric mean total peaks of 5,830 and 4,990 ng/mL. The [product information](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=b16c7832-2fd9-49af-b923-1dc0d91fd6e2) gives a molecular weight of 230.7 and binding above 90%. Taking 10% of each mean gives approximate upper estimates for free peaks of **2.53 and 2.16 µM**. These are scenario estimates, with no individual or airway concentrations measured here.

* 3.33 µM exceeds both estimates. Reapplying the selection rule with the higher limit gives 2.31 and 1.11 µM and fails. The lower limit gives 1.11 and 0.37 µM and passes, again within REP.A023. This change follows from the discrete [available levels](plasma.csv).
* In [mouse airway cells](https://pubmed.ncbi.nlm.nih.gov/23922448/), half-maximal membrane hyperpolarization was reported at 2.3 µM. The observation of faster ciliary movement was at 10 µM, roughly four times the estimated mean free peaks above. The electrical response alone cannot establish better clearance. Plasma and cell culture concentrations are different quantities.
* The [clinical safety information](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=b16c7832-2fd9-49af-b923-1dc0d91fd6e2) describes hyperglycemia and sodium and water retention, including the risk of heart failure in people with limited cardiac reserve. No dose or treatment recommendation follows.

## Is the proposed channel detectable in human ciliated cells?

The mouse study proposed Kir6.2 with SUR2B and possibly Kir6.1 with SUR2B. We looked for KCNJ11 or KCNJ8 together with ABCC9 in each donor’s ciliated cells. Finding both anywhere in a person's pooled cells is weaker evidence than finding them together in one cell. Gene counts cannot identify the SUR2B splice form or show a functional channel.

| People with COPD and ≥20 ciliated cells | Recorded smoking exposure | ABCC9 + KCNJ11 in donor | ABCC9 + KCNJ8 in donor | Either pair in same cell |
|---|---|---:|---:|---:|
| [GSE136831](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136831) | 10 yes, 1 no | 1/11 | 0/11 | 0/752 |
| [GSE171541](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171541) | 2 smokers, 1 nonsmoker | 0/3 | 0/3 | 0/468 |
| [Rustam airway series](https://doi.org/10.1164/rccm.202207-1384OC) | 5 unknown | 3/5 | 3/5 | 0/3,142 |

FOXJ1 and DNAI1 were detected in all eligible COPD donor aggregates. **The zero same-cell counts are inconclusive.** Holding each donor’s marginal detection counts fixed, random independent overlap predicts at most 0.028 paired cells in any one cohort for either pairing. The calculated probability of zero is 0.973–1.000. This is a check on sparsity, without a model of channel biology. With a five-cell minimum one of 15 people in GSE136831 had an ABCC9 and KCNJ8 same-cell observation. Control donors also had examples. See [all groups, both thresholds and ABCC8 alternatives](evidence.csv).

In GSE171541, ABCC9 and KCNJ8 appeared together in 29 of 561 COPD stromal cells across all three donors. The [depth-matched estimate](depth.csv) still supports both transcripts in the three stromal aggregates. In GSE136831 no paired pericyte comparison met the 20-cell minimum. At [five cells](depth_five.csv), both transcripts occurred in three of six paired pericyte aggregates and one ciliated aggregate. Matching the number of sampled molecules gave expected counts of 3.00 and 0.02 respectively. This is compatible with an alternative [vascular location](https://pubmed.ncbi.nlm.nih.gov/11751213/). Neither dataset tests a diazoxide response.

Our decision would change with credible human ciliated-cell target engagement and improved transport at a measured, tolerable local exposure, with epithelial integrity preserved. A new systemic drug trial is unsupported by these observations.
