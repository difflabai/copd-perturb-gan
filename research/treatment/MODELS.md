# Which ParticleGAN and formulation ran?

**ParticleGAN 0.19.1 reproduced all 58 current donor and tissue fits.** We verified the same settings and the same inputs to CellGemma. The [current formulation](formulation.active.json) keeps all ALZ settings. See the [current checks](current_v17/RELEASE.md) and [the upstream fix](https://github.com/HyperGAN/ParticleGAN/pull/760). The [0.19.0 environment](requirements-0.19.0.txt) is for historical scripts only.

## Earlier model files

The original model files in all three projects used [ParticleGAN 0.19.0](https://pypi.org/project/particlegan/0.19.0/) and the same [ALZ Unified v17 settings](formulation.json). We checked the latest published version on 20 December 2026. The active file gives the current release and wheel. We keep the [archived source](formulation.source.json) byte for byte to verify provenance. All recipe settings must match exactly. A checkpoint carries the source hash and its own actual training release. The original [training code](current_v17/v17.py) verifies that training version. [The active runtime](current_v17/active_release.py) checks the software used for new work separately. The wheel SHA-256 is `c2e5b72b48c23f96ed63e1dff03a1dbc17fe6a707843c09b1b2050c4cb0727a4`.

**Moving from 0.18.1 to 0.19.0 preserved every stored cell profile.** Of 134 runs, all matched at all three checkpoints, with 2,406 matching fields across the files. See [lung](current_v17/RELEASE.md), [bone](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RELEASE.md) and [brain](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/RELEASE.md).

**What about the new default?** We trained 18 additional pairs of models with Unified v21 after it passed a known test with separate groups. It learned the differences in the training donors. The held-out results gave no reason to replace measured averages in [lung](current_v17/UPGRADE.md), [bone](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/UPGRADE.md) or [brain](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/UPGRADE.md). The first shared model lost a known group difference. We [fixed how it receives labels](current_v17/LABELS.md), verified the fix on artificial examples and ran shared models in all three projects. These checks are separate from the refits below.

| Training group | Splits | Joint fits | Pairs of separate fits |
| --- | ---: | ---: | ---: |
| [Lung AT2](current_v17/README.md) | 3 | 6 | 6 |
| [Airway basal](basal/README.md) | 4 | 8 | 8 |
| [Ciliated airway](cilia/README.md) | 10 | 20 | 20 |
| [Osteoclast maturation](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) | 3 | 6 | 6 |
| [Cortical neurons](https://github.com/difflabai/alz-perturb-gan/pull/166) | 3 | 6 | 6 |
| [Matched neurons and astrocytes](https://github.com/difflabai/alz-perturb-gan/blob/2c26ed2/research/treatment/human_targets/cells/README.md) | 6 | 12 | 12 |
| [Microglia paired with endothelial samples](https://github.com/difflabai/alz-perturb-gan/blob/f5a7a09/research/treatment/vascular/README.md) | 3 | 6 | 6 |

Across 32 tissue and fold combinations we reproduced the final outputs from **64 joint fits and 64 pairs of separate fits**. The same two seeds were used per split. Each pair shares the 3,000 updates between its two models. Different fits, seeds and particles add no biological replication. The neuron and astrocyte analysis reuses neuronal donors and keeps each donor in the same fold across both cell types.

We also [trained baseline outcome models in people](https://github.com/difflabai/alz-perturb-gan/blob/89456b8/research/treatment/monitoring/fit_checks.csv) with both settings from ALZ. The 54 original runs record 0.18.0. All 54 were replayed and [trained again on 0.18.1](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/monitoring/fit_checks_181.csv). The [0.19.0 refit](https://github.com/difflabai/alz-perturb-gan/blob/53617f1ac83aa32384a196acf880a45fbb40713c/research/treatment/monitoring/fit_checks_190.csv) matched all 162 checkpoint records apart from the version. The two variants gave identical draws at matched checkpoints. We count them as a single result.

The [N-acetylcysteine study](acetylcysteine/README.md) adds 12 separate participant-level runs on 0.18.0 with the primary v17 settings. These cover three folds, two training sizes and two seeds. We checked all [36 sets of draws](acetylcysteine/fit_checks.csv) from private weights, [retrained on 0.18.1](acetylcysteine/fit_checks_181.csv) and [repeated all 12 on 0.19.0](acetylcysteine/fit_checks_190.csv) with identical draws. This is a time-to-first-event comparison, separate from the tissue models above.

## Drug rankings on 0.19.0

We ran [180 searches](measurement_plan/PROPOSALS.md) with the same 16 inputs. Switching the package alone reproduced every one of the 36 prior searches at every checkpoint. With Unified v21 and a linear output, 24 attempts generated about 20 different top-ten lists, up from about one. Five v17 linear runs failed. No option reliably improved the order of measured responses.

We [tested 24 more searches](measurement_plan/MATCHING.md) on the original medicine pairs. We recovered 1,509 training amounts, aligned the comparison between two drugs and supplied fitted examples. The two final COPD runs reached 55.0% and 56.0%. The fitted examples averaged 56.2% and 56.0% without the generator.

## Earlier uses of the generator

The descriptions below refer to the earlier controller runs on 0.18.0. Their original model inputs and results stay frozen. The [listed medicine](repurpose/README.md) and [masked concentration](levels/README.md) comparisons use 0.18.1.

For the [RNA search](mechanisms/README.md) and the [cross-study screen](feedback/README.md), the installed library also proposed vectors of 16 decision preferences. The primary controller used the ALZ recipe with 1,200 preference updates. The [secondary game settings](feedback/ADDITION.md) used the same release and Unified v17 family with 256 particles, 12 latent values and batches of 128. These settings apply only to the second controller comparison. Cell-state training retained the ALZ settings.

Of six full cross-study primary fits, three completed. Both bone-target fits and the second neural-target fit failed. The six game configurations finished. The [reproducer and import-order checks](feedback/NUMERICS.md) document the precision issue and changes in winning choices. No local patch was used for predictions. [Replay the ranking and test the archived draws](feedback/REPLAY.md).

The [same-assay comparison](feedback/within/README.md) trained six additional primary controllers and six with the game settings. Five primary fits produced lists. The first neural fit failed on both math backends, and the second required the specified retry. All six game runs completed. The [regression checks](feedback/within/INPUTS.md) distinguish fixed settings with inputs removed from a new regression fitted without them. They reuse the original tissue and RNA forecasts.

## Verification

Run this check from the COPD treatment directory in the [pinned environment](requirements.txt). Set the three arguments to the roots of the treatment PR checkouts.

```sh
python -B verify_models.py "$LUNG" "$BONE" "$NEURON"
```

[The script](verify_models.py) checks the installed release, dependency pins, recipe digest, source agreement, training digests between fits, checkpoint structure and numerical replay. It uses no individual records. Rebuilding each split from the original donors is a separate check in each linked analysis. We also [refit six COPD controls](current_v17/refit.py) on 0.19.0 with the original omitted penalty label. All six matched the archived generator parameters and particle centers exactly. These six controls are additional to the table. [Google CellGemma](generate.py) supplies a separate, frozen comparator.

To check the package itself, obtain the [published wheel](https://pypi.org/project/particlegan/0.19.1/#files) and run [the wheel audit](verify_wheel.py) with the interpreter used for the analysis. It checks the SHA-256, the import path and every installed Python file. All **280 files** matched in the shared treatment environment. The optional `--latest` flag also compares the version and hash with live PyPI metadata. A mismatch stops the check. Keep the old environment for replay and test the new release before using it for inference.

```sh
python -B verify_wheel.py /path/to/particlegan-0.19.1-py3-none-any.whl --latest
```
