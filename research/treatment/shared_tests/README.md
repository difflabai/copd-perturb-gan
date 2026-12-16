# Could we compare the models fairly for COPD?

**We found no consistent advantage for ParticleGAN.** Its first ten picks had no repeat gene changes. Its second ten had one, crizotinib. Cell growth was also low.

Only four of 428 medicines showed a repeat gene change in this test. All four had growth warnings. At two levels within the blood estimates, none of 85 medicines repeated the change at both.

![Among ten picks each, ParticleGAN found zero repeat signals and then one. A model using two other cell types found one. Both found crizotinib, which had a growth warning.](../../../docs/methods.svg)

## What could we check with existing data?

We gave every method the same medicines and ten places. A repeat means the gene change cleared the target on the first lab plate **and** on the rest of the plates taken together. Each plate is a technical repeat of the cell test.

| Question | Medicines we could check | Met the gene target |
|---|---:|---:|
| One high level, 10 µM | 428 | 4 |
| Also near 1 µM, with repeats at both | 229 | 0 |
| Two levels within the blood estimate, with repeats | 85 | 0 |
| Within the estimate, using averages even with only one plate | 160 | 1 |

Each row uses its own eligible medicines. We used the lower estimate of the free drug peak in blood for the last two rows. Three medicines had a different pair at the higher estimate. At 10 µM, 7 medicines cleared the first plate alone. Four cleared the repeat test and 0 cleared the target on every plate and on average.

All four repeat signals came from concentrations above our blood estimates. Afatinib, crizotinib, midostaurin and nilotinib each raised a growth warning. **None passed on every plate.** Each had a lower measurement near 1 µM and all four missed there. Only crizotinib appeared in any of the 33 new top tens.

When we counted the average alone, belinostat met the target at both levels within the blood estimate. Individual plates disagreed, and the growth warning remained.

Our disease pattern compares airway cells from eight people with severe COPD and a smoking history with eight healthy nonsmokers. Comparing people with more similar smoking histories gave no support for any of the four. [Smoking comparison](../repurpose/FOLLOWUP.md)

All four signals came from lung cancer cells. None held up in comparisons that accounted for smoking history. Even with a favorable result we would need to see mucus clearance improve in airway tissue from people with similar smoking histories, with preserved cell function. We have no evidence here of easier breathing or slower lung damage.

## Which gaps should we close first?

**Riluzole, selumetinib and sirolimus** are the [smallest set](subset.csv) that could tell us something about the same disagreements as all 27 [growth-covered pairs](../missing_levels/comparisons.csv). This is a way to compare lists. It gives no reason to take these drugs.

Imagine two lists each pick the same medicine. Whichever way it turns out, the difference between the lists stays the same. We counted only medicines chosen by one side.

| What two new gene levels per medicine could cover | Count |
|---|---:|
| Possible pairs with growth data | 27 |
| On a list where they could affect the difference | 4 |
| Smallest set reaching the same sides of those disagreements | 3 |
| Comparisons reached, out of 64 | 36 |
| Comparisons reached on **both** sides | 3 |
| Additional comparisons we could settle completely | 0 |

Riluzole would test a choice on the first ParticleGAN list. Selumetinib would test a choice made by chemical similarity. Even if both fell short, the difference could still be seven fewer to six more successes for ParticleGAN in ten picks.

Two ParticleGAN runs against 32 other methods give 64 comparisons, many with overlapping picks. We tried every subset of relevant medicines. We counted each side once when at least one missing result on that side could be checked. The smaller set does not cover every missing drug. Even if every planned pair gave a clear answer, the remaining gaps could still prevent a decision. [Every difference](bounds.csv) · [Missing drugs](information.csv) · [Alternatives](strategies.csv)

## Why the model counts changed

The earlier test counted a single gene result. Chemical similarity found four in ten and ParticleGAN found one in ten in each run. We went back to individual samples and required repeat plates in A549 lung cancer cells. That left 428 of the 440 original medicines. 9 lacked a second plate and 3 needed an identity check. The [original lists](original.csv) keep those results unknown. The chart uses fresh top tens from the [unchanged rankings](../repurpose/rankings.csv) among the medicines we could check. Neither analysis alters the [full lab decisions](../plasma_review/current.csv).

ParticleGAN 0.18.1 combined chemical features, our trained assay networks, Google’s CellGemma and measurements in other cells. Replacing generated cell profiles with measured ones left the number of repeats in each final ten unchanged. We report all 33 methods. These are retrospective results. The same drug and lab samples can appear across methods.

[Plan and selections before scoring](https://github.com/difflabai/copd-perturb-gan/commit/5873b9b90126df44738132a478e16b0ce74e3551) · [All model scores](methods.csv) · [Every repeat signal](signals.csv) · [Earlier chart](original.svg) · [How to verify](REPLAY.md)
