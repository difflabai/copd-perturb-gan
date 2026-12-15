# Could we check six more COPD medicines?

**Yes. None moved gene activity in the desired direction at both levels.** A second laboratory had measurements that our first source lacked. Four medicines went the right way at one level and two at neither. Each level had just one plate. These six remain open under the original checks.

![Esmolol, nevirapine and voriconazole went the right way at the higher level only. Zileuton did at the lower level only. Neither level did for methotrexate or ranolazine.](six.svg)

[Look up a drug](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Each result](results.csv) · [Methods and sources](REPLAY.md)

## Why keep this study separate?

We could match 113 of the 529 medicines by chemical identity. Of those, **35** had two concentrations within the blood estimate. The six above were missing a pair in our first screen. The other 29 already fell short. [Tahoe-100M](https://pubmed.ncbi.nlm.nih.gov/42753697/) and the first screen both used lung cancer cells at 24 hours. They measured gene activity differently. We compared the direction of change without assuming the same size of change means the same thing.

For each of the six we also lacked growth data near the chosen pair. The study did not measure breathing, mucus clearance or lung repair. [See the clinical comparisons](../clinical_overlap/README.md).

## Did any of the 35 deserve another look?

- **Seven** went the intended way at both levels. Six did so with the ParticleGAN pattern too. Four of the seven had enough growth in a separate experiment. None of the seven had a second plate at both levels.
- **Pentoxifylline** was the only one of the seven to keep the direction when we changed the scoring method and adjusted for differences between plates. It went the other way in all six comparisons that accounted for smoking, at both levels. We also lacked growth results at these levels.
- **Hydroxyurea** gave the opposite lesson. It looked stronger when we accounted for smoking but went the wrong way at both levels in the main comparison. We kept the original rule.

Repeats matter. Across the archive, **63 of 146** treatment and level combinations with more than one usable plate gave conflicting directions. [Every repeat](repeats.csv) · [Every plate](scores.csv)

## Could the models pick the right ones?

Only 30 of the 35 medicines had scores from every method. We [saved the ten picks for each method](picks.csv) before reading the gene responses. Seven of those 30 had the desired direction at both levels. Each method had the same 30 to choose from.

| How we chose ten | Moved the right way twice | Passed all follow-up checks |
|---|---:|---:|
| Three similar medicines | 4 | 0 |
| Original measurement at 10 µM | 4 | 0 |
| ParticleGAN | 3 | 0 |
| ParticleGAN repeat | 3 | 0 |
| CellGemma with drug features | 4 | 0 |
| CellGemma with measured cells | 3 | 0 |
| CellGemma with generated cells | 4 | 0 |

**ParticleGAN showed no advantage here.** The differences were too uncertain to rank the methods reliably. This exercise tests the existing preferences on the subset we could measure. Neither original ParticleGAN top ten had a complete pair here. Calling those missing outcomes failures would give a misleading score.

[All 34 methods](methods.csv) · [Results for each pick](scored.csv) · [Original model comparison](../repurpose/README.md) · [What is still missing](../common_levels/README.md)
