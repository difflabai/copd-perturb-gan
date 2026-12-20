# Can we predict two airway checks separately?

**Predicting each test separately cost us two complete passes.** The new ParticleGAN ranking found 12 in 20, versus 14 before. A random forest found 16. None of the 12 was on our medicine lists.

![In 20 picks the previous model got 14 passes, the starting rule 13, the new model 12 and the weakest test rule 15.](../../../docs/test-components.svg)

## What happened to the compounds?

The [human bronchial cell test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267) passed for 15 compounds. Twelve also passed the [rat thyroid cell test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402). Five missed both. Eleven of the 12 complete results also had two qualifying measurements in the first screen, up from nine on the earlier list. These tests concern a variant of the CFTR channel. We still need a functional response after smoking damage to tell us anything about COPD.

We checked 25 compounds that matched a phase 4 record or our earlier list. Three passed both follow-ups, quinestrol, vorinostat and semaxanib. Each lacked a second required first reading. None of the 25 made the model’s list. [Vorinostat also raised warnings in other tissues](THREE.md). Do not advance it based on this result.

## Which change mattered?

We kept the [same lab experiments, sample IDs, chemical families and groups](RECHECK.md). This is a retrospective comparison with known results. We made three changes in sequence.

1. **Count every compound during training.** The earlier fit used resolved tests. Now only a documented complete result earns credit, even when we lack a clear reading. We still report unclear tests separately. With the same 16 inputs this gave 14 passes, compared with 14 earlier.
2. **Predict each requirement as well as the complete result.** A drug can produce a large signal and fail a control. We tried five simple models using first measurements, related screens, chemical structure and the [existing networks](RECHECK_FIT_PLAN.md). ParticleGAN learned mixtures of 16 predictions, including the lowest predicted chance of passing an individual test. This gave 12 complete passes. What improved was the number with a clear first test too. That was an additional observation, outside the main decision.
3. **Change how ParticleGAN sees the examples.** We moved the origin to the mean example and used the largest absolute deviation as the scale. Proposal spread went from 0.066 to 0.072 against 0.091 for the examples. The average distance to the nearest example changed from 0.113 to 0.113. The 24 proposals produced 5.6 versus 5.9 distinct shortlists on average. Centering improved the training objective over the best starter in 2 of eight fits, compared with 5 before centering. It changed the held result from 12 to 13 passes. Neither this change nor the full model met the [rule for switching](COMPONENT_PLAN.md).

A random forest predicting a single combined result and one version of ParticleGAN using only those combined predictions each found 16 passes. The simpler alternative remains competitive.

## What was the comparison?

From **1,099 compounds**, 96 passed the follow-ups, 1,002 failed and one had an unclear result. These numbers describe follow-ups alone. Each rule chose five per group without using outcomes from the held families. A random list would contain 1.75 passes on average. The model got 9, 14 and 12 as we grew the training set from a quarter to half to all available families. The two seeds found 12 and 13 separately. With the largest family removed, the model found 12.

| Rule, 20 picks each | Pass | Unclear | Passing families | Picks shared with combined model | Gain for combined model, 95% range |
|---|---:|---:|---:|---:|---:|
| Earlier model | 14 | 0 | 12 | 11 | -6 to 4 |
| New labels, original inputs | 14 | 0 | 12 | 11 | -5 to 4 |
| First test, regression | 13 | 0 | 11 | 13 | -2 to 7 |
| Original random forest | 16 | 0 | 15 | 14 | -5 to 2 |
| Forest, one result | 16 | 0 | 15 | 14 | -5 to 2 |
| Forest, product of predictions | 15 | 0 | 15 | 11 | -5 to 3 |
| Forest, weakest test | 15 | 0 | 15 | 12 | -5 to 3 |
| Regression on 16 predictions | 12 | 0 | 11 | 17 | -2 to 5 |
| Best starting rule | 13 | 0 | 12 | 19 | -2 to 2 |
| **Combined model** | 12 | 0 | 11 | 20 | — |
| Centered inputs | 13 | 0 | 12 | 19 | -2 to 2 |
| Separate predictions only | 14 | 0 | 13 | 17 | -3 to 2 |
| Combined predictions only | 16 | 0 | 15 | 16 | -4 to 3 |
| Four full model predictions | 16 | 0 | 14 | 15 | -5 to 2 |
| Always use a new proposal | 11 | 0 | 10 | 17 | -2 to 4 |
| New random mixtures | 13 | 0 | 12 | 19 | -2 to 2 |
| Small changes to examples | 13 | 0 | 12 | 19 | -2 to 2 |
| Shuffled training answers | 5 | 0 | 5 | 3 | 4 to 13 |

A negative difference favors the comparison. Ranges use 10,000 paired resamples of chemical families within held groups, keeping scores fixed. They do not account for training variation or repeated exploration. The combined model found 2 fewer passes than the earlier model. The lower bound on that difference was -6. Shared unclear readings cancel when we calculate how far the choices could differ. In the least favorable resolution, the combined model trails by 2 passes. Agreement on clear comparisons between passing and failing compounds from different families was 79.5%.

<details><summary>Check the selections and reproduce the results</summary>

[Training plan](COMPONENT_PLAN.md) · [Predictions committed before grading](https://github.com/difflabai/copd-perturb-gan/blob/80a1facd691f559e8ad73cab0731cbddb03862fd/research/treatment/current_v17/components/lock.json) · [Compound results](components/chosen.csv.gz) · [Drug matches](components/registered.csv) · [Every ranking](components/orders.csv.gz) · [Generated weights](components/weights.csv.gz) · [Diagnostics](components/diagnostics.csv) · [Decision](components/decision.json)

Use the environment from [the original retests](RECHECK_REPLAY.md). The updated search uses [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21 with linear output, 64 starters, 24 retained examples and 24 proposals after 1,200 steps per seed. We ran 88 fits, with the original inputs, changes, deletions and negative control. Each supervised prediction used other groups for training. In the combined model the best starting rule stayed when a new proposal did not improve the training objective.

```sh
export PYTHONPATH=..:../trial_effects
python component_data.py --check
python component_fit.py --check
python component_eval.py --check
python component_chart.py --check
python -m unittest test_recheck test_component test_component_chart
```

Run from this directory with LUNG, BONE and NEURON set as in [the three-tissue study](THREE.md). For fresh training, pass --refit --check to the data and fit scripts. The conventional replay uses saved predictions and generated proposals.

</details>
