# Reproduce the 0.19.0 growth comparison

This directory in the COPD repository contains the shared results for all three studies. Run from `research/treatment/growth_transfer`. Use Python 3.11 with [ParticleGAN 0.19.0](../current_v17/RELEASE.md), PyTorch 2.14.1, NumPy 1.26.4, pandas 1.5.3, SciPy 1.16.0, scikit-learn 1.4.2, RDKit 2025.09.6 and PyArrow 22.0.0. Use CPU with a single numerical thread. Replay from a checkout containing the plans, earlier labels, source code and tracked predictions. Unset inherited `PYTHONPATH` and use the project virtual environment.

## Quick verification without raw downloads

```sh
set -e
export LUNG="$(cd ../../.. && pwd)"
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES="" PYTHONHASHSEED=0
unset MKL_CBWR
python -B -m unittest test_transfer test_comparable
python -B growth_view.py --check
export MKL_CBWR=COMPATIBLE
python -B comparable_freeze.py --check
python -B comparable_score.py --check
python -B correct_source.py --prepare --check
python -B correct_freeze.py --check
python -B correct_score.py --check
```

Use the native CPU mode for the historical transfer tests, which recalculate their intervals. The new fitted forecasts and uncertainty calculations used MKL compatibility mode. The score replay verifies the two manifests and rebuilds probability errors, order, hits, missing outcomes, common-family intervals and calibration from the saved observations. The training control and example checks read no evaluation responses. For the public page use `python -B growth_view.py` to refresh, then check the common report with `python -B ../../build.py --check`.

## Start with the raw growth studies

Use the [historical raw-data instructions](REPLAY.md) for NCI2, CACHE, PRISM, TARGETS, BRIDGE and the three repository paths. The working folder GROW can be private scratch space. A new invocation without `--check` writes results. Keep the older 16 predictions and earlier training checksums available for regression tests.

```sh
set -e
export GROW="$(mktemp -d)"
export MKL_CBWR=COMPATIBLE
for series in 2 1; do
    python -B comparable_data.py "$series" --check
    python -B comparable_cells.py --prepare "$series"
done
python -B comparable_cells.py --build --check
python -B comparable_targets.py --check
for panel in earlier distinct matched disjoint; do
    python -B comparable_inputs.py "$panel" --check
done
python -B comparable_half.py --prepare --check
python -B comparable_search.py --control --check --refit
python -B comparable_search.py --worker 0 1 --check
python -B comparable_half.py --worker 0 1 --check
python -B comparable_freeze.py --check
for series in 2 1; do
    python -B comparable_outcomes.py --series "$series" --check
done
python -B comparable_outcomes.py --check
python -B comparable_score.py --check
python -B correct_source.py --prepare --check
python -B correct_source.py --worker 0 1 --check
python -B correct_freeze.py --check
python -B correct_score.py --check
```

The worker arguments are a zero-based partition number and total partitions. For the original eight v17 searches, run the four-by-two loop in [REPLAY.md](REPLAY.md) with 0.19.0. Those checks include the archived order diagnostic, and deliberately retain the two numerical failures. In the new comparison the artificial control has four fits, the original and fitted examples have 60 runs in total and the source fix reruns 28. All use two seeds. CellGemma features here are reused from the [older assay workflow](MODELS.md).

## Read the results

* [Initial prediction inputs](comparable/lock.json) and [correction](comparable/source/lock.json). Check every held family and study role in [families.csv](families.csv). The full data fractions have 1,505 masked questions and the shared cell split 539. A model trained with either half of the Sanger data only predicts the other half. The two-half probability average against the whole-panel assay is a secondary diagnostic.
* For the initial training set read [the original weights](comparable/predictions/weights.csv). Use [the corrected weights](comparable/source/predictions/weights.csv) for matched, disjoint and cell split models. The [input audit](comparable/source/audit.csv) reports absolute changes to the single source predictor. The unaffected scores are reused. [Shared warnings](comparable/source/results/shared.csv) require the very same drug, amounts and protocol.
* [Scores](comparable/source/results/scores.csv.gz) report confirmed hits in ten, average precision and Brier error. Each medicine has equal total weight among its observed concentrations. `all` is primary and `within` requires both amounts below or equal to the estimated free peak. `A` and `B` identify held cell groups. `two-way` averages their per-drug errors before drawing families. Lower errors are better. For the highest concentration and lowest original median, use rank metrics only.
* [Calibration](comparable/source/results/calibration.csv.gz) uses five equal-width probability bins. The [comparison file](comparable/source/results/comparisons.csv.gz) gives the first strategy minus its reference. The 95% intervals use 10,000 draws with replacement of whole families and fixed scores. They do not include fit uncertainty. `pass` in the round files means we found a growth warning, never a successful treatment.
* The [162 proposals](../measurement_plan/expanded/support.csv) have a different denominator. In [by_question.csv](comparable/results/by_question.csv) `direct_open` preserves the earlier gene result, `earlier_warning` marks previously concerning growth readings, `under_peak` preserves earlier two-level growth support within the study limit, and `review` adds any low panel or matched individual-line reading found here. `rechecked` counts a second look among the still-open pairs with a complete, in-range panel in the present archives. The same archive may have contributed to the earlier decision. `both_lower` checks the stricter reference. Unknown assays or missing tissue measurements cannot rule out harm. Keep [earlier checks in other cells](../outside_growth/RESULTS.md) separate.
