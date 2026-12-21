# Reproduce the first-event analysis

The [analysis plan](https://github.com/difflabai/copd-perturb-gan/blob/97746f8/research/treatment/acetylcysteine/PROTOCOL.md) preceded model fitting. [d393215](https://github.com/difflabai/copd-perturb-gan/tree/d393215/research/treatment/acetylcysteine) fixes all forecasts before outcome comparisons. The published aggregate results were known. The later optional inspection callback in `forecast.py` leaves every draw and estimate unchanged.

For the current 0.19.1 model see [the conditional study](CONDITIONAL.md). The following reproduces the original forecasts.

Use the [archived environment](../requirements-0.19.0.txt) plus statsmodels 0.15.0 for the Cox cross-check and all three projects at the 0.19.0 refit. Use the [shared implementation](https://github.com/difflabai/alz-perturb-gan/tree/main/research/treatment/monitoring) on CPU. It checks all three formulation files and ParticleGAN 0.19.0. Keep the public [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM4_ESM.xlsx) and all fitted weights in a local directory outside git. The loader downloads and verifies the workbook. With existing weights, omit the first line containing `--train`. No flags are needed to reproduce and compare the results. With the new release, `--write` refreshes the separate refit log only after matching every original draw and forecast.

```bash
export LUNG=/path/to/copd-perturb-gan BONE=/path/to/osteoporosis-perturb-gan AD=/path/to/alz-perturb-gan
cd "$LUNG/research/treatment/acetylcysteine"
export NAC="$(mktemp -d)" CUDA_VISIBLE_DEVICES=""
export MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B forecast.py --train
python -B forecast.py
python -B events.py
python -B accuracy.py
python -B bounds.py
python -B decoding.py
python -B figure.py
python -B -m unittest discover -p 'test_*.py'
```

The graphic uses Matplotlib 3.10.9 and DejaVu Sans. Font rendering can affect the byte comparison. Results were checked in the pinned environment with PyTorch 2.14.1+cu130. For concurrent training use one command per fold with `--train --fold 0`, 1 and 2, followed by the full replay. The [fit log](fit_checks.csv) records 36 sets of draws from 12 fits. SHA-256 of the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM1_ESM.pdf) is `748f75c3ae9f1602ed78b804ed7ded098b0b5f4b1227ef7d39458e8c342d8cf7`.

## Package check

We reran all 12 fits in an empty private directory. The [0.18.1 log](fit_checks_181.csv) and [0.19.0 log](fit_checks_190.csv) match all original unrounded draw hashes and all 84 aggregate forecasts. The release and training hashes changed because the latter include the wheel and version. An old cache has no release file and must verify the original signed checkpoint. New caches have a release file. Use a fresh directory for new fits. The loader rejects a mix of releases.

## Input checks

* Supplementary Figure 1 records 151 and 161 withdrawals with code 1, agreeing with the study. The three Figure 2 blocks have 464 and 460 records each for NAC and placebo. Rows match only within an endpoint. No shared participant key is inferred. Risk sets use times at least as large as the indicated day. At day 720 of the treated-event comparison the workbook yields 206 and 179, while the print reports 206 and 180. Small discrepancies remain.
* [Unadjusted Cox estimates](hazards.csv) use treatment only, Efron ties and Wald intervals. We also checked them against statsmodels PHReg. The treated-event estimate was 0.853 (0.677–1.074), P = 0.176, versus 0.85 (0.67–1.07), P = 0.159 in the paper. The largest point discrepancy was 0.972 vs 0.95 for severe events. The workbook does not give all analysis inputs. The reported adjusted, overdispersion-corrected rate model is a separate result.
* [Kaplan–Meier risks and risk sets](curves.csv) use all available event times up to day 700. Event indicators at exactly the horizon count for risk, and affect no time before it in the restricted integral. The [reported extremes](contrasts.csv) assign every earlier censoring in one arm either an event or an event-free outcome and the reverse in the other. These are missing-data scenarios, separate from sampling uncertainty. Death cannot be distinguished from other censoring.
* [Arm forecasts](arm_contrasts.csv) and [censoring checks](censoring.csv) use training-arm estimates of the censoring distribution. Censoring exactly at a scoring horizon has zero weight. Model predictions after the last generated time use a flat tail. In [the error table](brier.csv), advantage is other method minus the frozen final model. Only full-size comparisons with the four simple methods count for the pass rule. All 5,000 bootstrap replicates resample whole held people within arm and fold, conditioning on training.
* [Interaction estimates](interactions.csv) divide two subgroup rate ratios. Standard errors come from the span of each reported log interval divided by 3.92, combined in quadrature. Holm controls six comparisons. Rounding, shared adjustment and unavailable covariance limit these tests. We checked numbers against the published figure. We retained the subgroup estimates as printed and flagged the two count mismatches.

## Additional analyses after scoring

* [History](history.csv) multiplies each within-stratum count difference per 100 by the fraction of all 924 people in that stratum. It does not model recurrent-event times. [Bounds](bounds.csv) use the overall numbers and then replace one total at a time with the sum from each inconsistent split. Neither substitution is a proposed correction.
* If there are M moderate episodes, F people with any treated episode and H people with an admission, the number of moderate episodes **after an earlier treated episode** is M − F plus the number whose first treated episode was severe. This gives bounds from max(0, M − F) through M − F + H. With printed totals these are 60–101 on NAC and 107–148 on placebo, a possible difference of −19.24 to −1.49 per 100 people. With 257 in place of 247, the range becomes −17.09 to +0.66. These are arithmetic bounds conditional on the totals, with no allowance for sampling, censoring or different follow-up.
* [The diagnostic](decoding.py) verifies all original draw hashes. In the first check, each synthetic observation contributes its clipped event coordinate as failure weight and the complement as censoring weight at the same time. In the second, event labels use a quantile determined by the overall event proportion in the training rows. Both reuse the same generated arms, days, kernel, folds and held censoring weights. [Alternative curves](alternative.csv) are exploratory.

[Findings](README.md) · [Clarification request](CLARIFICATION.md)
