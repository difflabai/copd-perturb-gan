# How we tested the extra comparisons

[Patient results](OUTSIDE.md) · [Plan and candidate list](https://github.com/difflabai/copd-perturb-gan/commit/6226cb3fc40109a5bed1a4ba82d0cd74ebf9359e) · [Arm and visit choices](https://github.com/difflabai/copd-perturb-gan/commit/20fbc0703f6ed04610b3df860db046f99bccf7a2) · [Saved predictions](https://github.com/difflabai/copd-perturb-gan/commit/b1864723967872e46dcab4f6dcd4b3e5520a6c73)

## What did we know when we made the predictions?

This is a retrospective check on published trials. We used the [ClinicalTrials.gov data API](https://clinicaltrials.gov/data-api/about-api) and [stored the search](outside/search.json) on 21 December 2026. [Eligibility rules](OUTSIDE_PLAN.md) preceded downloading the result tables for this comparison. We saw results during manual review and knew some findings from earlier work. The [study decisions](outside/review.csv), [input values](outside/predictors.csv) and [forecasts](outside/forecasts.csv) were recorded before joining the [outcomes](outside/observations.csv) and grading them. This makes the calculation auditable. It cannot establish prospective performance.

* We sought completed comparisons outside our original panels. [Candidates](outside/candidates.csv) are filtered by registry language, available results, indexing and treatment headings. We can miss eligible studies. Each row of the [decision file](outside/review.csv) records why we used or omitted a trial. We selected one contrast and a joint visit. Outcome, analysis and row indices count from one. Arm indices count from zero. A negative analysis index reverses the reported estimate and interval. The scaling factors orient both measures so that positive favors the first arm.
* The model sees only [the first measurement](outside/query.csv) from each comparison after training. [The earlier studies](linked/pairs.csv) provide training pairs. We excluded training drugs that also appear in the contrast, keeping shared background treatment separate. The scope column names the excluded training labels. A scope of `all` keeps all training studies. There are **21 trials, 19 treatment contrasts and 9 training sets**. [Serious events](outside/events.csv) use their own denominators. [Study flow](outside/flow.csv) follows the periods, assignments and labels reported by each trial.
* Reversing the comparison cannot change the patient result. We supplied both directions of each training pair with equal weight per treatment, centered and scaled within the training set, then used half the difference of the forward and reversed predictions. The [primary run](outside_fit.py) uses the unmodified [ParticleGAN 0.19.1 release](RELEASE.md) with the [Alzheimer’s settings](../formulation.active.json). We added independent normal variation of 0.1 training standard deviations to both columns of sampled pairs and divided by the square root of 1.01. See [what happens without this change](LINKED.md).
* The [54 fits](outside/runs.csv) cover three methods and two seeds (22 and 251) per training set. We drew 4,096 synthetic pairs at each of 750, 1,500 and 3,000 steps. We gave more weight to pairs with a nearby first value, proportional to exp(−2 × squared distance) on the training scale. We averaged the two forecasts at 3,000 steps. We repeated without extra variation and with independently sampled first and second values. All methods use the same exclusions. We checked generator and prior parameters and reproduced [the draws](outside/runs.csv) from saved parameters. These draws add no trials or patients.
* We fixed a reader that inferred integers for whole-number limits in an otherwise numeric column. Retraining reproduced every generator checksum, sampled pair checksum and forecast from the earlier run.

## How to read the scores

The [primary score](outside/errors.csv) is mean absolute error in **SGRQ points**, first averaged within each [treatment contrast](outside/by_group.csv), then across contrasts. We compare against no change, a straight line through zero, the same nearby-pair calculation on the original observations and a straight line fitted to generated pairs. Lower error wins. Each difference is ParticleGAN error minus the listed method’s error. A negative number favors ParticleGAN. Direction compares signs of trial differences. A zero on either side gives no credit. See [the full estimates](outside/graded.csv).

We resampled whole treatment contrasts with replacement 10,000 times. The 95% intervals describe variation over this set and ignore measurement error within trials. The methods share training data and some comparisons share ingredients. We also [removed each contrast in turn](outside/omission.csv). We required at least five contrasts, at least 10% less error than the strongest simple method, a paired interval below zero, an advantage with either seed and every omission, and worse performance when breaking the training pairs. We show the subset inside the training range and, where possible, the subset between the smallest and largest observed absolute inputs. An input inside the range does not guarantee comparable patients.

## Why 18 correct directions still left the question open

The sign of every main forecast matched the sign of the measured difference in forced expiratory volume in one second (FEV1). Airflow and the survey both favored the first treatment 16 times. Both favored the second twice. The other three went in opposite directions. Simply choosing the first treatment in our chosen order would also get 18 right. This shortcut depends on how we name the arms and fails if we reverse them.

We trained on 47 comparisons with placebo across 20 drugs, fewer after leaving ingredients out. A single input omits differences in symptoms at enrollment, smoking, withdrawal of maintenance drugs, device use, study duration and severity. Here we apply the relationship to some pairs of active treatments, which could have quite different effects despite a small difference in airflow. All 21 inputs fell inside the signed training range. Eighteen were between the smallest and largest nonzero magnitudes. NCT05310071 was absent from both sets.

| Method | Mean miss in survey points | Right direction out of 21 |
| --- | ---: | ---: |
| No difference | 1.971 | 0 |
| Break the pairing during training | 1.986 | 7 |
| **Primary ParticleGAN estimate** | **1.381** | **18** |
| Nearby measured comparisons | 1.342 | 18 |
| Straight line on measured comparisons | 1.333 | 18 |
| Straight line on primary generated pairs | 1.297 | 18 |
| ParticleGAN without added training variation | 1.280 | 18 |

At 3,000 steps the main run missed by **0.085 more** than a line through its generated pairs (paired 95% interval 0.010 to 0.158). At 750, 1,500 and 3,000 steps the line missed by 1.266, 1.285 and 1.297 points. The main run missed by 1.388, 1.384 and 1.381. Picking the best step after inspecting the answers would favor the earlier line.

**Follow-up after grading.** In the [extra comparisons](outside/extra_errors.csv), differences instead use the run without added variation as the reference. It beat the measured line by 0.053 (interval for its error minus the line’s −0.103 to −0.012) and the generated line by 0.017 (−0.047 to 0.008) at 3,000 steps. The latter margin is about 1.3%, well short of 10%. Both seeds gave about 1.28. It won on 10 of 19 treatment contrasts against the generated line and kept the lower average error after any single exclusion. Neither model predicted a four-point gap. The predictions without added variation reached at most 2.49 points, compared with 2.24 in the main run.

* Two of 14 direct comparisons changed delivery of the same ingredients. Among the other 12 trials (11 contrasts), mean errors were 1.519 for the main run, 1.495 for the measured line, 1.473 for the generated line and 1.454 without extra variation. The four estimates agreed with the outcome direction in 10 of 12.
* In the eight of those trials that used changes from baseline for both outcomes, the last two methods traded places (1.769 for the generated line and 1.790 without extra variation). Seven directions were right. This smaller comparison has eight distinct contrasts. The other checks, including subsets defined by the observed outcome, are descriptive.
* The [additional analysis](outside_lung.py) reuses the same two models excluding indacaterol and glycopyrronium per method. [Alternate endpoints](outside/other_endpoints.csv) and [forecasts](outside/other_forecasts.csv) keep ILLUMINATE and the LANTERN alternatives separate. The published estimates are manually sourced in the [report](OUTSIDE.md). No new patient enters the primary score. All [differences in event rates](outside/arm_events.csv) use first arm minus second, per 100 people, with Newcombe intervals using Wilson limits. These are crude risks over the stated periods, with no adjustment for different follow-up.

## Replay

Use Python 3.11 and the [release environment](RELEASE.md) from this directory. The following checks use the committed files without downloading study records.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B outside_search.py --check
python -B outside_fit.py --check
python -B outside_eval.py --check
python -B -m unittest test_outside
```

To retrain, set `WHEEL` to the release wheel and `MODELS` to a fresh scratch directory. This rebuilds and replays every fit before comparing the files.

```bash
python -B outside_fit.py "$MODELS" --wheel "$WHEEL" --index $(seq 0 53)
python -B outside_fit.py "$MODELS" --check
```

The raw API snapshot is separate. Use `DATA` for a local copy with query.json, headings.json and outcomes/ containing the [listed study files](outside/records.csv). The extraction checks reject changed records. Only when the registry still serves the pinned version, add `--refresh` to the first command and `--download` to the second to populate an empty cache. A new registry version needs a separate comparison. The committed tables preserve the selected measurements and permit offline scoring after a registry update.

```bash
python -B outside_search.py "$DATA" --check
python -B outside_fetch.py "$DATA" --check
python -B outside_design.py "$DATA" --check
python -B outside_join.py "$DATA" --check
python -B outside_patients.py "$DATA" --check
python -B outside_lung.py "$DATA" "$MODELS" --check
```
