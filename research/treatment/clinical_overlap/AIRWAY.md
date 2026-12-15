# Can a lung cancer cell stand in for an airway cell?

**Only 14 of the 25 encouraging results in lung cancer cells repeated in bronchial cells.** The reverse happened too. Ten results appeared only in bronchial cells. Filling the holes in one experiment with the other would mislead us.

We compared 75 combinations of drug and concentration measured twice in both cell types. A result counts here if both repeats moved gene activity against both our measured COPD pattern and the ParticleGAN 0.18.1 pattern. The comparison uses direction alone. It says nothing about how well an airway works.

| Repeated direction | Bronchial cells agreed | Bronchial cells did not |
|---|---:|---:|
| Lung cancer cells agreed | 14 | 11 |
| Lung cancer cells did not | 10 | 40 |

Only **4 of 75** held up in both cell types under all four choices of control and normalization. Looking instead at individual repeats, the direction matched between cell types in 101 of 150 comparisons for each pattern. Repeat numbers are labels across plates, not paired people.

[All matched levels](directions.csv) · [Individual samples](airway.csv) · [The 15 name matches](airway_pairs.csv) · [Return to results](README.md)

## Did this solve any missing comparisons?

No. Of 15 exact name matches with our list, eight were unresolved. None of the eight had two repeated concentrations in range in both cell types. A name match cannot confirm the chemical form. The archive used the same drug names at more than one concentration in some cases.

- **Pomalidomide** looked encouraging in lung cancer cells at 3 and 10 µM. In bronchial cells the lower level went the other way. Both levels also exceeded the [blood estimates we calculated from two patient studies](REPLAY.md#blood-data-and-particlegan).
- **Doxorubicin** failed to repeat the desired direction at both levels across both cell types.
- **Belinostat and bortezomib** each had a single repeated level in range. The desired direction appeared in both cell types. In bronchial cells the two repeats agreed with only one to six of six comparisons accounting for smoking for belinostat, and one to five for bortezomib. We cannot treat either as a robust pair.

## How to repeat this check

Download [GSE306429](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE306429) using its [combined pseudobulk file](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE306nnn/GSE306429/suppl/GSE306429_combined_pseudobulk.h5ad). We used all 400 A549 and HBEC samples at 24 hours, including 40 vehicle controls. The controls are matched by library. These are aggregated measurements without independent donor counts. There are 863 exact gene symbols in common and 791 with finite values on the two main reference profiles. Keep the observed finite genes for each pattern.

Take log₂(1 + counts per million) using totals over all 13,290 genes, subtract the library control and compute the negative Pearson correlation with each [frozen reference](../repurpose/contrasts.csv.gz). Check both the downloaded normalized values and the mean of controls on each plate. In the main analysis also compare each sample with the six smoking-related patterns. The 75 matched drug and level combinations cover 73 distinct names. Use the highest repeated level below or equal to the original lower blood estimate and the highest repeated level up to half of that. The three possible synonyms in the directions file are separate from the exact name comparisons. See the [plan](PLAN.md).

```sh
python -B airway.py --check
python -B airway.py --archive "$CACHE/GSE306429_combined_pseudobulk.h5ad" --check
```

The second command checks the original file hash and all sample scores. The first uses the committed scores. Neither reruns training or fills a missing gene reading.
