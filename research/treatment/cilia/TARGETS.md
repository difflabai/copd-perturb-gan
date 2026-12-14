# EPHX2 is detectable in both kinds of airway cells

**Do not discard the basal-cell data on the grounds that the target is absent.** A small dataset suggested this explanation for [weak treatment discrimination](https://github.com/difflabai/alz-perturb-gan/tree/be5af47/research/treatment/ephx2). A denser dataset rules it out as a general statement about basal cells. A second limitation remains. EPHX2 was [outside the 1,000 genes](https://github.com/difflabai/alz-perturb-gan/blob/be5af47/research/treatment/ephx2/expression.csv) shown to CellGemma in all four basal prompts. We cannot infer enzyme activity or drug response from RNA.

## Within the same person

Mean EPHX2 counts per 10,000 total counts, weighting each donor equally. The last column shows how many donors had a higher value in ciliated cells.

| Public cell data | Basal | Ciliated | Higher |
| --- | ---: | ---: | ---: |
| [Adams](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136831), COPD | 0.000 | 0.155 | 6/7, one tie |
| Adams, controls | 0.115 | 0.237 | 4/6 |
| [Rustam](https://cellxgene.cziscience.com/collections/4f30b962-d49b-4624-a233-64f048cf8632), COPD | 0.109 | 0.328 | 5/5 |
| Rustam, controls | 0.095 | 0.303 | 9/9 |

In the first series, six of seven COPD donors had a recorded smoking history. Five of these six had higher values in ciliated cells. At a ten-cell minimum per subtype the difference was positive in all five qualifying COPD donors. In the second, the average paired difference was +0.218 counts per 10,000 (donor bootstrap 95% interval +0.109 to +0.327). Requiring 20 cells gave four of four. In controls the shift was almost as large. This fits a cell-state difference shared across diagnoses. The second study recovered cells from [different airway regions](https://doi.org/10.1164/rccm.202207-1384OC), including COPD preterminal bronchioles. Our filter uses a coarse bronchus term. The Census metadata here lack individual smoking histories and severity. Avoid between-study comparisons of absolute amounts.

[Arrays](arrays.csv) support the direction. All six paired COPD samples showed higher signal after four weeks of differentiation, averaging +0.78 on the supplied log scale. Five of six control pairs did too. In an independent time course all three donors had higher values on day 28 than at the start. These cultures contain mixtures of cells. They do not identify which cells expressed the RNA.

## Why the additional inference did not qualify

In Adams, COPD donors had a median of ten basal cells and 73 ciliated cells. EPHX2 was undetected in all seven basal samples. Equalizing the number of RNA counts gave a 53 percentage point advantage for detection in the ciliated samples. Equalizing the number of cells gave 63 points.

In Rustam there were a median of 131 basal and 485 ciliated cells per COPD donor. We detected EPHX2 in all ten samples. Under either sampling scheme both cell types had over 99% mean probability of a detection. The differences were −0.26 and −0.71 percentage points respectively. With 13 basal cells in one donor, small samples and near-certain detection in the others left little room for this test to distinguish the two groups. Both results missed the positive threshold in the [precommitted rule](https://github.com/difflabai/copd-perturb-gan/commit/1a04e7e). We will not use this result to justify extra sEH inhibitor predictions.

For [the ACY-1083 comparison](../hdac6/README.md), HDAC6 and two potential competing targets, HDAC5 and PTGS2, all had detectable RNA in both cell types in each of the five Rustam COPD donors. SLC6A3 was much less consistently detected. No inference about selectivity follows from a failure to detect low abundance RNA.

[All donor pairs](depth.csv) · [Coverage and sensitivity](depth_summary.csv) · [Rule and limitations](DEPTH.md) · [Decision](decision.csv) · [Reproduce](README.md#reproduction)
