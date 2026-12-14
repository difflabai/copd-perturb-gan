# A treatment difference in GLUCOLD, with little added value from predicting who benefits

**Keep the average effect as a comparison for slowing FEV1 loss. Do not use these models to choose patients.** We reanalyzed the [public three-visit data](https://doi.org/10.1371/journal.pone.0143793.s004) from a [randomized fluticasone study](https://doi.org/10.1371/journal.pone.0143793) in moderate to severe COPD. This selected sample of 50 met an adherence criterion after randomization. We knew the published results before [specifying these tests](PROTOCOL.md) at `facf161`.

## How much function was retained?

Post-bronchodilator FEV1 measures the air exhaled in the first second. Positive treatment contrasts below mean a more favorable change with fluticasone. The last row is an annual rate over two years. Each comparison uses the people with both measurements for that period.

| Period | Fluticasone, mean change (n) | Placebo, mean change (n) | Adjusted difference, 95% interval |
| --- | ---: | ---: | ---: |
| Baseline to 30 months | −25 mL (22) | −165 mL (20) | +150 mL (−3 to +302) |
| Baseline to 6 months | +8 mL (26) | 0 mL (21) | +7 mL (−114 to +127) |
| Month 6 to 30 | −9 mL/year (22) | −86 mL/year (20) | +71 mL/year (−14 to +157) |

The observed 30-month difference was +140 mL (HC3 interval +5 to +276, permutation P 0.040). Accounting for baseline FEV1, smoking history, age and sex widened the interval across zero. The adjusted estimate stayed positive after each individual omission (+113 to +178 mL). Both 30-month group means fell. That pattern is compatible with slowing loss. It does not show lung repair.

Four of 26 treated participants and four of 24 placebo participants lacked a month 30 measurement. If their respective changes were 250 mL below and 250 mL above their observed group means, the full-group unadjusted difference would shrink to +60 mL. Opposing shifts of about 438 mL erase it. These assumptions are untestable here. The permutation reference assumes exchangeability after selection and missingness.

[Visits and denominators](visits.csv) · [Estimates and omissions](effects.csv) · [Missing observations](missing.csv)

## Does a model identify a subgroup?

The reported tendency toward more benefit with fewer pack-years was weak in this analysis. The adjusted estimated difference in treatment effect per additional ten pack-years was −24 mL (−129 to +81). The interaction changed sign under a single omission. Using the median instead gave +64 mL for lower versus higher smoking exposure (−243 to +370). This change-score analysis differs from the authors’ repeated-measures analysis. [Smoking strata](strata.csv)

| Prediction for another participant at 30 months | RMSE in mL | RMSE for a held treated–placebo pair, mL |
| --- | ---: | ---: |
| Mean for the training arm | 225 | 309 |
| Adjusted clinical regression | 241 | 332 |
| Regularized model with constant treatment effect | 231 | 315 |
| Same model with pack-year interaction | 233 | 318 |
| Same model with all interactions | 233 | 320 |

**Arm means gave the smallest error.** In 20 repeated four-fold comparisons, adding all treatment interactions increased squared error by 2.36% versus the same model with a constant effect. Gains were −7.7%, −6.7% and −2.4% with half, three quarters and all training rows. Only 8 of 20 full-training splits and 3 of 42 participant omissions favored interactions. A participant bootstrap of the fixed held-out errors gave a 95% interval of −17.1% to +8.8% for the gain. This omits uncertainty from refitting. Neither folds nor pairs are independent participants. Predicting observed responses cannot reveal both potential outcomes for any person.

[All comparators and learning curves](prediction.csv) · [Repeated splits](splits.csv) · [Decision rule results](decision.csv)

## What is missing?

There is no shared exact study ID between the S1 table and [the public bronchial RNA series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221). We did not infer links using demographics or visit order. The [RNA score](../FOLLOWUP.md) still requires validation by researchers with authorized linkage or an independent cohort. Follow-up symptoms, activity, exacerbations and harms are absent here. These data cannot determine a net treatment benefit or guide prescribing.

## Reproduce

Use Python 3.11 and the [treatment environment](../../requirements.txt) with xlrd 2.0.1. From this folder, download the original [spreadsheet](https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0143793.s004) to a local file and set `RCT` to its path. The script checks its SHA-256 digest. The project exports aggregates only.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest test_interaction
python -B clinical.py "$RCT"
python -B interaction.py "$RCT"
```
