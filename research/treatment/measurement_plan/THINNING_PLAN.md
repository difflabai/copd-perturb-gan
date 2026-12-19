# Why did the lung result fall to chance?

19 December 2026. We know the medicine outcomes and have seen the [plate check](BATCH_PLAN.md). The original fitted searches went from about 55% correct to about 50% in COPD. Two large groups lost most development rows or most matched training comparisons. This is a retrospective diagnosis. There is no fresh medicine test and no change to the treatment list.

## Control how much training information is removed

Keep all six evaluation groups and the original plate masks in each of three diseases. Never move a drug family across folds. All evaluations use the same test questions. Compare removing all shared prefixes against the following **random training omissions**, repeated with NumPy default_rng seeds 20261219, 20261220 and 20261221. Use one generator per disease, control and seed. Iterate the six test groups in numeric order, and training strata in sorted order, preserving input order within strata unless specified. Permute booleans including ties. Do not choose among draws.

* **Amount**. For each development fold and numeric concentration shuffle the plate rule's keep flags. This fixes the count at each concentration and the training row budget. It can break two-dose observations on a drug. Count the actual matched questions left in each stage.
* **Together**. For each fold and exact set of available concentrations, put the parents in key order. Shuffle the rows of the matrix of keep flags, one parent per row in ascending concentration order. This also preserves all within-parent concentration combinations and their frequencies. A parent with a unique schedule cannot move. Report how many rows changed and whether this control restored any shared measurements. This comparison still allows differences in cell lines, available chemical families and usable training pairs.

For every condition report changed keep flags, reinstated rows with a test prefix, per-stage family and comparison counts and supported test coverage. Check that dose counts by fold are identical and that the second approach preserves the whole sets. Too little randomization, lack of support and fewer relevant training pairs can all make this inconclusive.

## Refit and compare

Refit the CellGemma readouts, the regression rules, the original direct pair fit and **both** released ParticleGAN 0.19.0 Unified v21 linear searches from the original fitted examples as in the plate study. Keep all controls for that construction. Skip the corrected examples here. Do not retune. Verify and freeze all forecasts before scoring this comparison. Keep failures and report coverage for each draw. Preserve the plate rule's handling of unsupported groups.

Score the primary original predictions from the full data, the exclusions and each random draw on common questions. Give each repetition equal weight, not extra votes to the families within it. Report the individual draws and their mean, both seeds, the original direct fit, the CellGemma average and simple regressions. Also give each family pair one vote. Use the original paired family resampling for the difference from plate exclusion and full data on common questions. Do not treat repeats as new observations. These intervals hold the draws and fits fixed. Do not infer a causal plate effect. They cannot separate study, chemistry or other covariates tied to a plate.

Call the loss larger than random thinning only if both seeds' mean differences favor both random controls over the exclusions, with positive lower 95% paired limits, each draw above exclusion for its corresponding seed, all questions scored, at least 30 test families and some restored overlap in every group of each draw. Otherwise leave the cause unresolved. No control can restore the study's independence or prove that a drug works.
