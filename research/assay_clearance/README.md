# Which COPD screen concentrations still need a direct measurement?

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
```
