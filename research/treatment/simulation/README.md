# COPD · Which existing medicines might ease breathing and prevent flare-ups?

Our machine learning models simulate gene activity in lung tissue from former smokers with and without COPD.

**170 of 529 medicines** had two usable lab readings. Imatinib and benzydamine ranked fifth and eighth at the higher concentration. Their average gaps narrowed at both levels. The first three medicines had wider gaps at the lower level.

[Explore every medicine in this test](https://difflabai.github.io/copd-perturb-gan/simulation.html#explore) · [Simulation code](levels.py) · [Reproduce the numbers](REPLAY.md)

## How the simulation works

We used drug responses in A549 lung cancer cells. We compared simulated lung tissue in COPD with tissue from former smokers without COPD. A response in a cancer cell line may not transfer to a damaged airway.

1. **Model the starting point.** ParticleGAN learned sets of gene activity patterns from human samples. Each model represents each group with 64 points. We ran both groups through six saved models, covering three training splits and two random seeds. These points describe patterns. They add no independent samples.
2. **Apply a measured direction.** We took the genes that rose or fell after exposing cells to a medicine for 24 hours. We moved every simulated starting point in that direction. A smaller average distance to the reference group counts as closer.
3. **Change one assumption.** The lab data give us a direction in cultured cells. We don’t know how much of it would transfer to human tissue. Our standard step is 10% of the gap between the two observed group averages. We also tried 5% and 20% at the same concentrations. The drugs and the measurements stayed fixed.

Imatinib and benzydamine ranked **5th and 8th** at the higher concentration. Both moved the simulation slightly closer at both levels. When we doubled the assumed change in gene activity the direction flipped. Neither drug was among our three original picks.

| Simulated step | Higher level | Lower level | Both |
|:--|--:|--:|--:|
| Half | 37 | 26 | 11 |
| Planned | 9 | 5 | 2 |
| Double | 0 | 0 | 0 |

Each count is out of 170 medicines. A change in the model’s assumed step is separate from a change in drug concentration. A larger step can move the points too far or sideways, even when a smaller one brings them closer. **A closer gene pattern cannot tell us whether breathing will improve or flare-ups will become less frequent.**

[Exact measurements and shifts](levels/paired.csv) · [Per-model calculations](levels/high/runs.csv.gz) · [Lower concentration](levels/low/runs.csv.gz)

## Checks

**ParticleGAN picked mycophenolic acid, sitagliptin and bortezomib.** We [published the choices](https://github.com/difflabai/copd-perturb-gan/tree/f8bca6617747a082b96d5683d1002bb2933e9c24/research/treatment/simulation/levels/high) using the higher concentration before checking the lower reading. None of the original three picks passed the external RNA check. The simple average scored 0 of 3. Across all 170 medicines, 1 met that RNA rule.

We compared the drug responses with two separate measurements of lung tissue in GSE47460, on platforms with 179 and 75 samples, treated as two checks within one study. We checked whether the same genes rose and fell in the drug response and the separate reference. Both levels had to score above 0.05 on a scale from −1 (opposite) to 1 (same direction). The two drug directions also had to agree with each other, with a score above zero. These comparisons used independent tissue samples. **We did not observe a patient responding to a medicine.**

Neither imatinib nor benzydamine met the independent RNA rule. For example, imatinib’s four direction scores across two concentrations and two lung datasets ranged from 0.032 to 0.044, below the 0.05 cutoff. Only pralatrexate met the RNA rule in the whole panel. It carried a cell growth warning.

**Did the simulated populations add anything?** The two signals also appeared when we replaced the simulated populations with the observed group averages. Imatinib moved closer at both concentrations in **4 of 6 models** and benzydamine in **2 of 6**. The simple average gave eight signals in total. Even moving in the opposite direction produced one signal, for a different drug.

For this extra check we went back to the saved runs and counted how often the *same* model moved closer at both levels. The six models share training samples. These counts show sensitivity to training choices. They do not give six independent confirmations. We kept the original three picks unchanged.

[Results for every medicine](levels/consistency.csv) · [Comparison totals](levels/controls.csv) · [How we counted](consistency.py)

We used the highest lab concentration no greater than an estimate of free drug in blood and another at most half as high. This screen excludes 359 medicines without two qualifying measurements. The estimate cannot establish a safe dose, duration or active level in the tissue. Listings in US or Canadian product records can miss drugs used elsewhere.

[Rules fixed before scoring](LEVEL_PLAN.md) · [All lists and scores](levels/methods.csv) · [External checks and uncertainty](levels/external.csv) · [All 529 eligibility decisions](levels/high/inventory.csv)

## Shortlist

**Before the two-concentration test, we tried predicting drug responses from chemical structure.** We trained a new model on 142 other compounds. We held out all 304 listed medicines and their chemical families. We used each predicted response to change the simulated profiles. The tissue models used whole lung from 151 former smokers in GSE76925.

We asked whether airway cells grew more in samples from both donors after four days. We checked the first screen separately from any repeat using newly purchased material. Growth alone cannot show better mucus clearance or easier breathing.

| First five picks | Predicted rank | Rank with measured RNA | First growth test |
|:--|--:|--:|:--|
| Tolterodine | 1 | 295 | No |
| Orphenadrine | 2 | 303 | No |
| Esmolol | 3 | 73 | No |
| Fluoxetine | 4 | 288 | No |
| Phenelzine | 5 | 284 | No |

Our original list scored **0 of 5**. A simple average found **0 of 5**. Both rules had the same test budget and picked 3 of the same medicines. We then repeated the simulation using gene responses measured in other cells. That replaced all five picks. ParticleGAN found **1 of 5** with those inputs. The average found **0 of 5**.

The chemical model predicted RNA less accurately than assigning every medicine the same average response. A constant response cannot rank medicines, but it exposed a weakness in our model. Two unrelated lists this short can easily have no picks in common. These were retrospective checks using existing data.

[Original forecast](https://github.com/difflabai/copd-perturb-gan/tree/d986b4237fafaab9241bec030b4b770cd368899a/research/treatment/simulation/predicted) · [Measured-input replay](https://github.com/difflabai/copd-perturb-gan/tree/ab1712756d3eb27f42c2f1dab939340d497f024e/research/treatment/simulation/measured) · [Prediction errors](comparison/response.csv) · [All 304 ranks and lab results](comparison/assay.csv)

## Misses

**Metolazone rose from 139th to 4th** when we replaced the predicted drug response with a measured one. With the same measured input, the simple average ranked it 6th. The original growth scores were 2.12 and 3.73, both above 1.96. Growth failed to increase on repurchase. The screen used 5 µM, roughly 470 times the estimated free blood peak of 0.0106 µM.

In the first simulation, even the top prediction, tolterodine, widened the gap with the comparison group. The lab check gave us another reason to stop. Five medicines passed in the whole panel. The original five picks missed them all.

The product labels flag [fluid retention with imatinib](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6e7ed4ef-24e3-4545-9a99-2e34c946e8e7) and [electrolyte disturbances with metolazone](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=efa8795e-2c89-4519-b49f-13146fb9ded1). These simulations cannot evaluate those harms.

[Full benchmark](comparison/methods.csv) · [Original test rules](PLAN.md) · [Scoring code](assays.py)

## Next test

None of the medicines met all the criteria we set for this simulation. The next question needs a measurement of cell function.

Keep the simple average. Require better recovery of a functional measurement such as mucus clearance in viable human airway cells from new donors. Check exposure in lung tissue separately. A clinical claim still needs evidence of easier breathing or fewer flare-ups alongside harms.

We reran **6 existing generators** for the first screen, trained on ParticleGAN 0.19.1. The new code selects Unified v17 on version 0.20.0 and recomputes every learned point. We used the existing whole-lung generators. The medicinal responses came from a different cell system. A response can resemble a tissue pattern because of cell composition or stress.

[Run the calculations](REPLAY.md) · [Earlier patient comparison](https://difflabai.github.io/copd-perturb-gan/flare-ups.html) · [Compare all three projects](https://difflabai.github.io/copd-perturb-gan/findings.html)
