# Which COPD screen concentrations still need a direct measurement?

On 1,009 additional compounds, calibrated linear interpolation would have skipped 1,581 of 3,027 intermediate A549 measurements with zero threshold losses missed. ParticleGAN would have overlooked 194 losses without calibration and supported no omissions after calibration. The matched 2.5 µM repeat shows why an omission needs independent confirmation when it decides which compound advances. Osteoglycin provides a separate cellular comparator in stage IV COPD organoids.

At 2.5 µM, six of 168 proposed A549 dose omissions fell below half of vehicle abundance in the earlier screen. All 168 cleared that floor in the dose-series screen. ParticleGAN found 17 of 39 held-out losses in 58 retests, compared with 18 for direct ranking. [Follow-up in the earlier screening phase](../assay_confirmation/README.md)

ParticleGAN would have cleared 2.5 µM dasatinib and selumetinib even though A549 abundance at that dose fell to about 19% and 18% of vehicle. After calibration, log-dose linear interpolation would have skipped 28 of 93 intermediate measurements with zero observed threshold errors. The model supported no omissions.

The PRISM assay measures abundance of a lung adenocarcinoma cell line. It can flag a loss at a nominal dose. Lung repair requires an additional measurement in disease-relevant tissue. At 2.5 µM, ParticleGAN predicted about 84% and 83% of vehicle for dasatinib and selumetinib, respectively. The last consecutive measured dose above half abundance was 0.625 µM for both drugs. The calibrated linear rule stopped at the lowest anchor for dasatinib, preserving the 2.5 µM measurement. [Original dose series and exposure comparison](../dose_window/README.md)

## Test on held-out chemical scaffolds

The seven-dose series included 31 chemical parents from 23 scaffold groups. We supplied the four alternating measured concentrations and withheld the other 93 concentration responses. Starting at the lowest dose, we counted an omitted measurement only if that dose and every preceding dose were above the loss threshold. This catches a single loss followed by recovery. Sufficient evidence to skip a measurement on this grid concerns only the measured assay endpoint. [Frozen decision rule](PROTOCOL.md) · [Every evaluated compound](evaluated.csv)

| Method | Unadjusted skips | Losses skipped | Adjusted skips | Losses skipped after adjustment | Whole scaffolds covered after adjustment |
| --- | ---: | ---: | ---: | ---: | ---: |
| Smaller adjacent response | 73 | 1 | 39 | 0 | 20/23 |
| Log-dose linear interpolation | 84 | 3 | 28 | 0 | 22/23 |
| Shape-preserving cubic | 84 | 3 | 12 | 0 | 21/23 |
| Dose-specific ridge | 86 | 4 | 0 | 0 | 22/23 |
| ALZ v17 primary | 88 | 6 | 0 | 0 | 22/23 |
| ALZ v17 challenger | 88 | 6 | 0 | 0 | 22/23 |

The adjustment uses the largest overprediction for an entire calibration scaffold, across all of its parents and withheld doses. Each scaffold was evaluated once. Its own measurements were excluded from that fold’s calibration. The original models used a separate development set. The one-sided target is 90% coverage of all hidden responses in a new exchangeable scaffold. The folds share calibration observations, the named candidates were deliberately included and the panel was available in an earlier analysis. These counts are retrospective. [Calibration margins](margins.csv) · [Frozen limits and dose indices](prefixes.csv)

The smaller adjacent response skipped 39 measurements but covered only 20 of 23 scaffolds. Linear interpolation covered 22 of 23. Different results for bound coverage and threshold errors are possible because a missed bound can still fall on the correct side of the assay floor. Measuring all interior doses would skip zero measurements. Both v17 variants missed the prespecified rule for using the model to omit assays. [All methods, parent and scaffold errors](performance.csv)

## Transfer with the original margins frozen

We recovered all complete eligible seven-dose A549 curves in the Broad secondary screen after excluding chemical parents and scaffold labels represented in the original model or calibration panel. The final panel had 1,009 parents and 901 scaffolds. Checking parent InChIKeys caught a previously used compound under a different scaffold annotation. Removing the prior identity and its alternate scaffold also excluded a related compound. The transfer changes the chemistry while keeping the laboratory and cell line fixed. [PRISM source release](https://depmap.org/repurposing/) · [Eligibility and amendment](TRANSFER.md)

Of 3,027 intermediate measurements, 363 fell to or below half of vehicle abundance. Calibrated log-dose linear interpolation would have omitted 1,581 measurements across 787 candidate compounds and 719 scaffolds. Every one of the 363 observed losses remained available for measurement. This would save 22.4% of the full 7,063-concentration workload when all four anchors are charged. The method covered every hidden observation on 855 of 901 entire scaffolds (94.9%). The primary model skipped 2,828 intermediate assays and overlooked 194 losses before adjustment. After adjustment it supported zero omissions.

For another A549 series on this same grid, take the mean log2 response of each pair of neighboring anchors and subtract **1.024 log2 units**, the rounded margin calibrated on the 23 original reserved scaffolds. Starting at the lowest dose, retain the contiguous sequence whose measured anchors and lower bounds all exceed −1. Reserve the first uncertain intermediate concentration for a direct assay. The rule can prioritize measurements in this specific cell-line screen. Exposure, viability and epithelial function in a COPD donor still require separate measurements. [Exact margins](external_margins.csv)

| Adjusted method | Skipped | Observed losses skipped | Whole scaffolds covered |
| --- | ---: | ---: | ---: |
| ALZ v17 primary | 0 | 0 | 870/901 |
| Log-dose linear | 1581 | 0 | 855/901 |
| Smaller adjacent response | 1442 | 0 | 883/901 |
| Shape-preserving cubic | 820 | 0 | 850/901 |
| Dose-specific ridge | 0 | 0 | 863/901 |

The original four saved models produced the external forecasts using only the four measured anchors. We used all original reserved scaffolds to calibrate and applied the resulting margins without retuning on the new panel. Both v17 variants produced identical forecasts. [Frozen external forecasts](external_forecasts.csv) · [All policies](external_performance.csv) · [Every compound and decision](external_evaluated.csv)

### Human organoid formation after osteoglycin exposure

At 300 nM, full-length osteoglycin raised mean colony-forming efficiency in lung epithelial organoids from people with stage IV COPD from approximately 1.51% to 1.88%, a gain of 0.37 percentage points. In the fragment panel, the plotted values were about 1.41% and 2.04%, a gain of roughly 0.6 points. Each paired panel reports n = 5. The authors identify shared controls across figures, so the two panels cannot serve as independent replications or a head-to-head comparison. The authors reported paired t-test significance. Individual paired measurements needed for an independent interval are unavailable in the displayed results. [Figures 4j and 6f](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/) · [Digitized means](functional_measurements.csv)

The clinical supplement describes 11 former smokers, with median 30 pack-years, 10 years since cessation and post-bronchodilator FEV1 of 16% predicted among those with recorded spirometry. It gives aggregate characteristics. The table gives no individual smoking history or spirometry for the five observations in either panel. The structural experiment used mouse lung slices with overlapping elastase and treatment exposure. In the live mice treatment began one day after elastase, without an individual measurement of damage before treatment. Neither endpoint measures human lung function. [Human tissue characteristics, supplementary data 7](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937367.1/41536_2025_404_MOESM8_ESM.xlsx) · [Methods and timing, Figure 6i](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/)

Include full-length osteoglycin as a positive comparator in independent COPD-donor organoids. Compare colony formation with vehicle after a measured pretreatment deficit and include a functional epithelial endpoint, same-dose viability and measured local exposure. Treat donor as the unit. The 300 nM nominal medium concentration gives an assay benchmark. Human epithelial lining-fluid exposure and effects on breathing or everyday activity remain open. Osteoglycin is outside the small-molecule A549 forecast panel.

## Reproduction

The dose forecasts reuse four archived fits of ParticleGAN 0.16.2 under the ALZ Unified v17 configuration, two variants with two seeds each. The checksum, both transport settings and the learning rates are verified against the ALZ reference. The figure readings are approximate. Their coordinates, scales, figure URLs and original file hashes are recorded. No new neural-network fit was needed. [Four original checkpoints](../dose_window/fits/) · [Exact ALZ formulation](../patient_outcomes/formulation.json) · [Figure coordinates](figure_coordinates.json)

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/dose_window/model.py freeze
python -B research/assay_clearance/prefix.py partition
python -B research/assay_clearance/prefix.py freeze
python -B research/assay_clearance/score.py
python -B research/assay_clearance/test_prefix.py
python -B research/assay_clearance/figures.py --check-sources
python -B research/assay_clearance/external_source.py --cache /tmp/prism-dose-source
python -B research/assay_clearance/transfer.py freeze
python -B research/assay_clearance/transfer.py score
```
