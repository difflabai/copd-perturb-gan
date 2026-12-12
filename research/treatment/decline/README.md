# Can an airway sample predict later loss of lung function?

**There is a signal worth testing in another cohort. There is no reliable treatment ranking yet.** In 134 people with prior smoking exposure, adding baseline airway RNA to a linear clinical model reduced held-out squared error by 5.6%. Against a random forest trained on the same clinical data, the gain shrank to 0.05%. A second approach using 100 genes chosen afresh in each training fold did better on average. Most of its improvement over linear regression was among participants without COPD.

## Who was tested?

The [original cohort](https://thorax.bmj.com/content/77/1/31) includes 49 people with COPD and 85 without. There were 59 current smokers and 75 former smokers. The mean subsequent FEV1 slope was −33.72 mL/year, with standard deviation 47.78. The authors estimated each slope over at least four years. The precision of an individual slope varies. We used baseline measurements only for prediction. We excluded the published list of 171 associated genes as a preset feature set because it was selected on these same outcomes.

[Fixed protocol](PROTOCOL.md) · [Cohort summaries](sample.csv) · [Data and code](DATA.md)

## How well did it work?

Each participant was held out once per repeat, ten times. A second split within training participants chose the amount of shrinkage, including the option of omitting RNA. Errors are in mL/year. Rank correlations use the average of a person's held-out predictions. All methods had access to the same clinical variables except the mean-only reference.

| Predictor | RMSE, all | MAE, all | Rank correlation, all | RMSE, COPD only |
| --- | ---: | ---: | ---: | ---: |
| Training mean | 47.98 | 36.20 | — | 50.12 |
| Linear clinical model | 47.92 | 37.48 | 0.191 | 46.81 |
| Clinical ridge regression | 46.73 | 36.07 | 0.164 | 47.00 |
| Clinical random forest | 46.57 | 36.32 | 0.236 | 48.52 |
| Clinical linear model plus 19,220 transcripts | 46.56 | 35.77 | 0.285 | 46.27 |
| Clinical linear model plus 100 selected transcripts | 45.62 | 35.18 | 0.334 | 46.08 |

[All held-out comparisons](performance.csv) · [Repeat variation](repeats.csv) · [Paired differences](paired.csv) · [Learning curves](learning.csv) · [Shrinkage choices](choices.csv)

The full model beat linear regression in all 10 repeats. This increase in accuracy exceeded all 199 [shuffled comparisons](permutations.csv) (P = 0.005 including the observed arrangement). Its paired mean squared error reduction was 129 with a participant resampling interval of −62 to +321. The randomization check asks how surprising the fitted gain is under a clinical-only null. The wide paired interval shows how much the size of that gain depends on the participants. Both condition on the available study. The [primary test failed](decision.csv) because the lower limit crossed zero and the improvement over the stronger clinical baselines fell short of 5%.

**The models trained on diagnosis did not improve prognosis.** Each of the two measured directions and four ParticleGAN 0.18.0 Unified v17 directions raised the RMSE of the linear model. Adding all six yielded 48.49 mL/year. Adding the ten available markers out of eleven gave 48.24. The eight-gene target panel gave 47.68. All three panels did worse than a clinical forest. [Which features transferred](coverage.csv) · [Marker coverage](panels.csv)

The clinical outcome has selection, missingness and precision limits. These are published arrays normalized together. Our training-only transformations do not undo that upstream processing. Follow-up required survival and available spirometry, with no incident cancer in this analysis. Prevalent COPD, cumulative exposure, treatment, cessation during follow-up and cell composition may explain part of the observed associations. A useful prognostic signature would still need an independent cohort. Changing one of its genes need not change a person's disease course.

[Stress tests and randomized biopsy comparison](FOLLOWUP.md) · [Private replication question](share.md)

## Treatment decision

**Do not use this score to choose a compound.** In [longer predictions](long_summary.csv) the number of first places for genistein fell from 17 to zero in the 50 tuned fits. Resveratrol was first in 22, with mean cosine +0.0004. The actual [quercetin culture response](culture_summary.csv) agreed with the direction of slower decline in just 10. Keep the [measured barrier endpoint](../basal/function/README.md) as a separate comparison. [Follow-up](FOLLOWUP.md#what-should-we-keep-for-functional-comparisons).

In the [short CellGemma comparison](short_summary.csv), we compared mean basal-cell RNA predictions to each of 50 fitted full-transcriptome directions across 13,922 genes. Resveratrol ranked first in 21 fits, genistein in 17 and quercetin in none. Resveratrol’s mean cosine was +0.0020 and its sign was positive in 32 of 50. The training sets overlap, so those counts indicate sensitivity to split choice. They cannot be used as 50 independent tests. A [randomized COPD study](https://pubmed.ncbi.nlm.nih.gov/31996311/) reported an unexpected loss of lean mass on resveratrol. Its uncertain molecular rank provides no reason to discount that finding. [Weights](mean_weights.csv) · [Fold results](short_folds.csv) · [Next tests](REPLICATION.md)
