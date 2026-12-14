# Reconstructing the full expression change in airway basal cells

**Keep a simple measured reference.** At the locked final step, separate ParticleGAN fits had 0.9% higher mean squared error than the strongest baseline across 23,623 genes. On genes outside each fold’s 256-gene panel, error was 1.3% higher. Neither generator passed the [test fixed in advance](RECONSTRUCTION.md). [Quercetin test](../basal/PROTOCOL.md)

## How the models compared

We used 16 donors, eight per group. Controls were healthy nonsmokers. COPD tissue came from people with severe disease and a smoking history. These differences need not be consequences of COPD alone. These group comparisons measure disease or maturation. Treatment response requires a separate observation.

| Method | All genes, MSE | Outside panel, MSE | Cosine | AUC |
| --- | ---: | ---: | ---: | ---: |
| Direct mean | 0.10873 | 0.099736 | 0.615 | 1.000 |
| Direct with shrinkage | 0.10878 | 0.099263 | 0.615 | 1.000 |
| Mean in eight components | 0.10863 | 0.099628 | 0.615 | 1.000 |
| Components with shrinkage | 0.10846 | 0.099016 | 0.615 | 1.000 |
| Zero | 0.16030 | 0.14158 | – | 0.500 |
| Conditional generator | 0.16030 | 0.14157 | 0.126 | 0.563 |
| Separate generators | 0.10941 | 0.10029 | 0.619 | 1.000 |

MSE measures squared error of the group contrast per gene in this study's expression units. Absolute values cannot be compared across tissues. Cosine and AUC use all genes. AUC gives the fraction of held case–reference or late–early pairs ordered by the dot product with the predicted contrast, with half credit for ties. Each metric averages over folds. We compared to the best of five prespecified simple alternatives separately for each set of genes. This is a stringent descriptive comparison on the same folds. It does not validate choosing the best baseline on future cohorts.

The separate models beat the strongest baseline by 3.1% at 750 updates and 3.0% at 1,500. Their advantage was gone at 3,000. Choosing an earlier checkpoint retrospectively would require a fresh evaluation. At this scale two early results from the same fit are highly dependent.

## What changed in the calculation

A score that maps 256 genes into standardized components is useful for projection. To predict changes in the original gene units we fitted the reverse map, including genes outside that panel, using only training rows. We reconstructed each contrast without rescaling it to unit length. A weak predicted difference therefore stays small. Held subjects never determined the gene list or the mapping. The two model seeds were averaged before scoring. The shrinkage control estimated noise from training donors, including within-person covariance when stages were paired. It kept a fraction between zero and one of the original mean change. See [all folds](recon_folds.csv), [all checkpoints](recon_summary.csv) and [group directions](recon_vectors.csv.gz).

## Replay

Use the [untreated basal series](../basal/PROTOCOL.md) and GPL17692 annotation in the data folder. The treated arrays are excluded. Use the [pinned environment](../requirements.txt) including ParticleGAN 0.18.0 and the ALZ Unified v17 settings. The code checks the training hashes and replays both types of generator. The default verifies the released tables. Add `--write` to regenerate them.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B reconstruct.py /path/to/data
python -B -m unittest test_reconstruct
```
