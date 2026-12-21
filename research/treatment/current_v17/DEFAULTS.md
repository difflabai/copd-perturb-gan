# Does changing ParticleGAN’s settings help predict lung cells?

**We found a fix for part of the error. We still get a better prediction from measured samples.** The model produced too little variation. Restoring how the measurements vary together cut the error for new people from **1.6453 to 1.6365**. Choosing 64 measured examples gave **1.6348**. Lower is better. This check does not change which medicines we would study.

Giving everyone the same prediction, regardless of COPD, gave an even lower error here. The smaller second study had only two people per group.

## What improved and what got worse?

We kept the [same people and training splits](LABELS.md) and ran 24 more fits with [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0). We tested the default recipe at the same model size, training budget and number of predictions. It estimated the average difference between the groups a little better. Its description of the full range of samples got worse.

| How we predicted the people held out | Error in the group difference ↓ | Error for the full distribution ↓ |
| --- | ---: | ---: |
| Use the measurements in each group | 1.4312 | 1.6267 |
| Ignore the group labels | 1.3338 | 1.6164 |
| Previous v21 settings with [corrected labels](LABELS.md) | 1.4577 | 1.6433 |
| Only change how distances are weighted | 1.4216 | 1.6482 |
| Only remove added noise | 1.4470 | 1.6452 |
| **Default v21** with both changes | 1.3970 | 1.6453 |
| Also use the example’s starting points | 1.3942 | 1.6431 |

We measured the average distance from the true group difference and the energy score, which rewards both accuracy and realistic variation. Units are specific to this study. No change beat all nine comparison methods on both errors under the [decision rule](DEFAULT_PLAN.md). We used the last of 3,000 updates, regardless of earlier scores. [Learning curves](defaults/learning.csv) · [Each comparison](defaults/tests.csv)

## Is 64 too few?

For each group, give every method room for just 64 predictions. The selection rule adds one measured example at a time to best represent the training data. Random sampling uses the expected score over all draws. We kept each person’s total weight equal within a group. The two model settings use the same capacity.

| Approach | Error for the full distribution ↓ | GSE171541 separately ↓ |
| --- | ---: | ---: |
| All training measurements, no limit | 1.6267 | 2.5360 |
| 64 random measurements | 1.6534 | 2.5628 |
| 64 selected measurements | 1.6348 | 2.5425 |
| 64 generated points, previous v21 | 1.6433 | 2.6492 |
| 64 generated points, default v21 | 1.6453 | 2.6701 |
| Adjust their spread only | 1.6489 | 2.6121 |
| Adjust their average only | 1.6453 | 2.6339 |
| Adjust both | 1.6433 | 2.5766 |
| Adjust average and how measurements vary together | 1.6365 | 2.5662 |

The default captured **82.3%** of the measured spread on average. We estimated every adjustment from training samples alone. Matching their average forces a tie on the group difference. That cannot qualify as an improvement over the measurements. [8 to 64 examples](defaults/sizes.csv) · [Variation by group](defaults/spread.csv) · [Results for both settings](defaults/changed.csv) · [Which adjustments helped?](defaults/decisions.csv)

## How we checked

This is a retrospective comparison. We knew earlier results. We recorded the [settings plan](https://github.com/difflabai/copd-perturb-gan/commit/4f53aaea4c3e528475e3f157d08a1a69822c1ce4), checked a known difference of 2 (recovered 1.944–2.049) and zero (0.025–0.045), then [saved the models](https://github.com/difflabai/copd-perturb-gan/commit/837e5de762b286419b3120e87b157232fe510930) before scoring. We set the [equal-size rule](https://github.com/difflabai/copd-perturb-gan/commit/533d38a4786291319738bc6c8a6ac6d75a2e79b6) and later the [variation check](https://github.com/difflabai/copd-perturb-gan/commit/01864ae72de73f997094ae00319143686b177cf1) before running each follow-up. We report all of them. Seeds, repeated splits and generated rows add no people. None measures drug response.

[Known differences](defaults/controls.csv) · [After scaling](defaults/spread_controls.csv) · [Model checksums](defaults/lock.json) · [Study design](LABEL_PLAN.md)

<details>
<summary>Reproduce the results</summary>

In this directory, use Python 3.11 and [the pinned environment](../requirements-0.19.0.txt). These commands use only published files.

```bash
python -B -m unittest test_recipe_defaults
python -B recipe_lock.py --check lock
python -B recipe_score.py --check
python -B recipe_budget.py --check
python -B recipe_spread.py --check
```

For a full rerun, prepare `CACHE` and `PROCESSED` using [the release instructions](RELEASE.md). Keep all source material and individual data outside the checkout. Each synthetic fit is shared across projects.

```bash
set -e
CONTROL="$(mktemp -d)"
STATS="$(mktemp -d)"
for seed in 22 251; do
  for test in shift null; do
    for arm in v21-mixed geometry plain default example; do
      python -B recipe_fit.py "$CONTROL" "$arm" "$seed" "$test"
    done
    python -B recipe_spread.py --folder "$STATS" --control "$test" --seed "$seed"
  done
done
python -B recipe_lock.py --check controls "$CONTROL"
python -B recipe_spread.py --check --folder "$STATS"
for arm in geometry plain default example; do
  for fold in fold0 fold1 fold2; do
    for seed in 22 251; do
      python -B recipe_lock.py --check train "$CACHE" "$arm" "$fold" "$seed"
    done
  done
done
python -B recipe_lock.py --check lock
for script in recipe_score recipe_budget recipe_spread; do
  python -B "$script.py" "$CACHE" "$PROCESSED" --check
done
```

The size comparison uses expected **squared** error in the group difference so random draws and paired subsets can be checked exactly. The displayed root mean square in [the file](defaults/sizes.csv) differs from the mean distance in the first table. The energy score uses the same definition throughout. See the [size plan](BUDGET_PLAN.md) and [variation plan](SPREAD_PLAN.md).

</details>
