# Can the model rank drugs tested on different plates?

**The lung result fell from about 55% to 50% when we separated the lab batches.** We also lost most of the training comparisons for two large groups. Dropping a similar amount of data at random often hurt too. We can’t tell how much of the loss came from shared lab conditions.

Every one of the 5,156 [medicine pairs](HEAD_TO_HEAD.md) involved different families from training. Yet for each drug at each amount, at least one RNA plate was shared with a training compound. A plate is a tray of lab samples. Drugs measured in different wells can still be affected by the same handling or equipment.

[Plan](https://github.com/difflabai/copd-perturb-gan/commit/00abaa0665c8d3c17d4e1a2bc17300a5606371ec) · [Predictions before scoring](https://github.com/difflabai/copd-perturb-gan/commit/0b699eea8ce7d1f90820a16164d41c614a6b25a4) · [Comparison chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Raw scores](batches/results.csv) · [Paired differences](batches/contrasts.csv)

## Same medicines, different training data

We split the questions into six groups per study. Before each refit we removed training records sharing any target or reference plate prefix with that group. We then predicted the stronger repeat gene response for the same pair at the same two amounts. A guess averages 50%. The two runs use seeds 22 and 251.

| Study and method | All training records | Shared batches removed |
|---|---:|---:|
| Lung · ParticleGAN | 54.1%, 55.5% | 49.6%, 50.3% |
| Lung · ParticleGAN with corrected examples | 53.7%, 56.4% | 49.1%, 50.2% |
| Lung · direct fit to pairs | 56.3% | 50.4% |
| Lung · average of three CellGemma predictions | 55.4% | 54.7% |
| Bone · ParticleGAN | 53.7%, 54.8% | 55.0%, 52.5% |
| Bone · ParticleGAN with corrected examples | 56.6%, 55.3% | 57.5%, 51.5% |
| Bone · direct fit to pairs | 55.6% | 51.6% |
| Bone · average of three CellGemma predictions | 48.9% | 50.0% |

Coverage was 2,503 of 2,503 lung pairs and 2,633 of 2,633 bone pairs. Only **9 of 20 neural pairs** had training examples at every stage after exclusion. [All 20 remain in the bounds](batches/bounds.csv). None of the searches met the [decision rule](batches/decisions.csv). Across all 5,156 pairs, the 27 with a sole repeat response still came from one compound with a growth warning.

## We found a mistake in how we taught the search

We score a drug at both amounts and use its **weaker total score**. Earlier starting examples combined the weaker value of each input. Those values can come from different amounts, giving a drug a score it never had. We corrected the examples by optimizing the actual decision. The original scores and [earlier examples](MATCHING.md) remain available.

On 5,000 artificial comparisons with a known answer, ParticleGAN 0.19.0 Unified v21 recovered **96.4% and 95.9%** of the orders, up from 92.9% and 92.2%. A direct fit to the corrected examples got 96.3%. With random answers the corrected searches got 50.2% and 49.9%. The [control](batches/control/results.csv) shows this pipeline can learn a rule when the inputs contain the answer. It doesn’t establish a consistent gain on actual drugs.

## Was it the missing data?

Two groups covered **2,096 of 2,503 lung pairs**. Excluding the overlapping batches kept just 1,047 or 1,559 of the 3,774 training records. The number of comparisons available to construct examples fell from 131,939 to [5,278 and 9,870](batches/copd/stages.csv).

We committed a [follow-up plan](https://github.com/difflabai/copd-perturb-gan/commit/7908ec69c5830f8892e36993b5208c0a7d19d0db) after seeing the drop. We used the original examples and randomly removed the same number of records at each concentration in each training fold. We repeated this three times, and then again keeping each compound’s pattern of amounts together. We [saved every prediction](https://github.com/difflabai/copd-perturb-gan/commit/cb31402d40d6a689c760a2c036762ba8e4d29e5b) before scoring.

| Lung training rule | Run 1 | Run 2 |
|---|---:|---:|
| Use everything | 54.1% | 55.5% |
| Remove shared batches | 49.6% | 50.3% |
| Remove an equal number at random | 50.2% | 49.5% |
| Remove at random keeping amounts together | 52.4% | 52.3% |

Keeping amounts together helped by 2.8 and 2.0 percentage points over the batch exclusions. The paired 95% intervals were −2.3 to +8.3 and −2.2 to +6.4 points. Both include zero. We cannot assign the drop to the plate, the loss of matching data or another difference in the compounds. The intervals resample chemical families with the draws and fits fixed. They do not include laboratory variation.

The useful next test would preserve both concentrations and the same cells on separate batches, with a direct functional readout. This analysis uses one archive and cannot tell us whether a medicine helps people.

[Coverage](batches/counts.csv) · [Random omissions](thinning/support.csv) · [All runs](thinning/results.csv) · [Paired changes](thinning/changes.csv) · [Decisions](thinning/decisions.csv) · [Replay](REPLAY.md#extra-families-and-batch-checks)
