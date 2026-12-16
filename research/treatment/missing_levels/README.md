# Which missing tests could change the answer for COPD?

**27 medicines have growth data we could reuse.** We still need two gene readings for each, 54 in all before repeats. We moved 7 of the proposed pairs to lower levels. **No new medicine passed.**

[The 27 comparisons](comparisons.csv) · [What’s missing for all 361](gaps.csv) · [Find a medicine](https://difflabai.github.io/copd-perturb-gan/#needed) · [Reproduce](REPLAY.md)

**Tofacitinib has the most growth data at the proposed levels.** Two tests measured growth there. A different [lung study](../levels/README.md) saw the gene change we wanted in only two of four readings. We still lack the original test at those levels.

**Bupropion shows why a single reading can mislead.** One plate looked favorable. The signal only held in one of six checks that took smoking history into account. A lower reading alone would leave this unresolved. [Individual samples](../individual_wells/README.md)

We put [warfarin](../other_trials/README.md) aside because of a trial concern in a different lung disease. We also held [nitazoxanide](../growth_panels/README.md) because the parent drug wasn’t detected in the blood study. A high estimate for amiloride conflicts with a [human measurement](https://pmc.ncbi.nlm.nih.gov/articles/PMC7691917/). We flag it for review and keep it out of the proposed comparisons.

## Would one more reading help?

We asked what could change if every new reading turned out well. We kept the old measurements and used the same rule to select two levels. The higher level is the highest available within the estimated blood limit. The lower one is the highest at or below half the first.

| What the published gene data let us do | Medicines |
|---|---:|
| Need to verify the drug form first | 3 |
| Need a positive lower estimate for free drug in blood | 89 |
| Need two new readings even to form a pair | 216 |
| One would complete the pair but the existing reading missed | 52 |
| One could give a favorable gene result if the new reading passed | 0 |
| Different estimates force different pairs | 1 |
| **Still open** | **361** |

For 39 of those 52 misses, we could in principle change both levels. For 13, the higher reading is already at the top of the lab range. For ganaxolone the two blood estimates select different pairs. Even in the best case that needs three new readings if we allow the pair to change. A missing measurement stays missing. These calculations do not tell us that a drug failed in people.

## Could we have missed a better pair?

We tried every pair at least twofold apart, even ones that skip failed readings. We also went back to the underlying lab samples. Both summaries use the same experiment. They are not independent replications.

| Open cases with verified identities | Published profiles | Individual samples |
|---|---:|---:|
| Pairs we checked, including levels above the blood limit | 5,994 | 9,670 |
| Both levels met the gene target with the original reference and ParticleGAN | 66 | 56 |
| Also met the original growth check | 6 | 1 |
| Met the gene target twice within a recorded limit, even using the more favorable estimate | 0 | 0 |

288 of the 358 medicines in this check had a blood estimate or an upper bound. The rest have no verified estimate here. Even if we ignore blood levels, the six apparently favorable pairs in the published data come from just four drugs. None passed the check that accounted for smoking history. [Every medicine](windows.csv) · [Pairs that looked promising in at least one check](sensitivity.csv)

## How we chose the 27 comparisons

Of the 53 earlier plans without a growth warning nearby, 43 kept the original pair. Six changed because the individual samples contain other levels. Four more were too close to earlier readings. For nilotinib a different pair fits, but a failed reading sits between those levels. For palbociclib and selumetinib the new comparison moves lower, away from [growth warnings in a separate study](../growth_transfer/README.md). That does not resolve those warnings.

We looked for two growth measurements from the same screen at levels that would be selected with either version of the gene data. Both must fit the other blood estimates we have and still fit if we halve the lowest active estimate. We checked nearby growth warnings and set aside pairs that skip a failed gene reading. That last check took out papaverine. The resulting list is for planning measurements. It ranks neither clinical benefit nor safety.

Across the three projects, the [64 comparisons](cross_project.csv) cover 51 medicines. Eleven could use the same pair of levels in more than one project. **10 of those eleven** are in this study. Each cell type still needs its own measurements.

### Can we tell which model was better?

**No.** 4 of these 27 were in at least one of the 33 top tens. Riluzole was in ParticleGAN’s first ten. Its original pair no longer works when we use a lower blood estimate. The new plan uses lower levels. Neither CellGemma list based on gene profiles put any of these 27 in its first ten. A place in a list is a prediction. There are no measured outcomes for the new pairs. [What each model is missing](methods.csv)

[Earlier plans](planned.csv) · [All alternatives](options.csv) · [Reasons by medicine](same_pair.csv) · [Exact minimum counts](minimum.csv) · [Methods and limits](REPLAY.md)
