# Can one network learn the lung difference?

**We fixed a training problem. The lung result still changed direction in other people.** A single ParticleGAN model can now learn how these two groups differ in the study it sees. In a second study, the average change went the other way even when we calculated it directly from the samples. We can’t use that direction to select a drug for testing.

We used alveolar type 2 cells from eight people with COPD and four smoking controls in [GSE173896](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896). We held out whole people on each of three splits. The second study, [GSE171541](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171541), contributed two people in each group with smoking exposure. We counted those four people once.

## What we changed

The previous shared model learned almost none of a known difference. The [ParticleGAN 0.19.0 guide](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/docs/api.md#gantrainer) points users who need group labels to the [component example](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/examples/pytorch_loop.py). We used those components in [our training loop](label_fit.py). We kept the ALZ network, training budget and both random seeds.

The same starting point in the model can be drawn for **both groups** in one batch. That happened to 10 of 36 and 11 of 41 distinct points in the first mixed batches. We now carry the group on each draw through generation, scoring and the penalty. We also changed how the two networks share a draw and how the starting points are updated. The comparison with the earlier trainer measures those changes together.

## Can it recover a difference we put in?

We asked it to recover a difference of **2** and then **0**. Both runs had to pass both tests. The earlier [default v21 shared model](UPGRADE.md) recovered only 0.27 and 0.20 on the first test.

| New training loop | Target 2, run 1 | Target 2, run 2 | Target 0, run 1 | Target 0, run 2 |
| --- | ---: | ---: | ---: | ---: |
| New v17, alternating | 2.030 | 1.994 | 0.075 | 0.045 |
| New v17, mixed | 1.984 | 1.915 | 0.052 | 0.028 |
| New v21, alternating | 2.160 | 2.107 | 0.105 | 0.108 |
| New v21, mixed | 1.992 | 1.977 | 0.060 | 0.022 |

All four combinations passed. Within the new loop, alternating groups also worked. Mixing both groups on each update improved the error in the known difference in both v21 runs. Only one v17 run improved. [Every control](labels/controls.csv) · [Change by recipe](labels/change.csv)

## Did it learn the real training data?

The size column is the model’s estimate of the group difference divided by the measured size. A perfect match gives 100%. Direction measures how well two changes line up. A value of 1 means the same direction, 0 means perpendicular and −1 means opposite.

| Model | Size learned | Direction vs training | Agreement between runs |
| --- | ---: | ---: | ---: |
| Original v17, alternating | 2.2% | 0.168 | 0.193 |
| Separate v17 models | 98.5% | 0.984 | 0.970 |
| Separate v21 models | 100.0% | 0.991 | 0.988 |
| New v17, alternating | 101.4% | 0.977 | 0.986 |
| New v17, mixed | 104.1% | 0.988 | 0.985 |
| New v21, alternating | 104.2% | 0.987 | 0.992 |
| New v21, mixed | 105.7% | 0.989 | 0.989 |

## What happened with new people?

The measured difference from the training donors had direction agreement **0.47** within the first study and **−0.25** in the second. The new default recipe with mixed groups gave **0.48** and **−0.25**. Assuming no difference gave the lowest average error across cells in both tests. Four people are too few to tell whether the apparent reversal reflects smoking history, severity, the sampling process or chance. We still need a reproducible link to how well the lungs work.

Smaller errors are better. The first error measures distance from the observed difference between group averages. The second uses the energy score to judge how well the whole predicted distribution matches the observations. Both give each group equal weight and each person equal weight within a group. A prediction of no difference has no direction. Compare errors within the same table.

**People left out of training**

| Prediction | Group error ↓ | Distribution error ↓ | Direction ↑ |
| --- | ---: | ---: | ---: |
| Measured group averages | 1.431 | 1.627 | 0.467 |
| Same prediction for both groups | 1.334 | 1.616 | — |
| Original v17, alternating | 1.333 | 1.682 | 0.086 |
| Separate v17 models | 1.432 | 1.751 | 0.460 |
| Separate v21 models | 1.416 | 1.677 | 0.480 |
| New v17, alternating | 1.356 | 1.630 | 0.519 |
| New v17, mixed | 1.452 | 1.646 | 0.482 |
| New v21, alternating | 1.420 | 1.647 | 0.496 |
| New v21, mixed | 1.458 | 1.643 | 0.484 |

**Samples from GSE171541**

| Prediction | Group error ↓ | Distribution error ↓ | Direction ↑ |
| --- | ---: | ---: | ---: |
| Measured group averages | 2.663 | 2.536 | −0.254 |
| Same prediction for both groups | 1.893 | 2.406 | — |
| Original v17, alternating | 1.899 | 2.606 | −0.224 |
| Separate v17 models | 2.616 | 2.767 | −0.223 |
| Separate v21 models | 2.690 | 2.681 | −0.277 |
| New v17, alternating | 2.761 | 2.609 | −0.335 |
| New v17, mixed | 2.685 | 2.638 | −0.230 |
| New v21, alternating | 2.737 | 2.614 | −0.280 |
| New v21, mixed | 2.719 | 2.649 | −0.248 |

We [set the decision rule](https://github.com/difflabai/copd-perturb-gan/blob/3555a696cb68c983469d7d78cbc29443ec9c3dc4/research/treatment/current_v17/LABEL_PLAN.md), [checked the controls](https://github.com/difflabai/copd-perturb-gan/tree/6eb8034818110c44469fde3d8400f88cf700b818/research/treatment/current_v17/labels) and [saved all 24 fits](https://github.com/difflabai/copd-perturb-gan/tree/fdd7cb5dfe17683eb661423337a7b4bebc2f4172/research/treatment/current_v17/labels) before scoring the new predictions. The earlier results were already known. Each new method had to improve both errors against all five alternatives on average and on at least two of three held-out splits. We also required lower mean errors in the second study where available. None passed. We used the 3,000-update result throughout. The seeds and splits are repeated checks on the same people.

[Training fit](labels/agreement.csv) · [Every score](labels/scores.csv) · [Earlier checkpoints](labels/learning.csv) · [All decisions](labels/tests.csv) · [Treatment report](../README.md)

[What changed with the release defaults?](DEFAULTS.md)

## Reproduce the check

Use Python 3.11 and the [pinned environment](../requirements-0.19.0.txt) in this directory. The first two commands need only the published files. For refitting use the [release instructions](RELEASE.md) to set `CACHE` and `PROCESSED` and prepare the same private donor splits. Choose a fresh folder outside the repository for `CONTROL`.

```sh
python -B label_lock.py --lock --check
python -B -m unittest test_labels test_upgrade
for arm in v17-alternating v17-mixed v21-alternating v21-mixed
do
  for seed in 22 251
  do
    python -B label_control.py "$CONTROL" --arm "$arm" --seed "$seed"
  done
done
python -B label_control.py "$CONTROL" --collect --check
for arm in v17-alternating v17-mixed v21-alternating v21-mixed
do
  for seed in 22 251
  do
    python -B label_lock.py --cache "$CACHE" --arm "$arm" --seed "$seed" --check
  done
done
python -B label_score.py "$CACHE" "$PROCESSED" --check
```
