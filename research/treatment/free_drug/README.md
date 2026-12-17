# Would better blood measurements change the lung cell search?

**Blood data alone didn’t uncover a new lead.** Of 85 drugs with uncertain blood levels, 44 still lack a pair of usable lab tests. The other 41 fell short wherever we could compare two levels. No test here measured lung repair, breathing or daily activity.

![85 drugs with uncertain blood levels. 44 lacked two levels. 41 had a possible pair. None passed both checks.](../../../docs/free-drug.svg)

[Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [What each drug needs](medicines.csv) · [Study reports](EVIDENCE.md) · [Reproduce the comparison](REPLAY.md)

## What would help?

Riluzole still needs two lower gene tests. Two labs provide growth data near the proposed levels. A result would help compare 90 pairs of lists. We would still need to check exposure in airways and whether cells from people with COPD can clear mucus better. [How we counted the comparisons](../what_changes/README.md)

**Ambrisentan illustrates why a new number isn’t enough.** At 1.2% free, one mean from three people with pulmonary arterial hypertension covered both lab levels. The other three study means fell short. If that one estimate were halved, no group would qualify. At 2.7% free, three means qualify. None of those pairs met the lung gene target.

**Suvorexant and riociguat also gained pairs** under the alternative fractions alone. None of the four suvorexant free peak estimates or the eight riociguat peaks with the original fraction supported a pair. Belinostat met the gene target twice under at least one estimate. Its growth warning remained.

## Could we use the readings we already have?

We need two gene tests at different drug levels. If the higher level is within reach in blood, the lower one must be at most half as high. A gene match also needs a separate check of how well cells grew. The amount of drug free to move through the body can be much lower than the total amount in blood.

We looked at the 85 medicines where our first estimate was uncertain or missing. For 30 we had at least an upper estimate. Even at that upper estimate, **16 had no usable level**. For the remaining 55 without an upper estimate, we allowed the entire range in the lab. That deliberately generous assumption lets us ask whether finding better blood data could help.

| Among the 85 with uncertain blood levels | Drugs |
|---|---:|
| No pair, even in the most generous scenario | 44 |
| A possible pair, still missing repeats | 12 |
| A possible pair with two plates at each level | 29 |

A possible pair means the two results exist for at least one value we tried. The blood level in a person could be lower. We used the individual wells for these counts. [Check each level and the averaged results](gaps.csv). The original unresolved outcomes stay open.

**At least 140 more readings** would be needed for two plates per level in this group alone. That adds to the [earlier minimum of 930](../equal_repeats/README.md) for drugs with a positive blood estimate. A plate can carry many readings. Repeating one does not add a donor.

## What if the binding estimate is wrong?

We could apply a second source of blood protein binding information to **247 of 529 medicines**. This overlaps the group above. We held total drug constant and tried the alternative estimates of the fraction free in blood. The available pairs changed for 34 drugs using the averaged gene profiles and 42 using individual wells.

| Drugs with two averaged gene tests within reach under at least one estimate | Count |
|---|---:|
| With earlier sources | 106 |
| Gained with the other estimates | 3 |
| Lost with the other estimates | 5 |
| With the other estimates | 104 |

Neither the measured scores nor the ParticleGAN scores gave us a drug that passed both checks under the other estimates. Some sources may reuse earlier measurements. [Compare estimates by medicine](drugs.csv) · [Check the sources](sources.csv)

We also rechecked 10 of the [25 proposals with growth data](../active_parent/README.md). 5 had a pair we had provisionally kept. All 5 still fit. We left the other proposals with their recorded evidence. [Check each plan](plans.csv) · [See each group](study_groups.csv)

These are comparisons of existing data. A peak in blood does not tell us how much drug reaches damaged airways, how long it stays there or what harms patients might experience.
