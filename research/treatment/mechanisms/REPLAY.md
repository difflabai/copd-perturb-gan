# Reproduce the held-family test

All three studies run from [COPD PR 120](https://github.com/difflabai/copd-perturb-gan/pull/120) with the corresponding [bone](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/pull/166) checkouts. Use Python 3.11 and the pinned [requirements](../requirements.txt). ParticleGAN 0.18.0 with the original ALZ Unified v17 formulation supplies the separate model profiles. The [source checks](../trial_effects/trial_rank.py) guard model files, version and recipe in all three repositories. The cell model supplies a tissue context. Drug-specific labels come from measured responses.

## Source material

1. Set `LUNG`, `BONE` and `NEURON` to the three repository roots, `GEMMA` to [google/cellgemma-e4b](https://huggingface.co/google/cellgemma-e4b) snapshot `6212145e0131d3744171739ea5232afc6aaa7c76` and `TARGETS` to the [26.09 Open Targets cache](../human_targets/REPLAY.md). Obtain the model under its terms. Use the snapshot's tokenizer and Tahoe decoder. Refer to [model provenance](../MODELS.md).
2. Set `LINCS` to the [local data directory](../lincs/REPLAY.md#audit-the-sources) with compound, gene and signature metadata and `cp_coeff_mat.gctx` from SigCom. Allow 40 GB for these sources. We use 978 L1000 landmark genes and **characteristic direction coefficients** as the response variable. The metadata and multipart signature matrix are checked before extraction. The response loader requests only the specified rows. [Connectivity Map study](https://pubmed.ncbi.nlm.nih.gov/29195078/) · [SigCom](https://doi.org/10.1093/nar/gkac328)
3. Set `MEDROOT` to the chemistry and inference cache, `BRIDGE` to a separate writable directory for this experiment, and `TRIALS` to a local registry directory as in [the earlier replay](../trial_effects/REPLAY.md). No registered outcome or market listing supplies a label or eligibility criterion here. The chemistry features reuse [ChemBERTa and the tau and viability models](../transfer/README.md). The latter are checked against `$NEURON/paper_watch/drug_screen/results/network.npz`. Membership of prior RNA and assay training sets is recorded before splitting. We cannot exclude pretraining overlap with large foundation models.
4. [PRISM 19Q4 v4](https://doi.org/10.6084/m9.figshare.9393293.v4) provides the readme, collapsed treatment map, cell line map and collapsed log₂ relative viability matrix. The [screen](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328899/) uses pooled cancer lines. We take the values from the public file as released. Dose, time, cell line, assay and fitted variable differ from L1000. See [viability confounding](https://academic.oup.com/nar/article/47/19/10010/5573547). Check source terms on reuse.

## Fitting and inference

Run in a separate checkout if regenerating files. The first command fetches the pinned ChemBERTa files. The non-GPU run creates local inputs for the kernel fits. Repeating the GPU step requires the same snapshot and hardware stack to match exactly. It generates new states only for prompt hashes missing from the inference cache, rechecks every hundredth vector including the first in each group, and stores the exact bfloat16 bits. Use an empty `MEDROOT/vectors` in a fresh cache to repeat every forward pass.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p "$BRIDGE" "$MEDROOT"
cd "$LUNG/research/treatment/transfer"
python -B artifacts.py "$MEDROOT" --source model
cd ../mechanisms
python -B enrol.py
python -B growth.py
python -B viability.py  # Add --write once if rebuilding the parent maps from scratch.
python -B represent.py --prepare --write
python -B responses.py
python -B -m unittest discover -p 'test_*.py'
python -B forecast.py --chem-only
python -B represent.py --forward --write --device cuda:0
python -B represent.py
python -B forecast.py --write
python -B forecast.py
```

The chemistry and response fits are training only. `--chem-only` does not register any ranking and can be omitted. On a machine without the model GPU, use the committed `states.npz` and skip the two commands immediately after the chemistry-only test. The preparation step still needs the tokenizer. `forecast.py --write` builds a local file of vector forecasts, plus the three rankings and reference hashes. Run without `--write` to check them. The head has one fixed ridge penalty. Neighbors tie by ascending drug ID. For the learning curve, round the fraction of training families up. The prefix vector ends before the source-cell text, while the last vector sees the full prompt. These are experimental features, distinct from sampling a new sequence.

## Before releasing any outcomes

Use the same environment in the COPD mechanisms directory. These scripts read from all three checkouts, write disease-specific results into their own projects and put the paired study in the COPD project. Keep the training and external caches separate. The [same-compound comparison](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/mechanisms/CONTEXT.md) and [policy search](SEARCH.md) keep the original responses masked. The [variation checks](GENERATOR.md) address the small spread of the first training proposals. Only the original generator, 20 examples, seed 22 and step 1,200 is primary.

```sh
python -B same_drug.py --write
python -B same_drug.py
python -B preferences.py --write
python -B preferences.py
python -B controllers.py --project copd osteo --train --write
python -B controllers.py --project alz --seed 251 --train --write
MKL_CBWR=COMPATIBLE python -B controllers.py --project alz --seed 22 --train --write
python -B controllers.py
python -B variation.py --train --write
python -B variation.py
python -B preferences.py --external --write
python -B preferences.py --external
python -B choose_policy.py --write
python -B choose_policy.py
```

In an existing checkout replay from the stored proposals by omitting all `--train --write` lines. The two preference steps build local arrays, including an external candidate pool with **no outcome field**. Check all changes to committed files before further work. To regenerate the generator training stream and verify against the archived samples, include the `--train` commands without `--write`. Use one CPU thread for each process. The policy and comparison routines use the same stage definitions and seeds. The large-pool controller changes the number of particles and recipe settings only in the secondary study.

For each seed the `search/` directory records the draw coordinates, every development score and selected list, weight dispersion, selected rules and per-slot contributions. The development winner is chosen only from methods named in the protocol. A fixed linked controller must restore the exact original list. The external search and family rounds register separate lists because they answer different questions on the same responses. For each matched pair, the prediction digest is made from the full 978-gene difference in compound order, before the target matrix is read.

## Reserved measurements

Only proceed after the 12 original rankings, policy choices, response and paired difference hashes, protocols and round definitions have been committed in **all three projects**. `responses.py` rechecks family partitions, exposure, prior signatures, list coverage and order. For replay from the committed files use the following.

```sh
python -B responses.py --held
python -B growth.py --held
python -B score_held.py
python -B score_context.py
python -B score_policy.py
```

`score_held.py` checks hashes and the full-precision score of every primary prediction before adjudication. All outcome rows carry the original parent ID. The [rules for the secondary studies](SCORING.md) specify when coverage is incomplete. Vectors with unknown labels cannot become a pass. The shared report and machine-readable rounds use the [project convention](../../PROTOCOL.md). Rebuild from the root of each checkout with `python -B research/build.py`, then rerun with `--check`.

For a fresh run add `--write` on the first call to each of the three scoring scripts, then replay without that flag. The policy comparison uses the exact same outcomes as the family test. It also verifies the selected lists again.

## Historical cell activity

Only after freezing the search weights, in the same environment, retain the [earlier states](../cell_state/REPLAY.md) from each checkout. All selection inputs are either the original prompts and chemical data, earlier forecasts, the one measured six-margin comparator, or the RNA training set. Run `python -B xfer_assay.py` here. This reconstructs the joint chemical graph and only the response layers from the training partition. It verifies both CellGemma blanks and both prefix and final stored vectors via the original hashes. Distinct choices always cost one slot. The earlier bone forecasts were used to flag low ALP, so the ordering is reversed for the new high-ALP question, breaking ties by parent. The fixed chemical predictors ignore airway concentration. After checking paired values to 1e−12, use identical scores at both anchors. Use `--project copd`, `osteo` or `alz` for a single panel.

For an initial registration add `--write` and commit all lists and their sources before scoring. Run `python -B phenotype.py` to replay the separate historical scoring stage. A new score file requires an initial `--write` run. The exact uniform distribution chooses five distinct parents without replacement, then gives every anchor of the chosen parent equal probability. Counts use only confirmed responses. For upper bounds an indeterminate slot counts as a possible success. The leave-one-family calculation gives zero credit to that family's slots without replacements. The developmental winner is an alias of another comparator and has no extra vote. We count both additional generator settings among challengers as a conservative check. All these exercises reuse historical studies and overlap in molecules. No pooled success rate has a patient-level interpretation.

For the original seed 22 failure on the neural training examples, see [the numerical check](GENERATOR.md#numerical-exception-during-the-neural-search). To reproduce the diagnostic on the original math backend run `env -u MKL_CBWR python -B diagnose.py`. The script checks stored measurements on this system. Other backends may not exhibit the same failure.

### PRISM identifiers

On first loading, the original equality check stopped before scoring because the [row description](https://ndownloader.figshare.com/files/20237718) also includes ten control barcodes. The [data description](https://ndownloader.figshare.com/files/20237700) identifies them separately. Require exactly CONTROL_BARCODE_1 through CONTROL_BARCODE_10 without cell IDs. The released aggregate contains exactly the other 578 rows and all 4,686 measurement columns. The original chemical links covered 89, 71 and 22 held columns. The [separate correction to repeated structures](CORRECTION.md) increases that coverage to 177, 106 and 56. See [the airway concentration audit](AIRWAY.md) for the follow-up measurements.
