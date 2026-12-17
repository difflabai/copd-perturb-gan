# Did the COPD gene signal repeat without a drug?

**No repeat in 159 drugs at levels within our blood estimates.** Bupropion and caffeine each stood out once. Both lack a second usable reading at that level. We found **no repeats in the corresponding drug-free samples** at these levels. Four other drugs stood out once in the matched tests. None did on a second plate at that level. We found no reason to change our search for a treatment that helps people breathe more easily.

![159 drugs with a matched comparison. 0 repeated at one or more levels, 0 at both selected levels and zero passed the growth check as well.](../../../docs/solvent-repeats.svg)

[Look up the 159 drugs](lookup.csv) · [First positives](single.csv) · [See both levels](selected.csv) · [Drug search](https://difflabai.github.io/copd-perturb-gan/#solvent-repeats)

## What stood out?

Bupropion at 0.041 µM and caffeine at 2.31 µM each scored above all 20 drug-free wells on their own plate. Neither has a second usable plate or a growth check there. The two single readings are outside the repeat comparison.

| Drug | Level in µM | Positive plates | Nearby growth result |
|---|---:|---:|---|
| Sitagliptin | 0.10 | 1 of 4 | Missing |
| Belinostat | 1.11 | 1 of 2 | Clear |
| Moxifloxacin | 1.11 | 1 of 2 | Missing |
| Vorinostat | 0.74 | 1 of 9 | Warning |

The two single readings cleared both our measured and ParticleGAN gene cutoffs. They are part of a search across 1,287 levels in range. The small number of controls and the many chances to find an unusual value make a first-place score insufficient by itself. [Bupropion also missed five of six smoking checks](../individual_wells/README.md). [Caffeine fell short across two levels](../equal_repeats/README.md).

## What changed when we matched the plates?

We checked whether two separate plates both showed the desired shift in genes in lung cancer cells. We matched the drug, concentration, cell label, time and well position. On those same plates we checked positions containing only the liquid used to carry the drugs. Each drug-free position had to be present on every plate in that comparison. Where there were more than two plates, we counted every pair.

* At levels within the [earlier blood estimate](../equal_repeats/README.md), we compared 159 medicines across 657 drug levels. There were 731 groups after splitting by cell label, compound ID and well position. We used 132 plates and 2,373 distinct solvent wells. Only **89** medicines could be checked at both selected levels in the same cell group. Unmatched comparisons remain open.
* The chart counts a drug once when **any** eligible pair is positive. The table below asks how often a **random pair** cleared our threshold. Each medicine gets equal weight across its available levels. Rates for the drug and solvent use the same plates. Neither measure represents a patient’s chance of benefit.
* The blood estimate concerns free drug, meaning the portion unbound to proteins. It cannot establish how much drug reaches an airway. Low growth near a gene reading is a warning. A clear reading cannot establish safety.

| Levels compared | Medicines | Repeated with drug | Repeated without drug |
|---|---:|---:|---:|
| Within blood estimate | 159 | 0% | 0% |
| 10 µM lab benchmark | 327 | 0.31% | 0% |

Removing any one drug or plate block still left a positive excess at 10 µM. At levels inside the blood estimate, neither the drug nor the matched solvent pairs repeated. Repeated zeros give a flat resampling interval. That cannot exclude rare positives in new data.

## What did ParticleGAN add?

We checked whether the ParticleGAN score also cleared its cutoff on both plates. Within the blood estimate the repeat rate went from 0% to 0% when we required agreement. No medicine passed both selected levels and the nearby growth check. We also kept the [earlier lists of ten](../repeat_pattern/README.md) fixed. Each ParticleGAN list lacked one matched drug at 10 µM. The possible difference from ranking by the first reading includes both a win and a loss. The same holds for the full gene pattern.

[Plan](PLAN.md) · [What we measured](within.csv) · [Uncertainty](intervals.csv) · [Compare the lists](rankings.csv) · [How to reproduce](REPLAY.md)
