# Which ParticleGAN and formulation ran?

The current treatment fits in all three projects use [ParticleGAN 0.18.0](https://pypi.org/project/particlegan/0.18.0/) and the same [ALZ Unified v17 settings](formulation.json). We checked the latest published version on 12 December 2026. The release inside the settings file identifies the archived recipe, which we preserve byte for byte. The running package version is checked separately in [the training code](current_v17/v17.py) and against each saved model. The wheel SHA-256 is `78d6c4ae71745f9da769792e64e91bab45648ea361ac895608db2e5fe930d9b8`.

| Training group | Splits | Joint fits | Pairs of separate fits |
| --- | ---: | ---: | ---: |
| [Lung AT2](current_v17/README.md) | 3 | 6 | 6 |
| [Airway basal](basal/README.md) | 4 | 8 | 8 |
| [Ciliated airway](cilia/README.md) | 10 | 20 | 20 |
| [Osteoclast maturation](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) | 3 | 6 | 6 |
| [Cortical neurons](https://github.com/difflabai/alz-perturb-gan/pull/166) | 3 | 6 | 6 |

Across 23 splits we reproduced the final outputs from **46 joint fits and 46 pairs of separate fits**. The same two seeds were used per split. Each pair shares the 3,000 updates between its two models. Different fits, seeds and particles add no biological replication.

Run this check from the COPD treatment directory in the [pinned environment](requirements.txt). Set the three arguments to the roots of the treatment PR checkouts.

```sh
python -B verify_models.py "$LUNG" "$BONE" "$NEURON"
```

[The script](verify_models.py) checks the installed release, dependency pins, recipe digest, source agreement, training digests between fits, checkpoint structure and numerical replay. It uses no individual records. Rebuilding each split from the original donors is a separate check in each linked analysis. The six [earlier COPD generator archives](EVIDENCE.md#inputs) retain their original 0.16.2 training history. We used them for legacy comparisons only. They are excluded from the table. [Google CellGemma](generate.py) is a separate frozen model.
