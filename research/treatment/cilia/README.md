# Can a model recognize maturing airways?

**[The fixed model recognized maturing cells in 12 of 12 people, up from 4.](../current_v17/CILIA.md)** With the same CellGemma forecasts, it chose the higher percentage of ciliated cells 3 times out of 4. A simple average tied it. The lower concentration had the higher percentage every time.

## Earlier paired study

**Use the measured paired change as a cell-state reference.** It predicted differentiation about as well as two separately trained ParticleGAN models. The shared conditional model produced almost no change. None of the clinical comparisons supports using these scores to choose a treatment for COPD.

In a [four-compound comparison](model/README.md), the primary ParticleGAN and CellGemma rule chose a high exposure associated with structural disruption three times. The lower exposure had the higher ciliated fraction in all four pairs.

[Shareable methods note](share.md) · [Design](PROTOCOL.md) · [Second cohort and target expression](TARGETS.md) · [Patient transfer](TRANSFER.md) · [Concentration choices](model/README.md)

![The paired mean and separate models agree on all donor directions. The shared fit has almost the same error as predicting zero.](transfer.png)

## Test before using any intervention

The training pairs include six end-stage COPD explants and six healthy control donors, with basal cells and differentiated cultures from the same person. The four matched folds hold out one to four people at a time. We kept the earlier [basal prompt assignments](../basal/PROTOCOL.md), including a fold whose two prompt donors lack differentiated measurements. Each person in the 12 paired samples contributes once to the held test. [Donor splits](folds.csv)

* **One shared model failed the control.** We used the same ParticleGAN 0.18.0 implementation, ALZ Unified v17 settings and categorical penalty, changing the label to cell state. At 3,000 updates the reconstructed change was just 0.0016–0.0052% of the mean training change across folds. Averaging support values in double precision instead changed the estimates by less than 0.03% of their own size. The two seeds disagreed on direction in two folds. At 750 updates an average across folds pointed the right way in both external lung datasets. It still missed eight of twelve held culture directions within their matched folds. We retain the final step as primary.
* **Separating the models recovered the difference.** After seeing the initial results we [specified](SEPARATE_PLAN.md) two disjoint networks, each trained for 1,500 steps per seed. They share initial conditions and each receives one cell state. They use more parameters at the same total update count. Between-seed cosines exceeded 0.998 in all four full fits. We cannot isolate the contribution of parameters, shared weights, batch order or prior updates from this comparison. [Seed and precision checks](seed_diagnostics.csv)
* **The measured baseline still wins on error.** At six, eight and all eligible training pairs, direct mean squared errors were 0.1466, 0.1440 and 0.1427 across 23,623 RNA measurements per held donor. The separate estimates gave 0.1476, 0.1453 and 0.1430 respectively. The `limit=12` label means all available training pairs, eight to eleven depending on the fold. Eight and full coincide for two folds. The projected empirical mean also achieved 0.1427. The mean difference between the states was large and the donor variation in that difference comparatively small.
* **Direction travels across data sources.** The direct and separate scores were higher in ciliated than basal cells in 13 of 13 eligible Adams donors and all 14 Rustam donors, including controls. Both were higher in ciliated than club cells in 12 of 12 comparisons. FOXJ1 alone had all the same signs. The direct and separate scores ordered 89.7% of time pairs in three other donors. FOXJ1 ordered 90.4%. The time pairs are correlated. The mean atlas cosine difference for separate minus direct was −0.00042 (95% donor bootstrap −0.00054 to −0.00030). The numerical difference is tiny, and the [requirement for an advantage](PROTOCOL.md) failed.

[All methods](summary.csv) · [Time courses](time.csv) · [Held and external donors](validation.csv) · [Separate fits](separate_metrics.csv) · [Separate donors](separate_donors.csv). The public arrays were normalized upstream. We cannot undo shared processing. Cell labels and sampling sites differ between sources.

## What changed in the treatment comparisons?

**Quercetin.** The measured change at nominal 1 µM projected positively onto the paired mean in all eight donors. Reprocessing identical vehicle files gave four positive projections among seven. On the conditional model the latter control was positive in all seven. The [plate-column problem](../basal/checks/README.md) remains. At 8,192 tokens, the CellGemma response for quercetin ranked fifth among eight against the paired mean and third on the failed shared model. The [measured barrier effect](../basal/function/README.md) remains the reason to keep quercetin as a comparator. [Known outcomes](quercetin.csv) · [Processing check](processing.csv) · [Marker shifts](quercetin_genes.csv) · [Ranks](diagnostic.csv)

**Future lung function.** In [134 people with smoking exposure](../decline/DATA.md), we trained on the other participants and compared predictions for the 49 with COPD across ten repeated splits. Clinical regression alone gave a root mean squared error of 46.81 mL/year. Adding the joint ParticleGAN direction yielded 47.27 and the direct change 47.43. FOXJ1 alone added to clinical features gave 46.49, a 1.4% reduction in squared error (95% participant interval −4.5% to +5.6%). The comparison with separate fits was specified after these results and is limited to the culture and cell-type checks. [Held errors](clinical_error.csv) · [Paired gains](clinical_difference.csv) · [Training coefficients](clinical_folds.csv)

**Treatment in people.** In [GLUCOLD](../decline/FOLLOWUP.md), 37 people on fluticasone and 16 on placebo had both required biopsies. Change at six months favored the differentiation direction by 0.81 baseline standard deviations under the direct mean (95% interval −0.01 to +1.62). That direction on the shared model gave −1.10 (−1.81 to −0.42). The latter fails the cell-state test and is very small before standardization. No comparison met the multiplicity criterion across 35 tests. The biopsy measurements are a mixture of cell types and the smoking fields are missing. We cannot link the RNA to the separate [clinical trajectories](../decline/glucold/README.md). [Every contrast](biopsies.csv) · [Decision](transfer_decision.csv)

## Reproduction

Use Python 3.11 with [the shared packages](../requirements.txt) and a second environment with [the Census packages](census-requirements.txt). Run from this directory. Set `LAB` to a directory outside the repository with the [basal matrix and GPL17692 mapping](../basal/README.md#replay). Put the [time series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5264/matrix/GSE5264_series_matrix.txt.gz) and [GPL570 annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) in `$LAB/cilia` with the original filenames. Set `RAW` to the directory with the four GSE136831 supplementary files and Adams smoking table listed in [sources.json](../../../data/sources.json), using the local names there. Set `CENSUS_PY` to the Python executable in the second environment.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B atlas_cells.py "$RAW" "$LAB/cilia"
"$CENSUS_PY" -B distal.py "$LAB/cilia"
python -B target_check.py "$LAB"
python -B -m unittest test_cilia
```

[Aggregate file digests and Census citation](counts.json) · [Census donor counts](rustam_subjects.csv) · [Frozen depth rules](DEPTH.md). The first extractor streams the complete triplet table. The second uses all 13,825 eligible cells from 14 donors in the fixed [Rustam dataset](https://cellxgene.cziscience.com/collections/4f30b962-d49b-4624-a233-64f048cf8632). Both save counts locally. Grouping, normalization and uncertainty estimates use donors as units.

Run these additional steps with the same `LAB`. The [decline data](../decline/DATA.md), [bronchial biopsy inputs](../bronchial/README.md#audit-and-replay), [quercetin matrix](../basal/README.md#replay) and scikit-learn 1.4.2 are needed for transfer. Each command checks the saved files. Use a fresh checkout without the two fit directories and add `--train` to the two model scripts to retrain from scratch. [The four-compound protocol](model/README.md) uses the same saved directions.

```sh
python -B paired_model.py "$LAB"
python -B validate.py "$LAB"
python -B quercetin.py "$LAB"
python -B transfer.py "$LAB"
python -B separated.py "$LAB"
python -B figure.py
python -B -m unittest test_cilia test_transfer
```

The scripts verify training-only preprocessing, exact model replay, arithmetic of detection probabilities, label isolation and agreement of the shrinkage formula with the held prediction solver.
