# A different tissue changed four drug picks. The leading signal reversed in the second study.

**Stop the alveolar ranking here.** Before looking up the trial outcomes we [fixed eight lists](../../rounds/2026-12-12-alveolar-placebo/picks.json) on the same 21 COPD programs. The separate ParticleGAN 0.18.0 model failed the [required RNA check](ALVEOLAR.md). A high hit count in the trial lookup could still occur for drugs sharing the same mechanism.

The basal-cell input included a target for 17 of the 21 drugs. In alveolar type II cells all 21 had a recorded target and 20 had nonzero RNA somewhere in training. PTGDR2, the target mapped to AZD1981, had no positive cells in training. For four drugs with only CHRM3, the change in tissue restored a measurement. All 12 training-study donors had detectable CHRM3. In the external group three of four did. The average prediction for COPD minus control was −0.060 in log-normalized units, against +0.019 measured externally.

The basal and alveolar separate-model lists shared only MEDI-8968. The alveolar model selected exactly the [empirical reconstruction's five](alveolar_scores.csv), including three drugs tied by PDE4D. The held-out changes in PDE4D were −0.065, −0.824 and −1.067 within the original study. In the second study the direction reversed to +0.131, against a predicted −0.739. Differences in people, severity or sampling could contribute. The data cannot tell us which. The model takes no account of agonism or antagonism and cannot establish whether modulating a gene helps.

## Mean squared error on 19 shared, uniquely mapped targets

| Held group | Separate fits | Joint fit | Direct change | Empirical reconstruction | Always zero |
|---|---:|---:|---:|---:|---:|
| Fold 0 · 2 COPD, 2 controls | 0.06418 | 0.00185 | 0.04506 | 0.05631 | 0.00175 |
| Fold 1 · 3 COPD, 1 control | 0.02981 | 0.05888 | 0.03613 | 0.02824 | 0.05808 |
| Fold 2 · 3 COPD, 1 control | 0.02215 | 0.06892 | 0.03762 | 0.02482 | 0.06854 |
| GSE171541 · 2 COPD, 2 controls | 0.07342 | 0.01977 | 0.05546 | 0.07099 | 0.01987 |

On the external study, five of 19 separate predictions agreed in direction, nine disagreed and five had zero on only one side. The joint fit made small predictions with error close to predicting zero. The separate fit beat direct and zero together on two of three internal folds. The [rule](ALVEOLAR.md) required all three and the external study.

[Training contrasts](alveolar_genes.csv) · [Held donors and detection](alveolar_held.csv) · [Errors and direction counts](alveolar_errors.csv) · [GSE173896](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896) · [GSE171541](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171541)

Reproduce using the [current v17 environment](../current_v17/README.md) and the COPD processed data folder containing both cohorts. Set `TRIALS` to the registry cache directory. Neither script reads clinical results. Run `python -B alveolar.py "$PROCESSED"` to reproduce the AT2 predictions and basal comparison. Then run `python -B alveolar_check.py "$PROCESSED"` to reproduce the held results.
