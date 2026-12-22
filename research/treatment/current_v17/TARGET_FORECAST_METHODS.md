# The four extra medicines exposed a prediction problem

[What happened to people](TARGET_FORECAST.md) · [Study design](TARGET_FORECAST_PLAN.md) · [All drug errors](target_forecast/per_drug.csv) · [New comparisons](target_forecast/added.csv)

**Airflow alone still competes.** The target model beat the nearby-trial estimate on 13 of 18 drugs but had a larger average miss. The four added drugs come from just two families.

## Which comparisons did we gain?

| Available input | Trials | Drugs |
| --- | ---: | ---: |
| Structure for CellGemma | 40 | 14 |
| Gene target in the tissue profile | 45 | 18 |
| Both inputs | 40 | 14 |
| Either input | 45 | 18 |
| All [paired results](linked/pairs.csv) | 47 | 20 |

The lung expression data let us use IL4R for dupilumab and target information for three drugs on the IL-33 pathway. We grouped ligand and receptor together. We lacked IL5RA for benralizumab and TSLP for tezepelumab in these profiles.

The [drug list](target_forecast/drugs.csv) distinguishes recorded, added and missing targets. Across the three projects either method could reach **99 of 102** comparisons, up from 78 using structures. We never combined clinical outcomes across diseases. We still needed a measured result from the same trial to make each forecast.

## Did the new information help?

We knew the treatment difference in one-second exhaled volume in mL. We predicted the difference in St George’s Respiratory Questionnaire points, with relief positive. A point on the group average differs from the percentage of people whose own score improved by four points.

We measured the absolute miss for each trial, averaged within each drug, then averaged over drugs. **Smaller is better.** Each row uses the same 45 target-covered comparisons, 18 medicines and 8 drug families.

| Final estimate | Mean error |
| --- | ---: |
| ParticleGAN with the target feature | 1.7976 |
| ParticleGAN with airflow alone | 1.8277 |
| ParticleGAN with the measured tissue feature | 2.1769 |
| ParticleGAN with compressed tissue | 2.5443 |
| ParticleGAN after shifting training features between drugs | 2.0611 |
| Actual trial data with the ParticleGAN tissue feature | 1.9291 |
| Straight line from airflow alone | 2.1140 |
| Average of trials with similar airflow results | 1.6386 |
| Predict no difference | 2.3794 |

On the **5 newly covered comparisons** the target model scored 3.3291, a straight clinical line 3.3222 and nearby studies 0.9722. On the **40 shared comparisons** its error was 1.3600 against 1.5887 for the CellGemma feature and 1.4263 for the same structure subset with the clinical input alone. Restricting the target evaluation to drugs without manual extensions gave 1.3114. [All controls and subsets](target_forecast/errors.csv)

**Decision.** The original model failed the [advancement checks](target_forecast/conditional.csv). It needed a 10% reduction in error against every primary control, an advantage for both starts, after every family omission, on new drugs and without manual extensions. It also had to finish the fits. The two individual errors were 1.7270 and 1.8710. [By start](target_forecast/by_seed.csv) · [Omit one family from scoring](target_forecast/omissions.csv)

For [astegolimab](LINKED.md) we predicted a 16.76-point survey difference and saw 5.60. The 570 mL difference in final values was from 8 versus 5 observations. Survey sizes were 42 versus 39, and the baseline airflow difference was 490 mL. The [published adjusted estimate](https://pubmed.ncbi.nlm.nih.gov/35339234/) was 40 mL (−10 to 90). These numbers answer different questions. We kept the raw contrast in the primary test.

## How the networks connect

1. [ParticleGAN 0.19.1](RELEASE.md) with the [Unified v17 settings](FORMULATION_CHECK.md) estimated RNA differences between tissue groups. We took the mean absolute difference at each drug’s available target genes. This single feature cannot tell us drug action, exposure or toxicity. Shared genes can give different drugs the same feature.
2. For each [held family](target_forecast/queries.csv), we trained another ParticleGAN on the remaining clinical pairs. We supplied the known treatment difference, that difference times the centered target feature, and the outcome. We kept shared targets and related drugs together, fitted all scales on training drugs, weighted drugs equally and reversed the signs of all three quantities together. Missing targets receive the clinical estimate and earn no target coverage.
3. We fitted a line through zero to 4,096 generated examples per checkpoint, with a unit penalty on the standardized target coefficient. The **first forecast** averages two final predictions (seeds 22 and 251). [Error across training](target_forecast/learning.csv) at 0, 750, 1,500 and 3,000 steps was 2.2858, 3.3441, 2.1476, 1.7976. Using half the training drugs gave 2.0316. We kept step 3,000 throughout.
4. Separately, [CellGemma](MOLECULE_FORECAST.md) supplied a structure-based feature from v17 tissue profiles. We fitted the same kind of line to observed trials with structures. Models use overlapping data. A second prediction provides no additional patients.

We completed 56 fits in the [original comparison](target_forecast/runs.csv) and 24 in the [refit](target_forecast/quality/runs.csv), including controls. No fit required a fallback for a constant training feature.

## What if we keep real trials in the last step?

We saw very little variation in at least one generated coordinate in **2 of 8** final target runs (standard deviation less than one tenth of the training value). We tried a [second calculation](TARGET_MIX_PLAN.md) after seeing the first results. The **revised forecast** gives real and simulated training trials half the total weight each. Where both routes exist we average it with the CellGemma estimate. Where only one exists, that route stands alone. The two trials in the chart have only the target route.

| Final calculation for the target route, combined with CellGemma where available | Mean error over 18 drugs |
| --- | ---: |
| Simulated trials | 1.8693 |
| Half observed and half simulated | 1.9074 |
| Observed trials only | 1.8940 |
| Half and half with inputs limited to the training range | 1.4167 |
| Observed trials with the same limits | 1.4298 |

The mixed estimate changed error by 0.0134 compared with observed trials alone. The middle 95% of 20,000 whole-family resamples ran from −0.0371 to 0.0739. These are descriptive checks with few families. They do not account for refitting or trying multiple methods. Only the astegolimab comparison changed the score when we limited the inputs. The apparent gain over the unbounded mix disappeared when we left out this family. Applying the same limits to a direct calculation brought it close to the limited model.

[Spread](target_forecast/mix/spread.csv) · [Full comparison](target_forecast/mix/errors.csv) · [Paired differences](target_forecast/mix/paired.csv) · [What changed under limits](target_forecast/mix/bounds.csv) · [Checks](target_forecast/mix/conditional.csv)

## What changed after excluding studies and retraining?

The [size rule](LINKED_REVIEW.md) removed five of 47 trials. It requires 30 or more per arm for both measures and a ratio of smaller to larger group size of at least 0.8 in each arm. Similar sizes cannot identify the people who gave both measurements. Of 42 retained comparisons, two still lacked a target.

We held the original family assignments fixed, removed the selected trials from training and testing, and used the original final calculation. This [separate check](TARGET_QUALITY.md) uses the same 40 retained target comparisons for all rows, covering 16 drugs in 7 families.

| Estimate | Mean error |
| --- | ---: |
| Original model, rescored on these drugs | 1.1328 |
| Target model trained again | 1.3115 |
| Straight clinical line trained again | 1.1301 |
| Similar trials | 1.2044 |
| Observed trials with the ParticleGAN feature | 1.1376 |
| Clinical ParticleGAN | 1.1690 |
| ParticleGAN with measured tissue | 1.1056 |

Dupilumab’s average miss fell from 1.83 to 0.88. For itepekimab and tozorakimab it increased by 1.58 and 1.35 respectively. On the four remaining new cases the model missed by 1.38 on average, compared with 0.54 for a line using only airflow.

The two individual target runs scored 1.1425 and 1.5400. After retraining, the average prediction changed the error by 0.1814 versus the straight clinical line (family resampling range −0.0742 to 0.6298). Each family omission removes only its scores. We did not change the decision rule or replace the primary result.

[Exclusions and group sizes](target_forecast/quality/eligibility.csv) · [Earlier and refitted estimates](target_forecast/quality/comparisons.csv) · [All errors](target_forecast/quality/errors.csv) · [Starts, omissions and resampling](target_forecast/quality/robustness.csv)

**Next test.** Pair changes from baseline over the same visit window before trying to generalize to another drug. Never substitute final airflow differences, rates of attacks or numbers of survey responders for each other.

## Reproduce the comparison

We knew the published trial results. We separated fitting from scoring to catch leakage in the code. The following records document the order of work. They cannot make this an independent clinical validation.

* [Initial plan](https://github.com/difflabai/copd-perturb-gan/blob/6b789d230ce14b4f3864c6e55aaec40d4224247f/research/treatment/current_v17/TARGET_FORECAST_PLAN.md) · [Training inputs](https://github.com/difflabai/copd-perturb-gan/blob/fc1bbc405d523f1cf8638daeb93ce6b1c0c39e68/research/treatment/current_v17/target_forecast/inputs.json) · [Predictions saved before scoring](https://github.com/difflabai/copd-perturb-gan/blob/485659de782f61d763915340b8cea26641701789/research/treatment/current_v17/target_forecast/predictions.json) · [Original score](https://github.com/difflabai/copd-perturb-gan/blob/52eb258f68672e36300cb939cbd8dc5845e6ad80/research/treatment/current_v17/target_forecast/evaluation.json)
* [Mixing plan after the first results](https://github.com/difflabai/copd-perturb-gan/blob/ba3be1551635583cd5b2f6d3b5f89d7f7b7ff9f9/research/treatment/current_v17/TARGET_MIX_PLAN.md) · [Refit rules](https://github.com/difflabai/copd-perturb-gan/blob/d2d510b317666765f66734faaf40d1f34fc762c8/research/treatment/current_v17/TARGET_QUALITY.md) · [Refit predictions before scoring](https://github.com/difflabai/copd-perturb-gan/blob/2680d7f2d3c33b40c890b465aacfc5526a3c1f07/research/treatment/current_v17/target_forecast/quality/forecasts.json)

Use Python 3.11 with the [project packages](../requirements.txt). Run in this directory from a checkout of the repository. The [release check](active_release.py) verifies the wheel digest and the 280 installed Python files. Replay uses the saved weights and tissue features. It needs no patient records or new CellGemma inference.

```bash
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
tmpdir=$(mktemp -d)
python -m pip download --no-deps --only-binary=:all: -d "$tmpdir" particlegan==0.19.1
wheel="$tmpdir/particlegan-0.19.1-py3-none-any.whl"
python -B target_data.py --check
python -B target_predict.py --wheel "$wheel" --root target_forecast/models --check
python -B target_evaluate.py --check
python -B target_mix.py --wheel "$wheel" --root target_forecast/models --check
python -B target_limits.py --check
python -B target_quality.py prepare --check
python -B target_quality.py predict --wheel "$wheel" --root target_forecast/quality/models --check
python -B target_quality.py grade --check
python -B target_robustness.py --check
python -B -m unittest test_target_forecast test_target_mix test_target_quality test_target_robustness
```

To train again in new directories, keep the same environment and wheel. Replay from those directories with the same checks.

```bash
python -B target_fit.py --wheel "$wheel" --root "$tmpdir/first" --part 0 1
python -B target_predict.py --wheel "$wheel" --root "$tmpdir/first" --check
python -B target_mix.py --wheel "$wheel" --root "$tmpdir/first" --check
python -B target_quality.py fit --wheel "$wheel" --root "$tmpdir/refit" --part 0 1
python -B target_quality.py predict --wheel "$wheel" --root "$tmpdir/refit" --check
```

See [the profile check](FORMULATION_CHECK.md) to repeat the tissue and CellGemma inputs.
