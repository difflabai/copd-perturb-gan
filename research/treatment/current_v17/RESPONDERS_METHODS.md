# How we counted improvement and tested the predictions

[Patient results](RESPONDERS.md) · [Study plan and first screen](https://github.com/difflabai/copd-perturb-gan/commit/a36c27883f94755751402a54c00ce14ee7563b35) · [Arm and visit choices](https://github.com/difflabai/copd-perturb-gan/commit/510b3041d3222fc2d3f94b9ba922cb412a47d154) · [Training inputs](https://github.com/difflabai/copd-perturb-gan/commit/4a109b8b475f862ab495534967af7b7ce7243d11)

## Which trials count?

We screened 1,022 interventional studies with posted results in the [21 December 2026 ClinicalTrials.gov snapshot](responders/screen.json). The [search by headings](responder_screen.py) led to [43 records](responders/screen.csv). [Our decisions](responders/review.csv) left 19 usable trials. This search can miss studies using other wording or reporting results only in articles. We had seen related results and trial summaries before drawing up the plan. The test is retrospective.

Use the reduction in St George’s Respiratory Questionnaire total score (including SGRQ-C). Subtract placebo or comparator from treatment. The second measurement is the difference in the proportion improving by at least four points. This can have a different sign. We keep actual survey improvement separate from freedom from flare-ups. A 4-point change for one person and a difference of 5 people per 100 across groups are different quantities.

Each [pair](responders/pairs.csv) compares two arms of the same trial at one time. We give positive values to advantages for the first arm. Check [the two analysis populations](responders/readings.csv). Equal numbers do not guarantee the same people contributed. Adjusted arm means need not be simple averages of the responses. Studies use different rules for missing visits, different background treatments and different eligibility criteria.

The [additional counts](responders/counts.csv) include exact figures from a separate report for dupilumab. Predictions use the originally selected registry percentages at their published precision. The two comparisons per trial against the individual ingredients of the FLIGHT inhaler are descriptive. These share people with the placebo comparison and do not enter fitting or grading. The frequency and severity of flare-ups are separate outcomes. See [the trial details](RESPONDERS.md).

## What is directly observed?

* For [actual counts](responders/counts.csv), we use unadjusted differences per 100 and descriptive 95% Newcombe intervals with Wilson limits. Rounded rates stay rounded. We use the trial’s own adjusted analysis when interpreting efficacy. The descriptive intervals do not adjust for selection or multiple comparisons. The prediction table keeps one comparison per trial.
* [Other outcomes](responders/outcomes.csv) keep the original scales, sign and reported precision. Outcome and row numbers start at one. Group indices in the review start at zero. [People who did not finish](responders/flow.csv) and [people with a serious event](responders/events.csv) are distinct measures. The [comparison file](responders/comparison.csv) records the group mapping and uses the original denominators for each. A serious event during follow-up can be unrelated to the medicine. The totals cannot identify people who both benefited and had an event.
* **How much can the mean tell us by itself?** A change score lies between −100 and +100. For an average reduction m, a loose lower bound for the improving share is max(0, (m − 4) / 96). An upper bound is min(1, (m + 100) / 104). These are limits for arbitrary distributions with that mean on this range, allowing nonresponders to approach four. The normal model compares change against four and checks standard deviations 1 through 50 in one-point increments. The [limits](responder_models.py) show how little one or two numbers may determine. They ignore finite denominators, rounding, different analysis sets and adjustment. For a difference we subtract the opposite limits. Treat them as examples under shared populations and simple means.

## What did ParticleGAN see?

1. We held out one of 11 groups at a time, including every other contrast connected by a tested ingredient. Shared background drugs given equally to both arms do not connect trials. We gave each training group equal weight and each trial in it an equal share. All preprocessing used training data only. Changing the direction of comparison reverses the sign, so training includes both directions at half weight. These are still the same trials.
2. [ParticleGAN 0.19.1](RELEASE.md) learned pairs of differences, one in mean change and one in the fraction responding. The [same formulation as in the Alzheimer’s project](../formulation.active.json) uses unified_v17 with 64 particles and batches of 64. The training prior noise is 0.15 and draw noise is 0.25. We used the published wheel without local edits. [Settings and sampling](linked_fit.py). There are 66 fits across two seeds (22, 251) and three runs per seed in each split. The main run adds independent training noise with standard deviation 0.1 after standardization and rescales the result. A second uses unaltered pairs. A third breaks the association by resampling the second coordinate independently before adding noise. [All fits](responders/runs.csv) record each generator and learned prior together, dispersion, correlation and a digest of 4,096 draws after 750, 1,500 and 3,000 updates.
3. For the [main forecast](responder_fit.py), the only numeric input at test time is the held difference in mean change. Each draw contributes in proportion to exp(−2 × squared distance) on that standardized first coordinate. We predict in both directions, subtract the reversed prediction, divide by two and average the two seeds at 3,000 steps. The same sign convention applies to controls. A synthetic draw counts as **zero** new trials.
4. Controls include zero difference, a line through zero, nearby observations with the same weighting, a line through generated pairs, and a normal approximation. The distribution models have the additional information of both means. In every split the normal model chooses a common spread to minimize weighted absolute error in the training arms, with ties going to smaller spreads. All forecasts are limited to ±100. We never supply held-out proportions to the predictor.
5. [Errors](responders/errors.csv) average absolute misses within each held group, then over groups. Units are people per 100. Counts for direction, false alarms and misses are per trial. Five more people improving per 100 illustrates a decision. It has no special clinical status. We show tests inside and outside the training range. The signed error column is prediction minus observation. [Group resampling](responder_eval.py) draws 10,000 times with replacement and compares the primary fit with each control. Negative differences favor ParticleGAN. This is a rough stability check with fitted predictions fixed. Training sets overlap. It ignores within-trial uncertainty.
6. We require 10% less error than the best comparator, an interval entirely below zero for the difference, lower error at both seeds and after every [group omission](responders/omission.csv), better performance than broken pairs, and at least five groups. Predicting a missing response would still need independent validation. See the [trial predictions](responders/graded.csv) and [decision by subset](responders/evaluation.json). Only the full model comparison is the primary forecasting check.

## Does splitting the two groups help?

The first test gave the normal model both group averages. In a [follow-up planned after early results](https://github.com/difflabai/copd-perturb-gan/commit/3c0b569bda4518e65c8ba98481343cff27b50d4b), we gave [ParticleGAN](responder_arms.py) the same two inputs. We retrained on each group average paired with its own response rate, giving each side half a trial’s weight. We predict each percentage separately, limit it to 0–100 and subtract. Switching groups reverses the sign. The test contains the same trials.

The [follow-up comparison](RESPONDERS_ARMS_PLAN.md) adds three alternatives that use both averages directly. We fit a straight line, an increasing curve that can have flat sections, and a weighted average of nearby measured groups. The curve interpolates linearly with constant tails. We also compare to the earlier ParticleGAN forecast. We score the two percentages separately to see when their errors cancel. See [the follow-up scores](responders/arms/evaluation.json).

## Reading the score tables

A false alarm means a predicted advantage of at least five per 100 when the observed advantage was below five. A miss is the opposite. Direction in **errors.csv** scores each forecast against the observed sign. The direction field in **evaluation.json** counts agreement between the input difference and the observed sign. Ties receive no credit. A comparison using both averages can be listed alongside a model using the difference.

Inside the training range means the absolute difference does not exceed the largest in training, including reversed pairs. Inside the absolute range also excludes differences smaller in magnitude than the smallest training example. With the two averages, both must be within the training bounds. Sizes refer to the analysis sets for the average, including the 100-person check. The subsets reuse the fitted predictions. The best comparison in each subset is selected there and can change from row to row. None of these small sensitivity checks replaces the full comparison.

<!-- begin score tables -->

## Nineteen survey comparisons

### ParticleGAN given the difference alone

The strongest comparison is **Normal distribution**. The model’s average error minus this comparison is **0.44** per 100. The middle 95% of group resamples run from 0.18 to 0.72. ParticleGAN had a smaller average miss in 2 of 11 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 3.67 | 16/19 | 2 | 3 |
| ParticleGAN with broken pairs | 6.78 | 4/19 | 0 | 10 |
| ParticleGAN without added noise | 3.49 | 16/19 | 4 | 2 |
| Line through generated pairs | 3.33 | 16/19 | 2 | 3 |
| Line through zero | 3.33 | 16/19 | 2 | 3 |
| Nearby trial differences | 3.62 | 16/19 | 2 | 3 |
| Normal distribution | 3.22 | 16/19 | 2 | 3 |
| Predict no difference | 6.72 | 0/19 | 0 | 10 |

After 750, 1,500 and 3,000 updates the average misses were 3.62, 3.59, 3.67 per 100, respectively. At 3,000 updates the two seeds alone scored 3.74 and 3.59. See [all methods](responders/errors.csv), [trial forecasts](responders/graded.csv), [groups](responders/by_group.csv) and [omissions](responders/omission.csv).

Across the 22 final fits, the median standard deviation of the generated response was 1.00 on a scale with training standard deviation 1. Median correlation was 0.88 in generated pairs and 0.89 in training pairs. [Fit diagnostics](responders/runs.csv)

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| At least 100 per arm | 17 | 9 | 3.66 | Normal distribution | 3.28 |
| Counts reported | 5 | 4 | 3.64 | Normal distribution | 2.88 |
| Different or unknown sample sizes | 10 | 7 | 3.11 | Normal distribution | 2.72 |
| Matching sample sizes | 9 | 5 | 4.68 | Line through generated pairs | 3.48 |
| Inside absolute range | 17 | 10 | 3.43 | Normal distribution | 2.99 |
| Outside training range | 1 | 1 | 13.48 | Line through zero | 8.56 |
| Inside training range | 18 | 11 | 3.54 | Normal distribution | 3.14 |

### ParticleGAN given both group averages

The strongest comparison is **Line through measured arms**. The model’s average error minus this comparison is **0.65** per 100. The middle 95% of group resamples run from −0.35 to 1.73. ParticleGAN had a smaller average miss in 6 of 11 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 3.86 | 16/19 | 1 | 7 |
| ParticleGAN with broken pairs | 6.83 | 5/19 | 0 | 10 |
| ParticleGAN without added noise | 3.85 | 16/19 | 4 | 7 |
| Line through generated pairs | 3.31 | 16/19 | 2 | 4 |
| Nearby measured arms | 3.86 | 16/19 | 1 | 7 |
| Line through measured arms | 3.22 | 16/19 | 2 | 4 |
| Increasing curve through measured arms | 3.69 | 15/19 | 3 | 4 |
| Line through zero | 3.33 | 16/19 | 2 | 3 |
| Nearby trial differences | 3.62 | 16/19 | 2 | 3 |
| Normal distribution | 3.22 | 16/19 | 2 | 3 |
| Predict no difference | 6.72 | 0/19 | 0 | 10 |

After 750, 1,500 and 3,000 updates the average misses were 3.90, 3.90, 3.86 per 100, respectively. At 3,000 updates the two seeds alone scored 4.04 and 3.72. See [all methods](responders/arms/errors.csv), [trial forecasts](responders/arms/graded.csv), [groups](responders/arms/by_group.csv) and [omissions](responders/arms/omission.csv).

Across the 22 final fits, the median standard deviation of the generated response was 0.97 on a scale with training standard deviation 1. Median correlation was 0.67 in generated pairs and 0.67 in training pairs. [Fit diagnostics](responders/arms/runs.csv)

The [individual arm estimates](responders/arms/arms.csv) missed by 5.89 people per 100 on average. In 6 of 19 trials the subtraction missed by less than either arm alone, an indication of how often the two errors canceled in part.

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| Outside training range | 3 | 2 | 4.52 | Line through measured arms | 1.19 |
| Inside training range | 16 | 9 | 3.71 | Line through zero | 3.51 |

<!-- end score tables -->

## What happens with a different definition of improvement?

[Exploratory plan](https://github.com/difflabai/copd-perturb-gan/commit/dfaee0e5181344d2b5af1553565e67eb5d7c797a) · [Source and file hashes](responders/thresholds.json) · [Code](responder_thresholds.py) · [Results](responders/thresholds.csv)

The combined paper reports percentages to one decimal place. For each group we multiply the pooled percentage divided by 100 by 830, subtract the NOTUS count and divide by 468 or 471. At four points, the published BOREAS proportion must lie inside each reconstructed range when we vary its pooled rate by 0.05 percentage points. We check group size, survey, week and cutoff ordering. We do not turn the pooled percentages into exact counts. These checks cannot rule out different missing-data rules. This later analysis does not enter training or scoring.

## Can a combination of drugs leak into training?

A regression test exposed a potential error when a single combination joins two existing sets of drugs. The earlier version could lose a name in the combined label. [The corrected grouping](responder_data.py) collects all connected ingredients before updating any label. We tested indirect connections, changed the order of trials, and deliberately inserted overlap to check rejection. All actual groups and patient tables stayed identical. We repeated all 66 original fits after the change. The forecasts, baseline tables and run diagnostics matched byte for byte. This includes the digests of model parameters and draws at all three checkpoints. The additional 66 fits using both averages are a separate experiment. See [the regression tests](test_responders.py).

## Replay

Run from this directory in Python 3.11 with the [active dependencies](../requirements.txt) and [release setup](RELEASE.md). No network requests or training are needed to check the committed results.

```bash
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B responder_screen.py --check
python -B responder_data.py --check
python -B responder_check.py --check
python -B responder_fit.py --check
python -B responder_eval.py --check
python -B responder_arms.py --check
python -B responder_arm_eval.py --check
python -B responder_thresholds.py --check
python -B responder_tables.py --check
python -B -m unittest test_responders test_responder_arms
```

To repeat training, set `WHEEL` to the [0.19.1 wheel](https://pypi.org/project/particlegan/0.19.1/) and `MODELS` to a new scratch directory. Use the same environment for exact replay. The code verifies the installed release against the wheel and reloads every saved generator and prior before comparing the generated values.

```bash
python -B responder_fit.py "$MODELS" --wheel "$WHEEL" --index $(seq 0 65)
python -B responder_fit.py "$MODELS" --check
python -B responder_arms.py "$MODELS-arms" --wheel "$WHEEL" --index $(seq 0 65)
python -B responder_arms.py "$MODELS-arms" --check
```

For independent source checks, `DATA` is the archived API directory containing query.json, headings.json and the [listed files](responders/records.csv) under outcomes. The large source files remain outside the repository. `responder_screen.py "$DATA" --refresh` and `responder_fetch.py "$DATA" --download` can retrieve a matching snapshot from the [registry](https://clinicaltrials.gov/data-api/about-api) while that release is current. A later version needs a new screen. Set THRESHOLD_FILE to the original PDF named in [the source manifest](responders/thresholds.json). Install Poppler for pdftotext.

```bash
python -B responder_screen.py "$DATA" --check
python -B responder_fetch.py "$DATA" --check
python -B responder_data.py "$DATA" --check
python -B responder_people.py "$DATA" --check
python -B responder_check.py "$DATA" --check
python -B responder_thresholds.py "$THRESHOLD_FILE" --check
```
