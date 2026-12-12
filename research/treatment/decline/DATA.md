# Data and replay

* [GSE37147](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE37147) provides the [RMA-normalized bronchial brushings](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE37nnn/GSE37147/matrix/GSE37147_series_matrix.txt.gz) and estimated FEV1 slopes. Use the latter file unchanged. [The longitudinal publication](https://thorax.bmj.com/content/77/1/31) explains follow-up, exclusions and estimation of slopes. The upstream array normalization did not use our folds. The table lacks a separate raw baseline FEV1 volume, slope uncertainty, follow-up irregularity and a record of each person's later smoking behavior. Use available baseline percent predicted and the FEV1/FVC ratio. Age and spirometry are rounded in the published matrix.
* The platform uses Entrez identifiers with the suffix `_at`. We aligned 19,220 of 19,793 probes to unique approved gene symbols in the [HGNC complete set](https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt) as downloaded on 12 December 2026. [HGNC license](https://www.genenames.org/about/license/) · [Dictionary](mapping.csv). The dictionary is sufficient for a replay. To rebuild the dictionary itself place the exact HGNC snapshot next to the GEO file and pass `--write` to the first command. A new download may have changed.
* We retain all 134 participants with follow-up slopes, one row per person, all flagged as usable. Conversion of L per year to mL per year reproduces the published mean and standard deviation. [Cohort summaries](sample.csv) · [Available panel genes](panels.csv) · [Direction overlap](coverage.csv). Eight missing pack-year values are imputed at the training median with a missingness indicator. All severity and smoking strata use baseline information only.
* We use the prior unit directions from the frozen [alveolar](../current_v17/SEPARATE.md) and [basal](../basal/PROTOCOL.md) fits. Each score is the projection of log-scale RNA on a fold and seed average, restricted to shared symbols. MUC5AC has no match on this array. We also keep the original seven artificial drug alternatives to quercetin from the [basal design](../basal/PROTOCOL.md). These are forecasts for a culture.

## Reproduction

Install the [research dependencies](../requirements.txt) and scikit-learn 1.4.2. Put the GEO file in `$DATA`. Run from this directory. No individual clinical data or participant keys are written by the commands below.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B participants.py "$DATA"
python -B -m unittest test_prognosis test_therapy
python -B prognosis.py "$DATA"
python -B therapy.py "$DATA"
# To replay all three comparisons, put the basal data in this folder too.
python -B therapy.py "$DATA" --full
```

The tests include hiding evaluation labels from the entire model selection step, solving the ridge systems a second way and checking that the exported weights reproduce the effect of a perturbation on a held-out sample with clinical predictors fixed.

The full comparison uses the [two basal GEO matrices and GPL17692](../basal/README.md#replay), both lengths of the frozen forecasts and the measured treatment change. Keep those expression files in the same folder as the longitudinal inputs. The script checks the shorter results first.
