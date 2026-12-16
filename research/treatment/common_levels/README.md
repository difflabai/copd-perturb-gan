# What can we compare next for COPD?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**41 medicines could get a fairer test at lower levels.** Growth has been measured there. What’s missing is the change in gene activity in lung cells. We need two new readings for each. None has passed both checks.

[What the results in people tell us](../clinical_overlap/README.md) · [Find a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [41 follow-ups with the exact missing levels](measurements.csv) · [All 529 decisions](current.csv) · [Methods and sources](REPLAY.md)

**Belinostat** shows why the choice of levels matters. At two matched levels it changed gene activity enough, but growth fell below our limit. We could find a better looking pair only by skipping four gene readings that missed the target. It was also less convincing when we compared people with similar smoking histories. [See the individual pairs](any_pair.csv) and [smoking comparison](../extended/FOLLOWUP.md).

The useful question is whether airway cells clear mucus better without losing function. These measurements came from lung cancer cells. They cannot tell us if a person will breathe more easily.

## Where would new data help?

We still lack a comparison for **363 of 529 medicines**. For 215, even the lowest drug level tested was higher than the blood estimates we found. For 146, the archive lacks two well-separated levels at any exposure. These groups overlap. [Every gap](review.csv) · [Blood studies](../clinical_levels/README.md)

| What we already have for COPD | Medicines |
|---|---:|
| Growth only at the proposed levels | 41 |
| Growth and one useful gene reading | 0 |
| More evidence needed to plan a comparison this way | 322 |
| **Still open** | **363** |

That leaves **82 new gene readings** for the 41 follow-ups, before repeats. Use the **Growth data for follow-up** filter in the lookup. These are gaps we can address. We do not know which drugs will work.

## Can we share the work across diseases?

**Yes.** We found **64 medicines** with 98 possible comparisons across the three projects. Two bone comparisons need one new reading each. The other 96 need two each. We checked every combination of the available levels. If we choose from five, all 96 can use existing growth data. 38 of this project’s 41 two-reading comparisons fit even the smallest set.

![Two levels cover 92 of 96 possible comparisons, five cover all 96. Five reach closer to the blood peak in 81 comparisons versus 36 with two.](coverage.svg)

| Levels to choose from | Possible comparisons | Higher test at least ¼ of the estimated peak |
|---:|---:|---:|
| 2 | 92 | 36 |
| 3 | 94 | 63 |
| 4 | 95 | 65 |
| 5 | 96 | 81 |
| 6 | 96 | 88 |
| 7 | 96 | 92 |

Closer to the peak describes coverage only. A peak may be brief and the drug level in tissue may differ. Of the 96, only 19 had a second blood estimate to check. With five choices, **riluzole** needs a lower pair for both COPD and Alzheimer’s and **melphalan** loses its COPD plan. That leaves 95. [Compare all choices](grid.csv).

For 25 medicines, several projects can use the same levels. Across all 98 comparisons that means **126 distinct drug and level combinations**. Each cell type still needs its own reading, **194 in total** before repeats. These are laboratory concentrations. They give no dose for a person.

## What can we already compare at identical levels?

Among the **96 medicines on all three lists**, just these seven have two matching levels within the lowest relevant blood estimates. This is a separate count from the 96 follow-ups above. Each cell type keeps its own gene target. We show the first check that fell short.

| Medicine | Same levels (µM) | COPD | Osteoporosis | Alzheimer’s |
|---|---:|---|---|---|
| Belinostat | 3.33 and 1.11 | Growth | Genes | Genes |
| Azacitidine | 1.11 and 0.37 | Genes | Genes | Genes |
| Olaparib | 1.11 and 0.37 | Genes | Genes | Genes |
| Pazopanib | 1.11 and 0.37 | Genes | Genes | Genes |
| Decitabine | 0.37 and 0.12 | Genes | Genes | Genes |
| Idelalisib | 0.37 and 0.12 | Genes | Genes | Genes |
| Vorinostat | 0.37 and 0.12 | Genes | Genes | Genes |

**No new pass.** All 21 results held when we used the ParticleGAN 0.18.1 version of the gene patterns. [Measurements and pairwise overlaps](shared.csv) · [Why we kept other cell types separate](../paired_cells/README.md) · [How ParticleGAN compared with simpler models](../levels/README.md)

We also looked for earlier or later readings and checked how much drug might actually be available to cells. Neither check supplied a reliable new comparison. [What we tried and what still needs measuring](REPLAY.md)
