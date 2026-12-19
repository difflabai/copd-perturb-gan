# Did more training data help us choose a drug?

**No medicine moved up the list.** We recovered 1,509 measurements of compounds at specific amounts. That added just one new chemical family to training. In the COPD comparison the two final ParticleGAN runs got 55% and 56% right. A simple calculation got 56% too.

**The bigger gap is in the examples of success.** Among 53,084 COPD comparisons used to start the search, just three different compounds repeated the desired gene change at both amounts. All three had a cell growth warning. The corresponding count was two for bone, also with warnings, and zero for neural cells.

[See the chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [Plan](https://github.com/difflabai/copd-perturb-gan/blob/67b879b0f029a2cb11052549324abb1e8449786e/research/treatment/measurement_plan/MATCHING_PLAN.md) · [Predictions before scoring](https://github.com/difflabai/copd-perturb-gan/tree/368484da424649b2e2fa01cbc9eecaffc6dd257d/research/treatment/measurement_plan/matching) · [Reproduce](REPLAY.md#test-better-training-examples)

## What changed?

Previously we asked ParticleGAN to rank one reading at a time. It could learn to pick a higher amount of the same drug. Our real question was which of **two different medicines** had a stronger response when both were tested at the same two amounts.

We restored the other cell lines and amounts. We then asked the model to practice that exact comparison. Finally we started it with 24 ways of combining the measurements, each learned on a differently weighted set of training families. ParticleGAN proposed 24 more combinations. We selected one on separate families and checked it against simple alternatives. The inputs included measurements from other cell lines, our ParticleGAN disease profiles and three predictions from Google’s CellGemma. We kept the families of the medicines being compared out of training.

| How often did we pick the stronger repeat gene response? | COPD | Osteoporosis | Alzheimer’s |
|---|---:|---:|---:|
| Earlier ParticleGAN 0.19.0 search | 50.9% / 47.4% | 53.7% / 54.8% | 40% / 35% |
| Restore cell lines for the same amounts | 48.8% / 50.6% | 55.6% / 55.6% | 30% / 55% |
| Add all eligible amounts for this group | 47.3% / 46.5% | 54.3% / 53.7% | 50% / 45% |
| Practice comparisons between two compounds | 49.1% / 57.1% | 52.4% / 52.4% | 55% / 40% |
| Start with fitted combinations | **55.0% / 56.0%** | **53.7% / 52.9%** | **55% / 40%** |
| Fit one combination directly to pairs | 55.6% | 51.0% | 55% |
| Average the three CellGemma predictions | 55.9% | 53.5% | 65% |
| Regression using all 16 inputs | 52.3% | 55.0% | 60% |
| Medicine pairs in the test | 2,503 | 2,633 | 20 |
| Chemical families in the test | 101 | 112 | 6 |

Each pair of percentages shows seeds 22 and 251 in that order. A coin flip would average 50%. The comparison uses the [same medicine pairs](HEAD_TO_HEAD.md) as before. Even a correct prediction usually chooses between two failures. Of 5,156 comparisons, **27** had one drug pass the gene test. Every one involved pralatrexate in the osteoporosis study. All had growth warnings. The final two runs picked it 25 and 14 times. A simple average of the measured responses picked it 27 times.

**The training examples helped more than we could attribute to the generator.** The average of the fitted examples was already at 56.2% and 56.0% in COPD. The final searches differed from directly fitting one combination by −0.6 and +0.4 percentage points. The paired 95% ranges were −5.2 to +3.4 and −3.1 to +4.1. Turning off the three CellGemma weights after fitting brought the COPD runs down to 52.7% and 51.6%, while the bone results went up to 56.4% and 54.2%. This check measures reliance on particular inputs. It cannot tell us how a model trained without them would perform.

## Where did the data run out?

We counted a training family if it included a compound tested at both exact amounts on at least three of the cell lines shared by the medicine pair. More than one relative in a family still counts once. The middle column below gives the median across test pairs.

| Study | Training amounts before → after | Typical matching families before → after | Pairs with 30 or more matches before → after |
|---|---:|---:|---:|
| COPD | 1,503 → 2,469 | 4 → 101 | 695 → 1,979 |
| Osteoporosis | 912 → 1,365 | 6 → 18 | 357 → 886 |
| Alzheimer’s | 381 → 471 | 52 → 52 | 20 → 20 |

We recovered additional reference lines at 551 already used amounts. That alone took the medians to 5, 8 and 52. Considering only comparisons with at least 30 matching families, the final two COPD searches reached 57.0% and 57.7%, against 58.0% for the direct pair fit. More matches did not establish an advantage.

**How many positive examples did the model see?** We checked this after scoring. In the first training stage the order of the two responses agreed across repeats 57.3%, 60.8% and 57.1% of the time after weighting. Across the three selection stages, the number of distinct positive compounds was 3, 0 and 2 in COPD, 2, 1 and 1 in bone, and 0, 0 and 0 in neural cells. The stages used separate families. The thousands of comparisons reuse those compounds.

We also searched the entire development panel, including compounds without a matched opponent, at any two recorded amounts at least twofold apart through 10 µM. This deliberately broad count ignores whether those amounts could be reached in a person. It gives the model the benefit of every possible pair. Eight compounds in COPD, eight in bone and one in the neural study passed the first and remaining plate check somewhere. Requiring the aggregate and **each individual plate** to pass reduced those counts to five, five and zero. Every remaining positive pair had a growth warning. The same check using our generated profiles left six, four and zero, also all with warnings. A warning flags an alternative explanation for a gene response. A clear result on one growth screen cannot establish safety.

## Why keep testing?

We need examples that distinguish a useful change from reduced cell growth. A treatment lead would still need evidence on airway function, bone breakdown and formation, or preservation of neural function at an exposure people can tolerate. We found [other families to test](EXPANDED_PLAN.md) that were absent from all three ranking panels. We will first test the saved rankings on those compounds, then separately ask what they add as training data.

## How robust was this?

* The 24 new searches used ParticleGAN 0.19.0, Unified v21 with a linear output, and 1,200 updates. All finished. Five simpler searches included the original examples, their mean, uniform draws, matched Gaussian draws and an untrained network. No stage met the rule for a gain in both seeds. No search met the rule for changing models.
* In the two final COPD runs the 95% intervals were 48.9–61.3% and 50.5–61.7%. Against the 16-input regression the gains were 2.7 and 3.7 points, with ranges from −3.4 to +8.2 and −1.3 to +9.3. We required at least five points and positive lower limits against each simple baseline in both runs. Even the direction of the gain is uncertain. We resampled entire families 2,000 times with the same draws for all methods. These are retrospective comparisons on reused measurements.
* The original analysis used the highest qualifying amounts. Choosing amounts with the most shared lines instead gave 54.3% and 56.4% in COPD, 52.8% and 53.7% in bone and 70% and 60% in the very small neural test. Giving each pair of families equal weight on the primary amounts gave 53.9% and 56.0% for COPD and 53.0% and 52.1% for bone.
* Fitting regression with 25%, 50%, 75% and all training families gave 53.6%, 53.3%, 52.5% and 52.3% on COPD, 55.8%, 57.3%, 54.4% and 55.0% on bone, and 35%, 50%, 50% and 60% on neural cells. More of the same data gave no steady improvement across studies. We refit the three CellGemma predictors and standardization inside each sample.
* The first, second and final bone training stages lacked matches for 1, 1 and 3 of the 2,633 design positions. All 2,633 stayed in the test. Training covered every requested dose combination in the other two studies. Check [COPD](matching/copd/stages.csv), [bone](matching/osteo/stages.csv) and [neural](matching/alz/stages.csv).

[Primary results](matching/primary.csv) · [Paired differences](matching/changes.csv) · [All subsets](matching/scores.csv.gz) · [Decision checks](matching/decisions.csv) · [Training counts](matching/examples.csv) · [Training signals](matching/signals.csv) · [What each column means](REPLAY.md#test-better-training-examples)
