# Reproducing the HSP90 and harmine comparisons

Use the [shared environment and source caches](../mechanisms/REPLAY.md). Complete its measured and fitted family comparisons in all three repositories first. This requires the same model snapshots and the authorized CellGemma download for fresh inference. Set `DATA` to the source directory containing [the smoking studies](../cessation/REPLAY.md) and [the independent growth studies](../mechanisms/DOSE.md#replay) as well as the following files. Raw data are not duplicated in git.

| Destination under DATA | Source |
|---|---|
| hsp90/GSE116927_RAW.tar | [48 Kallisto profiles](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE116nnn/GSE116927/suppl/GSE116927_RAW.tar) |
| hsp90/GSE116927_series_matrix.txt.gz | [Experiment metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE116nnn/GSE116927/matrix/GSE116927_series_matrix.txt.gz) |
| hsp90/Homo_sapiens.GRCh38.91.gtf.gz | [Ensembl release 91](https://ftp.ensembl.org/pub/release-91/gtf/homo_sapiens/Homo_sapiens.GRCh38.91.gtf.gz) |
| hsp90/harmine/GSE4804_series_matrix.txt.gz | [Bronchial expression](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE4nnn/GSE4804/matrix/GSE4804_series_matrix.txt.gz) |
| hsp90/harmine/GPL3732_family.soft.gz | [Probe descriptions](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL3nnn/GPL3732/soft/GPL3732_family.soft.gz) |
| hsp90/cilia-paper.pdf | [Human ciliary beat comparison](https://pmc-oa-opendata.s3.amazonaws.com/PMC9101439.1/PMC9101439.1.pdf) |

## Commands

Run in this directory. These commands compare regenerated tables with committed results. `--source` verifies the full LINCS source and regenerates untracked row caches. On a repeat omit that option to verify cache hashes. Use `--write` only to replace published tables in an independent working copy. The direct forecast cache is populated from the fixed fits when absent. To repeat generator optimization add `--train` to `decision.py`. Expect the recorded Cholesky failure in one sensitivity and a failed retry on the original runtime. The default verifies every proposal's training-example hash and scores the stored draws, so replay need not depend on reproducing that failure on different hardware.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
python -B airway_input.py "$DATA/hsp90"
python -B decision.py
python -B evaluate.py --source
python -B background.py "$DATA"
python -B tissue.py "$DATA/hsp90"
python -B curve_input.py "$DATA" --source
python -B curves.py "$DATA"
python -B curve_input.py "$DATA" --additional --source
python -B harmine.py "$DATA"
python -B network_check.py
python -B stress.py "$DATA"
python -B curve_input.py "$DATA" --windows --source
python -B windows.py "$DATA"
python -B cilia.py "$DATA/hsp90"
python -B shows.py
python -B -m unittest discover
```

## Reading the data

* [Growth](curve_growth.csv) uses relative signal in independent cancer screens. [The nominal-dose audit](rounded.csv) found two additional 0.999996 µM luminespib signatures. Including them reduced the original lower opposition from 0.0961 to 0.0710. The 155 measured parents and seven hits at both concentrations were unchanged. The original interval is unmodified.
* [Donor statistics](paired_stats.py) use paired changes within each batch. The main scale is the cosine after centering and normalization over common landmarks. The second scale projects the unnormalized log change. For the exact test the absolute t statistic is monotone in the absolute sum divided by Euclidean norm for fixed sample size. We compute that bounded form for all 256 simultaneous donor sign flips. The simultaneous comparison is within each contrast, scale and predeclared set of directions. It cannot correct for choosing the mechanism in earlier studies. Bootstrap intervals are descriptive and pointwise.
* [Specificity](specificity.csv) uses midpoint percentiles with a tolerance of 10⁻¹². Remove the same parent when comparing to measured responses from the original 256. Other drug forecasts use all 256. The matched pair comparison covers each unique unordered pair of non-HSP90 drugs with growth warnings and adequate coverage. It excludes HSP90 profiles from the growth direction. The lower-concentration screen and further stress-gene exclusions are separate follow-ups.
* [Airway metadata audit](MAPPING.md) explains the isolated catalogue exception and why cross-batch comparisons are descriptive. [Figure 6B](cilia.py) uses Poppler’s pdfimages, the unscaled image, labeled 1.0, 1.1 and 1.2 tick locations, top-edge coordinates and three intensity cutoffs. The lower and upper readings shift the tick and bar locations by two pixels in opposite directions. They are reading sensitivities, not sampling uncertainties. [Harmine plasma values](harmine_exposure.csv) use the harmine plus placebo row of [Table 1](https://doi.org/10.1093/ijnp/pyaf001).
* [Neuronal inference](network_check.py) checks the trained weights from the original project. Repeating the forward pass on the compatible math backend changed the subsequent forecast by at most 3.36 × 10⁻⁸ per entry. The registered hidden arrays reproduce the full original prediction exactly. Random controls use the same network constructor, in evaluation mode before any training.
