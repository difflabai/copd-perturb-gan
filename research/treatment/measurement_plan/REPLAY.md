# Reproduce the measurement comparison

We fixed the [design](https://github.com/difflabai/copd-perturb-gan/commit/1ff29e81c406809489d1e8470578a2541841ffe9) and [rankings](https://github.com/difflabai/copd-perturb-gan/commit/11e8106d5f6618fe60f0a5eba22ac438225a3fe6) before auditing the incomplete pairs. We specified the [order and other-study checks](https://github.com/difflabai/copd-perturb-gan/commit/e40d12b81fd8adf6216ad580c034f14c6121d11e) after the fixed-order replay. All analyses reuse published measurements and earlier results. No new patient or donor data were collected.

Use the Python 3.11 analysis environment with NumPy 1.26.4, pandas 1.5.3 and SciPy 1.16.0. Set LUNG, BONE and NEURON to checkouts of the current three reports that include the 2026-12-17-cell-responses round in COPD and osteoporosis and the 2026-12-17-individual-limits round in all three. The original inputs match the versions of [COPD](https://github.com/difflabai/copd-perturb-gan/tree/d5caea571bd8e64ea7fa8321e7cc7403ba2462f5/research/treatment), [osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/tree/f475e8cd5598fa8807d22df78474b14e924cec10/research/treatment) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/tree/c727871be190da749b9c355735b2acadae188bf6/research/treatment) recorded in [common.py](common.py). Use one Python process per project to isolate the project-specific modules. Older input-only checkouts do not contain the subsequent round files. The [blood follow-up](EXPOSURE.md) also hashes its cross-project inputs in [exposure_inputs.json](exposure_inputs.json). Source hashes are saved in [inputs.json](inputs.json), plus frozen.json and sources.json in each project folder.

```sh
set -e
export LUNG BONE NEURON
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0
cd "$(git rev-parse --show-toplevel)/research/treatment/measurement_plan"
sha256sum --quiet -c SHA256SUMS
for d in copd osteo alz
do
  python -B rank.py "$d" --check
  python -B audit.py "$d" --check
  python -B order.py "$d" --check
  python -B reuse.py "$d" --check
  python -B single_reading.py "$d" --check
  python -B response.py "$d" --replay --check
  python -B response_check.py "$d" --check
  python -B coverage_scores.py "$d" --check
  python -B coverage_check.py "$d" --check
  python -B gemma_rank.py "$d" --replay --check
  python -B gemma_check.py "$d" --check
  python -B support_score.py "$d" --check
  python -B extend_rank.py "$d" --check --replay
  python -B extend_check.py "$d" --check
  python -B family_fit.py "$d" --replay --check
  python -B family_check.py "$d" --check
  python -B head_rank.py "$d" --check
  python -B head_check.py "$d" --check
done
python -B family_panels.py --check
python -B reuse.py all --check
python -B combine.py --check
python -B exposure.py --check
python -B margins.py --check
python -B same_amounts.py --check
python -B budget.py --check
python -B repeat_budget.py --check
python -B display.py --check
python -B -m unittest test_plan test_responses test_coverage test_single test_gemma test_support test_extend test_family_panels test_family test_head test_budget test_budget_page test_repeat_budget
```

For the full plate replay, follow [individual wells](../individual_wells/REPLAY.md) to build the separate target-line cache. Export LINCS as there. Add `--cache "$CACHE"` to the order and per-disease reuse commands to recompute the remaining plate vectors directly from instances.npz. The individual sample order and the 978-gene matrix are checked against the earlier data. The source audit uses the plate and well summaries and verifies hashes in first_options.csv through SHA256SUMS. To rebuild the source cell inputs and ParticleGAN proposals, use [paired levels](../paired_levels/REPLAY.md) and its own separate cache in each checkout.

## Reproduce the response comparison

Use the environment and released ParticleGAN wheel from [paired levels](../paired_levels/REPLAY.md). To repeat the six training runs from scratch, omit `--replay` on the three response.py commands and keep `--check`. Replay uses the saved proposals. Both routes recheck source hashes, inputs, weights, shortlist scores and the 13 frozen files in each project's response/lock.json. The [plan](RESPONSE_PLAN.md) predates the [lists](https://github.com/difflabai/copd-perturb-gan/commit/bd63b45dcccd709aebdf489a75150f33292d511a). Existing outcomes were known before this historical replay. The [secondary head-to-head check](same_amounts.py) was added after the results.

The inputs for each project are under research/treatment. The frozen score files and [analysis](RESPONSES.md) for all three live here in the COPD project. response.py also verifies picks, protocol and metadata in the COPD and osteoporosis round folders. response_check.py verifies their outcomes and uses all three previous paired_levels/outcomes.csv files. Alzheimer’s had seven eligible outcomes so its score files stay here without a ten-place round. The margins comparison on 138 pending pairs never uses a missing response as a measured outcome.

## Recreate the coverage extension from the public archive

The [coverage results](COVERAGE.md) use the frozen response weights. The offline checks above start from the saved line summaries. Set LINCS, LEGACY and INSTINFO as described in the [earlier sample extraction](../matched_cells/REPLAY.md). INSTINFO must name the pinned instinfo_beta.txt file. Use an empty writable directory for CACHE_EXTRA. Read the [plan](COVERAGE_PLAN.md) before modifying any comparison. Additional dependencies for the raw data include RDKit, PyArrow, h5py and requests. The downloader reads only the required parts of the archived matrix. Allow room for the identifier index. Start each command in its own Python process to separate the project modules.

```bash
export LINCS LEGACY INSTINFO CACHE_EXTRA
python -B coverage_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --instinfo "$INSTINFO"
python -B coverage_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --check
python -B coverage_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B coverage_scores.py "$d" --cache "$CACHE_EXTRA" --check
  python -B coverage_check.py "$d" --check
done
```

The [sample roster](coverage/reference_samples.csv) can reuse a sample in different comparisons. The matrix must contain exactly 604 distinct sample IDs in sorted order and 978 genes in the original order. coverage_scores.py checks its value digest, reprojects the RNA profiles and reproduces the saved inputs without reading the held outcomes. coverage_check.py checks the hashes, list order and within-family resampling, then verifies the joined target results. The five NPC labels in the separate CEGS comparison are read from plate names. The adjusted profiles are from [individual wells](../individual_wells/REPLAY.md). Drug identity and cell names are checked against the original sources. The [new rankings](https://github.com/difflabai/copd-perturb-gan/commit/8446b8583c081484f158c0edfd4020fc76af1d7b) predate this join.

## Read the files

* [Original decisions](decisions.csv) retains 1,051 results. [Missing results](gaps.csv) has 710 rows. Join on disease and key. We verified a one-to-one mapping between drug ID and full InChIKey across projects. A plate reading is one parent at one level in one cell line on one plate. A plate can hold many treatments. The cell lines are A549, THP1 and NPC. A separate cell line is never a donor. We did not use an approval rule to select among these comparisons.
* The **original** next step is missing. The original minimum for technical coverage includes repeats at two levels and is blank for an exposure or identity hold. The [earlier calculation](../equal_repeats/REPLAY.md) is independent of the model exercise. The gap column instead describes the absence of a complete, repeated, shared pair up to 1.25 µM. Of the 710, 438 lack a common pair, 203 have one only above the estimate and 69 lack a verified peak for an otherwise measurable pair. For **other** cell lines alone, 138 have matches. None of the others can be scored by every rule with the chosen conditions.
* Low, high and new refer to the frozen **model** levels and number of target readings to complete them. The row called primary in [COPD](copd/options.csv), [bone](osteo/options.csv) or [Alzheimer’s](alz/options.csv) is the highest supported upper level, then the highest qualifying lower one. The cheapest columns evaluate a different design. The lab previously reported the full target pair for none of these 138. In 35 cases one of the observed groups already missed. All 103 open pairs need four readings apiece. Under the original selection we would need 489 readings for complete records or at most 412 for binary decisions conditional on the existing results. The alternative of minimizing technical cost alone would require 468 for full records.
* The model uses the earlier cuts on the direct disease pattern. Generated outcomes, including the check that stops only when both patterns can no longer pass, are separate. We retain the first plate by the frozen hash and treat all remaining plates as a group for the historical endpoint. For an observed single plate we fix it as first. With no observed plates, we would request one first and one later at each level. Missing values do not count as failures. We preserve the identity and quality exclusions in [other cells](../matched_cells/PLAN.md). All RNA comparisons use exact levels at 24 hours.
* The growth columns use separate lower and higher growth readings in a single screen, matched to within twofold by the [earlier rule](../matched_cells/growth_audit.py). Under_peak requires a screen with both growth readings meeting the earlier 80% conditions, both upper rounding bounds inside the lower estimate, and no nearby warning in any screen. A warning can disqualify a pair even under a different screen. A blank indicates no matching analysis. The exact_growth column requires exact amounts for the growth measurements. These screens use different cells and protocols. The earlier **plan_low** and **plan_high** refer only to the original [growth-supported plans](../active_parent/README.md) with separate, stricter checks. Only one alternative pair matches one of those plans. A growth match alone cannot qualify a treatment.
* The new rankings apply two saved ParticleGAN 0.18.1 **unified_v17** proposals to the 16 inputs computed only from the observed concentrations and other cell lines. We checked all 746 prior panel rows against the saved predictions for each rule. Training and scaling exclude listed chemical families. The six equal-budget rules are in [the rankings](../../../docs/comparisons/rankings.csv). The main 18 comparisons cover two ParticleGAN searches against three references for three diseases. Results from the mean are a separate sensitivity. Each [difference](differences.csv) is ParticleGAN hits minus reference hits in ten choices. Exclusive picks determine its possible range. Identical outcomes of shared picks cancel. The bounds permit every missing outcome to go either way. The conditional version holds existing misses fixed. **pg_difference** marks the union of exclusive picks across the main 18 comparisons. **any_difference** also allows the mean. **changes_list** concerns a separate, older [set of comparisons](../cross_project/README.md).
* [Replay](../../../docs/comparisons/replay.csv) stores costs and outcomes for every historical pair. [Orders](../../../docs/comparisons/orders.csv) checks all first plates, including a shared plate where available. We computed negative centered correlations from averaged expression vectors. Each pair is weighted equally. No count of orderings is a sample size. For the separate two-plate sensitivity, we integrate over independent draws without replacement at each level. The miss columns describe later positives, including joint probabilities. Columns beginning with if_miss are conditional on the corresponding event. Two_each describes the probability of two separate positives at both levels, including the first.
* [Other outcomes](other_results.csv) joins the [two-donor airway study](../second_donor/README.md), [bone shortlist](https://github.com/difflabai/osteoporosis-perturb-gan/tree/f475e8cd5598fa8807d22df78474b14e924cec10/research/treatment/formation_library) and [tau and energy study](https://github.com/difflabai/alz-perturb-gan/tree/c727871be190da749b9c355735b2acadae188bf6/research/treatment/wider_tests). Results are shown at the tested amounts by exact parent and ID. For the 710 gaps, result_known is true for 289, false for 33 unreported bone outcomes and blank for 388 with no match. No unreported bone position is scored as a failure. Neither screen levels nor prior free blood estimates indicate doses for people. All earlier holds and tissue requirements still apply.

## Individual readings in earlier incomplete records

The [retained-level analysis](REUSE.md) is independent of the model comparison. The coverage ledger uses the earlier highest qualifying levels. In the reuse files the suffixes “possible” and “any order” mean that no required measured part rules out a future pass. These columns are true by construction when there are no readings. Check observed_levels before interpreting them. The field any_level_can_contribute is blank for those rows. One measured plate can still pass only if it already cleared the cutoff.

The 83 repeated levels have individual projections for each possible first plate in the reuse_splits files. The rest columns project the mean of the remaining vectors. There are no rest scores for single plates. The other columns include the counts for the separate check drawing two actual plates without replacement. A strict miss requires at least two distinct plates, no individual hit on either pattern and a miss on both pooled scores at a required amount. The all_levels_repeat_miss field applies this stricter rule to every measured amount, including alternatives. Cost fields charge only missing plates at fixed amounts, with the flexible fields separately minimizing technical coverage across allowable pairs. Hashes are in reuse_files.json in each disease folder.

## Check what a first miss can hide

Read [the plan](SINGLE_PLAN.md) and [the results](SINGLE.md). The 57 with single readings and 80 with a repeated concentration come from grouping **all** observed levels for the same original question. Count only the retained levels when estimating the 1,950 readings still needed. A repeat miss at a required concentration means every individual plate and their aggregate missed in both profiles. The stricter alternative requires this at every measured concentration in range.

Run `python -B single_reading.py "$d" --cache "$CACHE" --check` for each project with the individual plate cache described above. The script rebuilds plate values, uses the original hash order and computes the average vector of the remaining plates before projection. The small replay without the cache uses the compressed results under `single_plate` and verifies the plate list and first and pooled scores. The original material audit is repeated by `coverage_inputs.py`. The alternate test at 10 µM uses that exact level even where it exceeds the original estimate. Keep its counts separate.

The records for the first two, any two and a separate project all retain the same first plate. The separate-project check uses two plates from outside the first project. Those two may be from the same project as each other. In the separate any-order check a level with at least one miss and at least two positive plates can hide two positives. Positives must use the same profile. For the family mean, average over eligible initial misses for each family, then average the family rates. A chemical family can appear more than once across these studies.

After seeing the six exceptions we joined `solvent_repeats/included.csv.gz` by key, concentration and RNA plate to check exact reported cell labels and the earlier matched material and plate position groups. An unassigned group is never matched to another missing group. Cell group, project and plate do not establish donor independence. The [source analysis](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/solvent_repeats/README.md) checks shared solvent positions and the original two-level decisions.

## Match CellGemma to concentrations in the archive

See [the question fixed before inference](GEMMA_PLAN.md). The offline commands above check all saved states, replay the proposal search from saved proposals and verify the lists and outcomes. Use the three main branches with the 2026-12-17-matched-gemma round included. For a full rebuild use the [current packages](../requirements.txt), the public archive cache above, a new CACHE_GEMMA directory, and the [model and chemistry setup](../mechanisms/REPLAY.md#source-material). Set GEMMA, TARGETS, BRIDGE and MEDROOT as there. Use ParticleGAN 0.18.1 with the [current ALZ formulation](../current_v17/RELEASE.md). The test uses only the CellGemma portion of the earlier model setup.

```bash
export CACHE_GEMMA GEMMA TARGETS BRIDGE MEDROOT
mkdir -p "$CACHE_GEMMA"
python -B gemma_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --check
python -B gemma_inputs.py "$CACHE_GEMMA" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B gemma_features.py "$d" --cache "$CACHE_GEMMA" --check
  python -B gemma_forward.py "$d" --device cuda:0
  python -B gemma_rank.py "$d" --replay --check
  python -B gemma_check.py "$d" --check
done
```

The normal GPU check compares all states against the saved bfloat16 bits. The inference cache rechecks every hundredth state from a fresh forward pass. Use an empty vectors directory to run the full model on every input. Exact GPU reproduction requires the same hardware and software as inference.json. To refit both ParticleGAN searches drop `--replay`, keeping `--check`. A new analysis should use a separate checkout. Only use `gemma_forward.py --write` there to replace state archives and hashes. Keep an independent copy of the earlier locked lists.

## Find measurements in other cells

The [coverage map](SUPPORT.md) starts with the same CACHE_EXTRA archive, CellGemma snapshot, profiles, chemistry files and analysis environment as the previous section. Use a new writable directory CACHE_SUPPORT.

```bash
export CACHE_SUPPORT
mkdir -p "$CACHE_SUPPORT"
python -B support_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --check
python -B support_inputs.py "$CACHE_SUPPORT" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B support_forward.py "$d" --device cuda:0
  python -B support_score.py "$d" --cache "$CACHE_SUPPORT" --check
done
```

The offline check above recomputes scores from the saved embeddings and line summaries. The matrix check recomputes the additional line summaries for the 59 drug and disease pairs. The planned and nearby levels use the [previous measured lines](../matched_cells/REPLAY.md). We require the same frozen training inputs, model choices, and successful regeneration of all previous held scores. The original, lower and higher level tags are preserved. Only the rows with a measured pair in other cells can have both combined predictions.

## Train at more amounts

Use the same environment, 24-hour archive, training profiles and GPU checks as above. The [results](EXTEND.md) use the 2026-12-18-lower-amounts round in osteoporosis and Alzheimer’s. COPD had no eligible low held amount. Use a new cache with its own development sample index.

```bash
export CACHE_EXTEND
mkdir -p "$CACHE_EXTEND"
python -B extend_inputs.py "$CACHE_EXTEND" "$LINCS" "$LEGACY" --instinfo "$INSTINFO"
python -B extend_inputs.py "$CACHE_EXTEND" "$LINCS" "$LEGACY" --check
python -B extend_inputs.py "$CACHE_EXTEND" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B extend_rank.py "$d" --cache "$CACHE_EXTEND" --check
  python -B extend_forward.py "$d" --device cuda:0
  python -B extend_rank.py "$d" --check --replay
  python -B extend_rank.py "$d" --check
  python -B extend_check.py "$d" --check
done
python -B display.py --check
```

The command with `--replay` uses the saved generator proposals. Omitting it retrains the 12 ParticleGAN searches and checks the logs, including the [failed orders](RETRY.md). The GPU command checks all saved states and recomputes a sample. Use an empty vectors cache for a full inference run. Keep the original predictions and manifests in a separate checkout if creating a new study. The rank files are locked before scoring. Use the raw CSV amounts without rounding.

## Compare other families

The [matching table](FAMILIES.md) uses the same 24-hour metadata and exact family assignments as the extension above. Use its CACHE_EXTEND directory with the pinned development sample index. These commands use no gene outcomes for choosing panels.

```bash
python -B family_inputs.py "$CACHE_EXTEND" "$LINCS" "$LEGACY" --check
python -B family_panels.py --check
python -B -m unittest test_family_panels
python -B display.py --check
```

The [questions](../../../docs/comparisons/family-matches.csv) retain the exact pair under low and high. For eligible questions, tested_low and tested_high specify the amounts used by the other compounds. The column fixed_three counts families for the exact pair. Nearby_families applies only to questions that lacked 30 exact matches. An empty panel means no check was selected. For the [members](../../../docs/comparisons/family-members.csv), low and high are the actual amounts of those compounds.

### How well do the models predict unseen families?

Set CACHE_FAMILY to a separate folder for the 91,691 profiles. Use the same pinned sources and model cache described above. Do not reuse the extension matrix for this step.

```bash
mkdir -p "$CACHE_FAMILY"
python -B family_inputs.py "$CACHE_FAMILY" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B family_fit.py "$d" --cache "$CACHE_FAMILY" --check
  python -B family_forward.py "$d" --device cuda:0
  python -B family_fit.py "$d" --replay --check
  python -B family_fit.py "$d" --check
  python -B family_check.py "$d" --check
done
python -B -m unittest test_family_panels test_family
```

The first fit command recomputes summaries on the other lines. The second fit command uses stored proposals. The third refits both ParticleGAN searches in every fold, including the same numerical retries. For one fold only add `--fold 0` through `--fold 4`. The forward command verifies saved states and reruns a sample with the cached model. Use an empty vector cache for every forward pass. The last command in the loop requires a verified prediction lock. It reloads the outcomes, re-estimates cutoffs using only training families, and replays all 2,000 family draws.

## Compare drugs at shared amounts

For the [head-to-head analysis](HEAD_TO_HEAD.md) use the 24-hour metadata in CACHE_EXTRA and the saved matched predictors in extension. Use a new matrix cache for the 20,699 source profiles. The commands that use --workers fetch archive rows. The offline check at the top of this document uses saved states and line summaries.

```bash
mkdir -p "$CACHE_PAIRS"
python -B head_inputs.py "$CACHE_EXTRA" "$LINCS" "$LEGACY" --check
python -B head_inputs.py "$CACHE_PAIRS" "$LINCS" "$LEGACY" --workers 6
for d in copd osteo alz
do
  python -B head_rank.py "$d" --cache "$CACHE_PAIRS" --check
  python -B head_forward.py "$d" --device cuda:0
  python -B head_rank.py "$d" --check
  python -B head_check.py "$d" --check
done
python -B -m unittest test_head
python -B display.py --check
```

The first rank command rebuilds the input lines. The forward command checks all new states and recomputes a sample. Use an empty vector cache for full inference. The second rank command recomputes the existing held predictions, predictions at the new shared levels, and each signed difference before checking the lock. This step uses the two already fitted ParticleGAN weight vectors per study. It does not run an additional search. The last command in the loop checks the locks again before joining the held target and growth readings. It reruns the 2,000 paired family draws.

## Find the smallest follow-up

Use the same three repositories and thread settings as above, including all files through [the shared-amount comparison](HEAD_TO_HEAD.md). This check reads the frozen lists, recomputes which hits are still possible and verifies the earlier pending results. It needs the archived tables in Git and the SciPy mixed-integer solver. It runs on CPU without weights or new inference.

```sh
python -B budget.py --check
python -B repeat_budget.py --check
python -B -m unittest test_budget test_budget_page test_repeat_budget
node --check scenario.js
python -B display.py --check
```

To rebuild, omit `--check` on budget.py, repeat_budget.py and then display.py. The latter also writes the [calculator](../../../docs/comparisons/plan.html) with the data, style and script included. Open that file directly to use it offline. The separate links to the report, full tables and methods require their files. See [BUDGET.md](BUDGET.md) for the original calculation and [REPEAT_BUDGET.md](REPEAT_BUDGET.md) for the separate fresh tests after single misses. The second check reads each repository’s individual plate archive at the exact levels in the frozen questions and recomputes their counts against the stored cutoffs.

## Repeat the 0.19.0 proposal test

Use the [current 0.19.0 environment](../requirements.txt) with one CPU thread as above. The first command restores the entire draw archive into a temporary directory and independently repeats selection and prediction without training. The second reuses the published assays. Both verify the checked-in files.

```sh
export CUDA_VISIBLE_DEVICES=""
unset MKL_CBWR
python -B proposal_freeze.py
python -B proposal_score.py --check
python -B -m unittest test_proposals
```

For a full refit allocate a separate cache. The two training commands can take hours. The first 14 runs are synthetic. Each of the next 180 searches reads development scores only. The final command checks every intermediate draw, choice and prediction against the archived run. Different linear algebra implementations may change the search. Keep all numerical failures.

```sh
CACHE_PG="$(mktemp -d)"
python -B proposal_model.py "$CACHE_PG/positive" $(seq 0 13)
python -B proposal_fit.py "$CACHE_PG"
python -B proposal_freeze.py "$CACHE_PG" --check
```

Use `--workers N --worker I` on the fit command with I from zero through N minus one to distribute the work. `--resume` skips saved files, including failed fits. The [older snapshot](https://github.com/difflabai/copd-perturb-gan/tree/888c9ed187d99d80be3c947cbb0be9406d703f58/research/treatment/measurement_plan) records the earlier 0.18.1 environment. [What changed](PROPOSALS.md) · [How to check the current package](../MODELS.md)

## Test better training examples

The [registered comparison](MATCHING_PLAN.md) uses the same three project checkouts and one-thread settings as above. The matrix operations use NumPy 1.26.4 and SciPy 1.16.0. The commands below verify the CellGemma archives, recreate the nested fits, check the development comparisons, use the published generator draws and independently repeat selection and scoring. They do not require a GPU or model download.

```bash
export CUDA_VISIBLE_DEVICES=""
unset MKL_CBWR
for d in copd osteo alz
do
  python -B matching_inputs.py "$d" --check
  python -B matching_pairs.py "$d" --check
  python -B matching_freeze.py "$d" --check
done
python -B matching_score.py --check
python -B matching_examples.py --check
python -B -m unittest test_matching test_matching_results
python -B display.py --check
```

To train the 24 models again on the released wheel, use a fresh directory.

```bash
FITS="$(mktemp -d)"
for d in copd osteo alz
do
  for variant in lines rows pairs fitted
  do
    for seed in 22 251
    do
      python -B matching_search.py "$d" "$variant" "$seed" "$FITS"
    done
  done
  python -B matching_freeze.py "$d" --directory "$FITS" --check
done
```

[Predictions](https://github.com/difflabai/copd-perturb-gan/tree/368484da424649b2e2fa01cbc9eecaffc6dd257d/research/treatment/measurement_plan/matching) are signed score differences for A minus B. A positive score picks A. The sign uses the smaller of two level scores after combining features. The fitted directions use differences of feature minima only when creating the examples. For each disease, `training` contains the resampled-family entry percentage, earlier line count and cross-fitted features. `examples`, `keep`, and `choose` are the initial folds 0–2, fold 3 and fold 4 respectively. In their edge files each row records a drug pair with its two amounts, shared lines, observed order and weight. The last four columns index rows of the corresponding levels file from zero. We keep one line in the row summaries even when only one qualifies, but the paired searches always require three common lines. For the line-only diagnostic we hold the exact earlier three CellGemma scores fixed.

Coverage columns give family counts by old rows and lines (`old`), old rows with all eligible lines (`lines`) and the complete development panel (`full`). The three suffixes stand for both amounts, three or more matching lines and every line in the question. The outcomes in `observations` are development rows only. `split` checks the first and remaining plates at both concentrations. The additional `every` test requires the aggregate and all individual plates to pass separately. The growth labels come from [the earlier screen](../wider_plates/evidence.py). `distinct` requires two different growth concentrations, both clear. We count a warning when the nearest eligible growth measurement within twofold falls below 80% in the panel or, for COPD, in A549. Missing information is retained as unknown in the absence of a warning.

In [primary.csv](matching/primary.csv), the 95% limits and accuracy use fractions. Correct drug-pair counts give half credit for ties. The two ordering runs have suffixes 22 and 251. `Pair fit` uses a single fitted direction without generator updates. `Earlier` indicates the previous training panel. `restored` indicates extra lines on the earlier amounts. The earlier linear ParticleGAN searches are labeled `prior`. The [differences](matching/changes.csv) subtract the reference from the named method within each family draw. The [decision table](matching/decisions.csv) applies the thresholds to both seeds. Only `highest,all,drugs` is primary. All other groups and both weighting rules are in [scores](matching/scores.csv.gz) and [contrasts](matching/contrasts.csv.gz).

## Extra families and batch checks

Run in this directory with the environment and sibling data pins used above. Use single-thread libraries, PYTHONHASHSEED=0, and ParticleGAN 0.19.0 from [the verified wheel](../current_v17/UPGRADE.md). The following score checks use saved predictions and require no model downloads.

```bash
set -e
export CUDA_VISIBLE_DEVICES=""
unset MKL_CBWR
for job in expanded_support expanded_score expanded_check batch_metadata batch_control batch_score thinning_score outside_score
do
  python -B "$job.py" --check
done
python -B -m unittest test_expanded test_batch test_thinning test_outside test_additional_page
python -B display.py --check
```

For a full replay start with the 24-hour sources, LINCS, LEGACY, INSTINFO and offline CellGemma snapshot used above. Use one accessible GPU with the recorded environment for the inference steps. The first two commands per panel build a new sample index and verify the archived design. Fetching reads the selected measurements. Projection checks each other-line response. Omit the inference checks only when replaying from the published states. A new private state cache for the outer test forces fresh model calls.

```bash
export CUDA_VISIBLE_DEVICES=0
WORK19="$(mktemp -d)"
for panel in expanded outside
do
  work="$WORK19/$panel"
  mkdir -p "$work"
  python -B "${panel}_inputs.py" "$work" --index "$INSTINFO"
  python -B "${panel}_inputs.py" "$work" --build "$LINCS" "$LEGACY" --check
  python -B "${panel}_inputs.py" "$work" --fetch "$LINCS"
  for d in copd osteo alz
  do
    python -B "${panel}_inputs.py" "$work" --project "$d" --check
    if test "$panel" = expanded
    then
      python -B expanded_inputs.py "$work" --infer "$d" --check
    else
      mkdir -p "$work/forward/$d"
      python -B outside_forward.py "$d" "$work/forward/$d" --check
    fi
  done
done
```

The first transfer test uses the earlier matched search, with all its inputs held fixed. For the second one add the new records to training, repeat the three searches, then run the controls and exclusions. Use a fresh scratch directory for the generated folds. On scratch inputs the first call to batch_inputs.py and thinning.py must populate the cache. These calls rewrite the corresponding summaries, so use a clean checkout and check the manifest at the end.

```bash
export CUDA_VISIBLE_DEVICES=""
unset MKL_CBWR
WORK19="$(mktemp -d)"
python -B batch_control.py --refit --check
for d in copd osteo alz
do
  python -B expanded_freeze.py "$d" --check
  python -B expanded_training.py "$d" --prepare --check
  for variant in rows pairs fitted
  do
    for seed in 22 251
    do
      python -B expanded_training.py "$d" --fit "$variant" --seed "$seed" --directory "$WORK19/fits"
    done
  done
  python -B expanded_training.py "$d" --freeze --directory "$WORK19/fits" --check
  python -B batch_inputs.py "$d" "$WORK19/batch"
  for g in full 0 1 2 3 4 5
  do
    python -B batch_learn.py "$d" "$g" "$WORK19/batch" --check
  done
  python -B batch_freeze.py "$d" "$WORK19/batch" --check
  for pattern in amount together
  do
    for seed in 20261219 20261220 20261221
    do
      draw="$pattern-$seed"
      python -B thinning.py "$d" "$draw" "$WORK19/thin"
      for g in 0 1 2 3 4 5
      do
        python -B thinning_freeze.py "$d" "$draw" "$WORK19/thin" --group "$g" --check
      done
      python -B thinning_freeze.py "$d" "$draw" "$WORK19/thin" --check
    done
  done
  python -B outside_freeze.py "$d" --check
done
sha256sum --check --quiet SHA256SUMS
```

In [expanded](EXPANDED.md), [batches](BATCH.md), [thinning](THINNING_PLAN.md) and [outside](OUTSIDE.md), scores and confidence limits are fractions. For the medicine results use the highest matched amounts, all questions and equal drug-pair weights. For transfer use the design weights. The two numbers in a method name identify random starts. Zero means a measured absence where the count is defined. A missing value in a decision column marks an inapplicable comparison. The outside signal file has only its header because none passed.
