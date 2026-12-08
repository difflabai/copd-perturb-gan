# Should the next osteoglycin experiment select COPD donors by lung RNA?

**Recruit across the range of osteoglycin expression.** In 114 held-out COPD donors with spirometry after a bronchodilator, the lowest quarter of lung OGN RNA, defined in separate calibration donors on each platform, captured 9 of the 41 donors with FEV₁ below 50% predicted. Five of six COPD explants had higher OGN in regions with larger airspaces. A blinded human culture comparison can use a documented pretreatment functional deficit for eligibility and record OGN as a potential modifier. No dataset in this analysis measures the response to osteoglycin in those 114 donors. [Frozen protocol](PROTOCOL.md) · [Recruitment counts](exploratory_selection.csv)

![Lung function across expression quartiles, correlations with airspace enlargement within six donor lungs, and measured fibroblast expression in two cohorts](human_measurements.png)

## What the treatment experiment establishes

Published cultures from stage IV COPD donors formed more colonies with an osteoglycin fragment. Mean colony formation rose from 1.43% to 2.07% in five paired cultures. The authors combined donor epithelial cells with a common MRC5 fibroblast line. The culture therefore tests the epithelial response with standardized support cells. Supplementary Data 7 describes 11 former smokers, with median 30 pack-years and 10 years since quitting. Postbronchodilator FEV₁ was a median 16% predicted (range 11–27), with two measurements missing. The supplement supplies group summaries only, so the five culture responses cannot be linked to individual spirometry or baseline OGN. [Original study, methods and figures 4–6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/) · [Donor supplement](https://s3.amazonaws.com/pmc-oa-opendata/PMC11937367.1/41536_2025_404_MOESM8_ESM.xlsx) · [Culture response bounds](https://github.com/difflabai/copd-perturb-gan/pull/86)

In mouse lung slices, osteoglycin exposure overlapped induction of injury. In live mice, treatment began on the day of injury. Some expiratory measurements improved compared with injury alone. Neither experiment documented an established functional deficit before the first treatment. An independent human test would measure impaired epithelial function before treatment and its subsequent change relative to matched vehicle, alongside viability and active exposure. The original study did not measure gas exchange or breathing after treatment in people. [Timing and outcomes](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/)

## Does low OGN identify more severe disease?

GSE76925 provided 111 former smokers with severe COPD for model development. The separate GSE47460 series provided 205 surgical lung donors labeled COPD with smoking exposure, 14 labeled current and 191 labeled ever. Time since quitting and pack-years are unavailable in this series matrix. Each platform contributed separate calibration and evaluation donors. Published source and target donor identifiers are study-specific. Within GSE47460, no donor label occurred on both platforms. The external clinical labels span GOLD grades 1–4, with five additional at-risk labels and four missing grades. [Development series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE76925) · [Clinical measurements](clinical.csv) · [Source study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5769240/)

| Held-out measurements | Larger platform | Smaller platform |
| --- | ---: | ---: |
| Donors reserved for evaluation | 90 | 46 |
| Donors with postbronchodilator FEV₁ | 78 | 36 |
| OGN correlation with FEV₁ (95% donor bootstrap interval) | +0.06 (−0.17 to +0.28) | +0.02 (−0.34 to +0.36) |
| OGN correlation with gas transfer (DLCO) | −0.12 (81 donors) | +0.03 (40 donors) |
| OGN correlation with CT emphysema burden | +0.08 (89 donors) | −0.02 (43 donors) |

Age- and sex-adjusted airflow correlations were −0.03 and +0.13. In the descriptive check of severe obstruction, the low-OGN rule would recruit 21 donors, nine of whom had FEV₁ below 50% predicted. It would leave out 32 of the 41 with that deficit. The enrollment calculation was added after examining the continuous outcomes. Clinical obstruction alone cannot establish an impaired epithelial assay or predict treatment response. [All associations](associations.csv) · [Intervals](airflow_uncertainty.csv) · [GSE47460](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE47460)

In GSE27597, each of six COPD lungs provided eight regions. The within-lung correlation of OGN with adjacent-core airspace size averaged +0.25, opposite the proposed negative relation. The directional sign-flip probability was 62/64 under a symmetric donor-effect null. Adjustment for slice position gave an average of +0.02. Excluding the donor with known alpha-1 antitrypsin deficiency gave +0.20 unadjusted and +0.04 adjusted. The two control lungs were scored separately. The observations describe spatial differences within advanced disease. [Regional measurements](regions.csv) · [Each donor's correlations](within_lung.csv) · [Micro-CT study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4064320/)

## Expression within fibroblasts

In GSE173896, the median was 2.36 OGN transcripts per 10,000 fibroblast transcripts in nine COPD donors (range 1.15–6.73), compared with 1.74 in four smoking controls (0.57–4.77). Fibroblasts represented a median 2.53% and 4.96% of captured cells respectively. The GEO metadata label the COPD group by diagnosis. They identify the exposed controls explicitly. A lower captured fibroblast fraction can coexist with comparable or higher expression within this cell type.

In GSE136831, seven of 17 smoking-exposed COPD donors and one of five exposed controls had at least 20 fibroblasts. Their median values were 3.39 and 2.30. Seven controls aged at least 40 across smoking categories had a median of 1.86. At a minimum of ten cells, nine exposed COPD donors and two exposed controls qualified. Sample recovery limits the comparisons. Bulk RNA, fibroblast RNA and active extracellular protein measure different quantities. [Donor ranges, thresholds and cell capture](cell_comparisons.csv) · [GSE173896](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896) · [GSE136831](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136831)

## Held-out model test

Four fits used the latest verified ParticleGAN 0.16.2 wheel, the shared ALZ Unified v17 primary and challenger, two seeds, three checkpoints, and the 111 actual development donors. Training labels were source OGN quartiles. The development correlation with FEV₁ was +0.17. Both target platforms retained the same measured OGN probe. We learned target quartile cutoffs only from calibration donors and corrected each forecast's intercept with their spirometry. Calibration used 38 and 20 donors with postbronchodilator values. The primary model's uncalibrated error was 29.59 FEV₁ percentage points, reflecting the marked severity difference between cohorts. [Frozen forecasts](forecasts.csv) · [Checkpoint estimates](learning.csv) · [Shared formulation](../replication_priorities/inputs/formulation.json)

| Calibrated prediction of postbronchodilator FEV₁ | Mean absolute error in 114 donors, percentage points |
| --- | ---: |
| Straight line fitted to development quartiles | 19.43 |
| Observed development quartile means | 19.52 |
| ParticleGAN primary / challenger | 19.56 / 19.56 |
| Calibration-donor mean | 19.60 |
| Straight line fitted to calibration donors | 19.66 |

The primary model missed the specified 10% improvement and had higher error than the development line on each platform. Its pooled excess error was 0.13 points (paired bootstrap 95% interval −0.08 to +0.34, conditional on fits and the observed best comparator). For prebronchodilator FEV₁ in 134 donors, mean errors were 19.60 for the primary model and 19.43 for the development line. [Donor-level forecasts](predictions.csv) · [All scores](errors.csv) · [Paired uncertainty](paired_error.csv)

## Reproduction

Use the project requirements with Python 3.11. From this directory, the following commands verify the deposited tables and model states. The first two commands with a cache path download missing series and platform tables and verify the pinned hashes. For the cell analyses, supply the project's raw data directory populated by the repository's source fetcher. The two commands verify the required raw hashes before extraction. The larger atlas is streamed.

```bash
python -B inputs.py /tmp/copd-ogn-geo
python -B assess.py /tmp/copd-ogn-geo
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed"
  done
done
python -B fit.py freeze
python -B cells.py GSE173896 ../../data/raw
python -B cells.py GSE136831 ../../data/raw
python -B interpret.py /tmp/copd-ogn-geo
python -B figure.py
```
