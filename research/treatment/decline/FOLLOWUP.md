# Which signal might transfer?

**The [further concentration test](https://github.com/difflabai/osteoporosis-perturb-gan/blob/c49c502/research/treatment/genistein/model/README.md) failed.** The direct and ParticleGAN airway scores missed the quercetin control. In a separate assay the model recovered just one measured concentration out of four.

**Check the signed scores against independent individual slopes, especially in former smokers with COPD.** We see some predictive information within this cohort. Its portability is uncertain. Reversing the observed expression signature is not a demonstrated route to changing disease. [Follow-up design](REPLICATION.md)

## How stable is the short panel?

The 100 genes were chosen anew in every outer and inner training set. Across 50 outer fits 626 genes appeared at least once. Pairs of selections shared 48 genes on average. Only six appeared in all 50 fits. These are linked to the same data and should not be interpreted as six independent discoveries. [Selection frequencies](selection.csv) · [Overlap](overlap.csv)

The secondary model reduced mean squared error by 9.4% against clinical linear regression and 4.0% against the clinical forest. The lower ends of both participant-resampling intervals were negative. In the COPD subset the corresponding gains were 3.1% and 9.8%. No one deletion reversed the overall gain over the forest. In 199 clinical residual permutations, none reached the observed advantage over clinical linear regression. The test repeated the gene selection and shrinkage search within each training fold and treated this specific panel method as fixed. We had already seen its result when we chose it for this extra analysis. [Paired changes](top100_paired.csv) · [Recomputed null](top100_null.csv)

**Smoking history mattered.** Root mean squared error in mL/year under [complete group holdout](extrapolation.csv) was as follows. The defining covariate drops out because it cannot vary in training. The comparison is within one cohort and one set of arrays.

| Training → evaluation | People in evaluation | Clinical linear | Clinical forest | Full RNA | Selected RNA |
| --- | ---: | ---: | ---: | ---: | ---: |
| Without COPD → COPD | 49 | 45.70 | 49.50 | 43.88 | 43.54 |
| COPD → without COPD | 85 | 54.89 | 47.66 | 53.15 | 52.82 |
| Former → current smokers | 59 | 48.00 | 46.69 | 50.31 | 48.54 |
| Current → former smokers | 75 | 45.32 | 45.07 | 49.13 | 53.83 |

## What happened in treated people?

We applied the two sets of average coefficients to biopsies from the [randomized GLUCOLD study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221). At six months, baseline-adjusted shifts favored fluticasone alone over placebo. Estimates were imprecise. Only 37 active and 16 placebo participants had paired biopsies. We used the standard deviation of the score before treatment among complete pairs as the unit. This tracks an RNA pattern, without assigning any expected change in airflow.

| Six-month placebo-adjusted RNA change | Full RNA | Selected RNA |
| --- | ---: | ---: |
| Estimate | +0.46 | +0.50 |
| 95% resampling interval | −0.19 to +1.06 | −0.12 to +1.09 |
| Raw permutation P | 0.112 | 0.094 |
| Adjusted for starting score | +0.59 | +0.57 |
| Range omitting each participant | +0.36 to +0.61 | +0.40 to +0.65 |
| After omitting the largest gene contributor | +0.45 | +0.45 |

Among archived participants in the relevant arms, 10 active and 7 placebo records lacked at least one of the required biopsies. Giving the missing observations mean changes one baseline SD less favorable on treatment and one SD more favorable on placebo would reverse both estimates. Smoking histories are absent from the public biopsy matrix. The combination with salmeterol changed direction at 30 months. None of the 14 model and study comparisons survived Holm correction. These endpoints overlap. We did not interpret secondary results as independent trials. [All checks](transfer.csv) · [Largest contributors](components.csv)

The [original longitudinal study](https://thorax.bmj.com/content/77/1/31) related its own signature to follow-up slopes in GLUCOLD. The public biopsy matrix omits those individual slopes, preventing the same test of our new scores. The two acute comparisons use [11 healthy men](../bronchial/README.md) and every possible paired sign allocation.

## What should we keep for functional comparisons?

**Keep quercetin as the functional reference and withdraw the ranking advantage for genistein.** The [barrier evidence](../basal/function/README.md) addresses an outcome the prediction failed to recover. Genistein passed the [one-donor growth threshold](../airway/README.md) at 5 µM. It ranked second on the average full RNA weights using short predictions and first on [measured LINCS](connections.csv), with small cosines of +0.0028 and +0.0090. In the [8,192-token comparison](long_connections.csv) it ranked last on the full RNA weights and third on the small panel. The [50 overlapping fits](long_summary.csv) put genistein first zero times, down from 17 in the short comparison. The [separate concentration test](https://github.com/difflabai/osteoporosis-perturb-gan/blob/549bcca/research/treatment/genistein/model/README.md) also failed its short-run control checks. These results give no basis to expect better barrier function or clearance.

The [measured culture response](culture_summary.csv) to quercetin agreed with the direction predicting slower decline in only 10 of 50 tuned fits and 8 of 50 with fixed regularization. The mean cosines were −0.0126 and −0.0171 across 15,790 shared genes. The culture and longitudinal cohorts have different donors, severity and cell composition. A short treatment measurement cannot establish any change in annual lung function. No individual prescription follows from these projections.

Resveratrol dropped from first of eight with short CellGemma responses to sixth of seven measured responses on full RNA. It ranked last of four in the lung subset. Our [main report](README.md) describes the clinical concern. Neither compound has established benefit for these patients in this analysis.

## Replay

Follow the [input instructions](DATA.md). Include the [biopsy analysis inputs](../bronchial/download.py) in the same directory.

```sh
python -B -m unittest test_followup
python -B reduction.py "$DATA"
python -B biopsy.py "$DATA"
python -B connections.py
python -B connections.py --long
```

**Clinical follow-up.** [The three-visit GLUCOLD comparison](glucold/README.md) has no exact common ID with the biopsy release. In the subset observed at 30 months, both arms lost lung function, with less loss on fluticasone. Prediction with treatment interactions failed to beat the simple arm means.
