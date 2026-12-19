# Will the same lung signal show up in another study?

**The result changed across studies.** Keep the existing treatment decisions. No new drug qualified for a test on the strength of this model.

We used alveolar type 2 cells from 12 people in GSE173896, eight with COPD and four smoking controls. Four additional people with smoking exposure in GSE171541 made up the independent check. Each of the three models per seed saw the same four independent people. We counted them once.

## First we checked that the model could learn a known answer

We [updated to ParticleGAN 0.19.0](RELEASE.md). With a known difference of 2 between two sets of artificial observations, the new default recipe, Unified v21, recovered **2.06 and 2.01** when we trained a separate model for each group. With identical groups, the estimates fell to 0.10 and 0.13. Alternating groups through a shared model recovered just 0.27 and 0.20 of the intended 2. Only separate fits met the [control requirements](https://github.com/difflabai/copd-perturb-gan/blob/427549ce7ff299f68ec6ea2f74c1156e51148f9a/research/treatment/current_v17/UPGRADE_PLAN.md). [All control results](v21_controls.csv)

## Next we checked the fit to the training donors

A value near 100% means the model learned the size of the difference in the training data. Direction agreement is a cosine. A score of 1 means the same direction, 0 means perpendicular and −1 means opposite. Two training runs used different random seeds.

| Model | Size recovered | Agreement with training direction | Agreement between runs |
| --- | ---: | ---: | ---: |
| v17, alternating groups | 2.2% | 0.168 | 0.193 |
| v17, separate models | 98.5% | 0.984 | 0.970 |
| v21, separate models | 100.0% | 0.991 | 0.988 |

## Did the prediction hold up in other people?

**Donors held out of training**

| Source of the prediction | Error in the group difference ↓ | Error across cells ↓ | Direction agreement ↑ |
| --- | ---: | ---: | ---: |
| Training donors by group | 1.431 | 1.627 | 0.467 |
| Same distribution for both groups | 1.334 | 1.616 | — |
| v17, alternating groups | 1.333 | 1.682 | 0.086 |
| v17, separate models | 1.432 | 1.751 | 0.460 |
| v21, separate models | 1.416 | 1.677 | 0.480 |

**Independent samples from GSE171541**

| Source of the prediction | Error in the group difference ↓ | Error across cells ↓ | Direction agreement ↑ |
| --- | ---: | ---: | ---: |
| Training donors by group | 2.663 | 2.536 | −0.254 |
| Same distribution for both groups | 1.893 | 2.406 | — |
| v17, alternating groups | 1.899 | 2.606 | −0.224 |
| v17, separate models | 2.616 | 2.767 | −0.223 |
| v21, separate models | 2.690 | 2.681 | −0.277 |

A direct average of training cells also switched direction in the other study (−0.25). The independent sample is too small to tell whether the reversal came from who enrolled, how samples were measured or chance. For a drug decision, ask whether it improves airway function in another set of donors before relying on this signal.

The first error is the distance between predicted and observed differences in the eight fitted coordinates. The second is an energy score for the cell profiles. Smaller errors are better. The pooled baseline predicts zero difference, which has no direction. We gave donors equal weight within each group, weighted the groups equally, averaged the two training runs per split, then averaged the three splits.

We used the same 3,000 updates in each comparison. With separate networks each received 1,500 updates. Both needed the correct group label in the penalty. The shared network and separate networks have different numbers of parameters. We checked the earlier [v17 comparison](SEPARATE.md) against its archived scores. This is a retrospective study. We knew the earlier results, then [saved all six new predictions](https://github.com/difflabai/copd-perturb-gan/tree/32d2cb25aea470c41c0b25ea2061a91f6ad0ecb5/research/treatment/current_v17/v21) before calculating their scores. We required lower average error on both measures against each of four alternatives, wins in a majority of splits on each measure and no reversal in an independent study where available. The model fell short. We stopped before a new drug ranking with this reference.

[All splits](v21/scores.csv) · [Training checkpoints](v21/learning.csv) · [Direction by split](v21/agreement.csv) · [Which tests passed](v21/tests.csv) · [Scoring code](score_v21.py)

## Reproduce the result

From this directory, use the [environment and private cache instructions](RELEASE.md). The first two commands need only the published files. For the last two commands, prepare the `current_v17` splits as in the release check. To reproduce the same control scores, use the specified CPU environment.

```sh
python -B fit_v21.py --lock --check
python -B -m unittest test_upgrade
python -B control_v21.py "$CACHE/control" --check
python -B fit_v21.py --cache "$CACHE" --lock --check
python -B score_v21.py "$CACHE" "$PROCESSED" --check
```
