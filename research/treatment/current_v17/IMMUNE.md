# We recognized azithromycin in immune cells. Did that fix the COPD result?

**No.** The model recognized the drug in cells from all six people in our first lab comparison. A simple average tied it. In sputum from 24 people with COPD, we could not confidently tell the prediction for azithromycin from a steroid's. We would keep this as a test of the model. It should not decide which medicines to drop.

![All six lab samples matched the drug. The match in sputum was +.021, changing to −.014 when we accounted for the chip. The 95% intervals for each comparison include zero.](../../../docs/immune-match.svg)

## What we changed

Our [first attempt](MATCHED.md) used cells from the lining of the airway. Sputum contains a mixture of cells. We found a separate [human experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6451869/) that measured azithromycin in immune cells called macrophages on the same type of chip as the [COPD study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119314). The same donors also provided cells for a steroid comparison. This let us ask whether we could recognize the specific drug.

We compared the directions of changes in gene activity. Positive means they moved together, negative means they moved apart. The trial score compares the 12-week change in 11 people on azithromycin with 13 on placebo. These numbers do not measure fewer flare-ups, easier breathing or safety. For why this matters for a medicine with clinical evidence, see [the earlier check](MATCHED.md#why-this-matters-for-finding-treatments).

| ParticleGAN comparison in sputum | Score | 95% interval | Two-sided p |
|---|---:|---:|---:|
| Match to immune cells | +.021 | −.041 to +.063 | .58 |
| Improvement over lining cells | +.074 | −.039 to +.119 | .28 |
| Lead over methylprednisolone in the same cells | +.011 | −.082 to +.108 | .88 |
| Lead over budesonide in lining cells | +.015 | −.052 to +.078 | .75 |

**Why we’re uncertain.** The airway match was −.053. Using immune cells changed the sign. But gene activity in the placebo group also moved in the predicted direction. Comparing treatments within each measurement chip gave a match of −.014. Leaving out one person or one immune-cell donor at a time could change which drug scored higher. Blood gave a match of +.043, shrinking to +.014 after the chip check. It did not reliably distinguish the two drugs either.

## The missing data we could recover

Both labs used the same array design but released different measurements. Of our 16,619 planned genes, four were absent from the immune-cell file **even before normalization**. The [original test](IMMUNE_PLAN.md) needed every gene. We [specified the narrower comparisons](IMMUNE_ALIGNMENT.md) before scoring. We did not substitute values for the missing genes.

| Same sample, different selection of measurements | Available | ParticleGAN | Direct average |
|---|---:|---:|---:|
| Genes shared with the earlier test | 16,615 | +.021 | +.020 |
| Genes with exactly the same contributing probes | 16,608 | +.021 | +.020 |
| All shared genes on these arrays | 20,532 | +.023 | +.022 |
| Identical probes without grouping by gene | 47,195 | — | +.022 |

Every interval in this table includes zero. The earlier airway match changed by less than .001 when we restricted both forecasts to the common genes. That rules out those four genes as the explanation for the change. The two labs used different times, active amounts and cells, so we cannot attribute it to cell type alone.

## Where the model helped

We trained on one donor group at a time. We kept both drug results and the control from the test donor out of the fit. To count as correct the drug's predicted change had to be closer to the observed change than the other drug's prediction. Each method got six of six for both drugs in both groups. These are 12 people total. Neither group was a COPD cohort.

| Azithromycin in the lab | ParticleGAN error | Direct mean | Compressed mean | Predict no change |
|---|---:|---:|---:|---:|
| Six people without cystic fibrosis | **.01219** | .01232 | .01233 | .03169 |
| Six people with cystic fibrosis, separate check | .01265 | .01233 | **.01231** | .02511 |

Smaller error is better. ParticleGAN edged both comparisons in the first group. That advantage did not repeat in the second. Increasing the training set from one donor to five brought the first group's direct error from .02053 down to .01232. The two groups' predicted drug responses were quite similar to each other (+.906). Both were much less certain in patients. In the primary donor group the gain over averaging for the match in people was +.0006 (−.0004 to +.0014).

The lab read the response after 24 hours at nominal 30 µM azithromycin or 100 nM methylprednisolone in blood-derived immune cells with a prior inflammatory stimulus. Neither experiment supplies the corresponding active concentration in the patient samples or a test of tissue recovery. The next informative data would link person-level cell proportions and exposure to a functional result in people with COPD.

## Check the analysis

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21, [mixed labels](LABELS.md) and [the same donor-held-out training settings](MATCHED_PLAN.md). [The lab predictions were saved first.](https://github.com/difflabai/copd-perturb-gan/commit/816fdf8210d1288bc70e30b6e5f89aa5a6b0091f) We [corrected how we displayed the counts](https://github.com/difflabai/copd-perturb-gan/commit/93acfe8f06b395f41715ede057008877f1297869) without changing predictions. Intervals resample trial participants 5,000 times with lab fits fixed. Allocation tests check all 2,496,144 assignments for the primary sputum comparison.

[Lab readings](immune/summary.csv) · [All 848 comparisons](immune/trial.csv) · [Change from earlier airway scores](immune/changes.csv) · [Leave one donor out](immune/donor.csv) · [Decision](immune/decision.json)

Follow [the matched-study setup](MATCHED.md#reproduce). Put the [immune matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE100nnn/GSE100521/matrix/GSE100521_series_matrix.txt.gz) and [two original probe files](IMMUNE_ALIGNMENT.md) in `MM` outside Git. Run here.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export PYTHONPATH=..:../trial_effects
python -B immune_fit.py "$MM" "$AZ" "$DISARM" --prepare --check
python -B immune_fit.py "$MM" "$AZ" "$DISARM" --check
python -B immune_fit.py "$MM" "$AZ" "$DISARM" --lock --check
python -B immune_predict.py "$MM" "$AZ" "$DISARM" --check
python -B immune_trial.py "$MM" "$AZ" "$DISARM" "$MED" --check
python -B immune_chart.py --check
python -B -m unittest test_immune
```
