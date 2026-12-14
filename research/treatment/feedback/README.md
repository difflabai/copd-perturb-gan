# Can a learned controller choose the next five experiments?

**Keep the first measurement as the benchmark.** The controller settings that worked in a game produced substantially more distinct choices here. That helped exploration. We found no reliable improvement in later cell results over simpler ways of choosing five compounds.

[Training on the same airway assay](within/README.md) did not improve on the initial measurement. The two game controllers missed all three growth hits. Regression found the same two related compounds even without the neural forecasts.

![Twenty-four proposals led to very different numbers of choices, with limited gains on the held study.](feedback.png)

[Design](PROTOCOL.md) · [Controller settings](ADDITION.md) · [Numerical reproduction](NUMERICS.md) · [Replay](REPLAY.md) · [Human exposure](../reach/README.md)

## What the networks actually did

ParticleGAN 0.18.0 generated disease-related cell profiles under the [ALZ Unified v17 formulation](../formulation.json). We used those profiles and measured cells as input to Google CellGemma E4B. Three trained neuronal assay networks, ChemBERTa, fingerprints and text features supplied complementary drug information. We [combined them](../mechanisms/forecast.py) to predict reversal of RNA differences. These are separate predictors with a learned decision rule. No joint backpropagation through Google’s model was required.

A second use of ParticleGAN is the idea borrowed from the game. **Generate the controller, then judge what it chooses.** We started each search with 64 sets of 16 continuous preferences. We kept 20 based on measured outcomes from two cell studies. The generator took 1,200 updates and proposed 24 settings. The first 14 preferences weight the RNA predictions, chemical neighbors and model disagreement. Number 15 weights the initial observation. Number 16 changes the score as similar compounds enter the list. We chose the winning proposal on separate families from the same two studies and applied it once to a third. A later hit earned +1, a warning −1. Approval status played no role.

All the outcomes were known from [earlier work](../mechanisms/FUNCTION.md). We kept the later measurements out of the target's search, excluded shared chemical families and committed the three sets of lists before scoring. This is retrospective. Each target served as a source in the other searches. The three assays have different endpoints.

## Results in five slots

Entries give **hits / warnings**. A dash indicates a numerical failure before any selection. A warning here means a poor marker, growth or supporting-cell result. No patient outcomes were measured.

| Method, first population | Airway growth | Bone markers | Neurons and glia |
|---|---:|---:|---:|
| Initial measurement alone | 2 / 0 | 2 / 1 | 1 / 1 |
| Fixed linked RNA model | 0 / 0 | 2 / 2 | 0 / 0 |
| Previous RNA-trained preferences | 1 / 0 | 2 / 1 | 0 / 0 |
| ParticleGAN, ALZ settings | 2 / 0 | — | 1 / 1 |
| ParticleGAN, controller settings | 0 / 0 | 2 / 2 | 0 / 0 |
| Average of best 20 | 2 / 0 | 0 / 3 | 1 / 1 |
| Fresh uniform proposals | 0 / 0 | 5 / 0 | 0 / 1 |
| Gaussian matching best 20 | 0 / 0 | 5 / 0 | 0 / 1 |
| Supervised ridge | 2 / 0 | 2 / 1 | 1 / 1 |

* **Airway.** Three of 64 parents passed at 5 µM. The primary and initial-measurement rankings recovered **the same two related drugs**, AG-1296 and tyrphostin AG 1295. Both hits disappear if this family is removed. A larger four-day growth signal need not mean better transport, barrier function or breathing. [Picks](picks.csv) · [All 22 lists](yield.csv) · [Family sensitivity](pairs.csv)
* **Bone.** Seventeen of 38 passed. Both primary fits failed. The game settings yielded two hits and two warnings, then four hits with no warnings. Both matched Gaussian lists got five, including three shared parents. The epigenetic study reported manufacturer-specific doses. **3 µM is a prediction input only**. A high marker per unit DNA can coexist with low metabolic signal. [Bone results](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/README.md)
* **Neurons and glia.** Two of 123 passed, with one more unresolved. Both the initial observation and the primary ranking recovered L-838417 (two of three later runs) and flagged BX-795. The second primary fit failed. Neither game list yielded a hit. The assay used rat cells under inflammatory stress. [Neural results](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/README.md)

## What the generator changed

The completed primary runs produced 24 distinct vectors each, yet only one paired selection of source compounds per search. A choice is the unordered top three in each source study. The game configuration produced 17–21 distinct paired selections in all six runs. Selection on the other studies picked bone lists with 2 and 4 hits versus means of 1.00 and 1.75 over the 24 proposals. In the airway and neural screens the winning game setting missed all hits, even though other proposals caught some. Increasing diversity alone did not align the reward across assays.

In an [independent numerical replay](STABILITY.md), four of the six five-compound lists changed membership. Changing import order reproduced two different controller trajectories for identical examples on the same CPU. See the [reproducer](NUMERICS.md). Neither the most favorable run nor a failed fit replaced a registered decision.

## Did the two perfect bone lists mean anything?

We repeated the **cheap controls only** on [1,024 new populations](ROBUSTNESS.md) for each study. The table shows mean hits in five under matched Gaussian proposals. These are seed sensitivities on identical experimental records.

| Inputs | Airway | Bone | Neurons and glia |
|---|---:|---:|---:|
| Full | 0.440 | 2.528 | 0.404 |
| Without generated profiles | 0.369 | 2.518 | 0.470 |
| Without any CellGemma inputs | 0.357 | 2.342 | 0.380 |
| Without neural predictors | 0.610 | 2.432 | 0.503 |
| Without the initial measurement | 0.145 | 1.864 | 0.105 |
| Shuffled source outcomes | 0.320 | 2.429 | 0.248 |
| Five random parents, expectation | 0.234 | 2.237 | 0.081 |

The full bone rule reached five hits **47/1,024** times. Scrambling the source outcomes within stage and family-size blocks reached five **74/1,024** times. The full method had the higher mean. The two original five-hit lists are a poor estimate of what a new search would deliver. Mean warnings fell from 0.925 to 0.808 with generated profiles. Of 120 fewer warnings across those paired runs, 97 were attributable to fewer selections of chidamide. In a [follow-up on the other 194 entries](extension/README.md), the bone warning reduction reversed. All three samplers lost hits and gained warnings on the 41 additional bone compounds.

[Airway resampling](stability/repeats.csv) · [Paired changes](stability/paired.csv) · [Actual ParticleGAN proposals](stability/archived.csv) · [Registered lists](https://github.com/difflabai/copd-perturb-gan/commit/57e2158) · [Standalone lists](https://github.com/difflabai/copd-perturb-gan/commit/06aa9d7)
