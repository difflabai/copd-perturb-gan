# How much can we trust one negative result?

**Set aside 75 fixed comparisons with repeat misses. That would save 130 readings.** We could save another 157 by accepting every previous miss, including single readings. We would keep those checks open if we wanted to know whether a signal could repeat in a fresh experiment.

[Find the 75](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=strict) · [See all 57 with single readings](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=single) · [Plan before the replay](https://github.com/difflabai/copd-perturb-gan/commit/667b40572531494bd78ee1fe595ff8e6d5464423) · [Methods](REPLAY.md#check-what-a-first-miss-can-hide)

## What is missing?

We matched each original drug and disease question to the lab readings at or below the earlier estimate of active drug in blood. The two sets with readings have different strengths.

| Earlier evidence | COPD | Osteoporosis | Alzheimer’s | Total |
|---|---:|---:|---:|---:|
| A repeat at one concentration, still missing data for a complete pair | 42 | 31 | 7 | 80 |
| Single plates only | 41 | 16 | 0 | 57 |
| No reading in range | 188 | 81 | 146 | 415 |
| Need a blood estimate | 85 | 39 | 28 | 152 |
| Check drug identity | 3 | 1 | 2 | 6 |
| **Original gaps** | **359** | **168** | **183** | **710** |

The 80 with a repeat include 57 needing a second concentration and 23 needing a repeat at another concentration. Among the separate 57 with single readings, 36 need a second concentration and 21 need repeats only. The original counts stay fixed so the [five later blood updates](EXPOSURE.md) can be tracked separately. [Each gap](../../../docs/comparisons/gap-types.csv)

## Could a first miss hide two positives?

We measured how often a different plate showed a gene change above the earlier threshold. We used **1,383 drug concentrations** with repeat plates across 229 distinct medicines. A drug can appear at multiple concentrations or in multiple studies. We hid the remaining plates after the original first reading in a fixed order. The order comes from a hash, so “next” means next in our check and carries no timing information.

Most first readings missed. We had at least two more plates after 535 of those misses. No first miss was followed by two positives on **the next two** plates. Choosing **any two** later plates found six exceptions.

| Study | Levels with an initial miss | Remaining plates combined passed | Initial misses with two further plates | Any two further plates passed |
|---|---:|---:|---:|---:|
| COPD | 707 | 3 | 316 | 0 |
| Osteoporosis | 621 | 1 | 173 | 0 |
| Alzheimer’s | 47 | 3 | 46 | 6 |
| **Total** | **1,375** | **7** | **535** | **6** |

These six levels represent five drugs. Giving each chemical family the same weight, 10.3% of eligible misses in the Alzheimer’s check had two positives somewhere among the remaining plates. Drugs with more plates get more chances. The corresponding ParticleGAN profile found five of the six levels. All six came from the project that produced the original miss. Just 66 of the 535 misses had at least two further plates from outside the first project. Those 66 include only one Alzheimer’s comparison.

After seeing the six, we checked the recorded cell labels. Two positive plates matched each other for four levels. Only **belinostat at 3.33 µM** also matched the first plate’s cell label. The two plates used the same position and material. The other concentration repeated in a different group. A growth screen also raised a warning. None of these comparisons supports a new treatment. [Earlier drug-free controls and growth checks](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/solvent_repeats/README.md) · [Every cell group check](../../../docs/comparisons/repeat-groups.csv)

As a stress test we set the concentration to 10 µM even where that exceeded the blood estimate. Fourteen of 541 first misses with at least two more plates had two later positives somewhere. That test overlaps the main sample. A change at this concentration may be out of reach in people. [All counts](../../../docs/comparisons/first-misses.csv) · [Every concentration and profile](../../../docs/comparisons/repeat-levels.csv)

## What does this tell us about a drug measured only once?

For the 57 gaps we could keep 78 readings at the original levels. For **all 78**, a drug from a different chemical family had a repeat at the same amount in the same cell line. Only 31 had a match with two follow-up plates, and just 21 had a match with two follow-ups outside the first project. Only **17 of 57** had a match with two follow-up plates at every retained concentration. These matches test the shortcut. None fills a missing plate for the original medicine.

Only one of the 78 cleared the threshold, [bupropion in lung cells](../individual_wells/README.md). Just one of six checks accounting for smoking history supported it. We have no repeat at that concentration. [Single readings and available comparators](../../../docs/comparisons/single-readings.csv)

## What could we save?

| Earlier readings we would require before setting a comparison aside | Comparisons set aside | Readings saved | Maximum remaining |
|---|---:|---:|---:|
| Repeat misses at every observed level | 55 | 110 | 1,840 |
| Repeat misses at a required level | 75 | 130 | 1,820 |
| Any miss at a required level | 136 | 287 | 1,663 |

These are alternatives for the **same 1,950** missing readings in the 552 comparisons with a usable estimate and identity. The 136 include all 80 comparisons with a repeated level and 56 with single readings. Keeping every miss means a failed reading stays failed under the original rule. A repeat miss requires both profiles to miss on all plates and on their combined result. New experiments or a new pair of concentrations could give different answers. These are counts of technical readings, without controls, biological donors or tests of benefit and harm. [Exact arithmetic](REUSE.md)
