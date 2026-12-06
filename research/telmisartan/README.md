# Does the telmisartan airway signal transfer beyond a pretreatment assay?

A post-smoke, exposure-matched donor experiment remains justified. At 1 µM telmisartan given before smoke exposure, the published four-donor assay shows partial protection against increased mucus viscosity. Two placebo-controlled vascular trials give inconsistent directions for a serious event coded “Chronic obstructive pulmonary disease”. Neither enrolled participants for COPD nor measured mucus transport as an efficacy outcome. [Primary airway study, Figure 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC12188546/) · [Source trial registry](https://clinicaltrials.gov/study/NCT00153101?tab=results) · [External trial registry](https://clinicaltrials.gov/study/NCT00153062?tab=results)

### How much did pretreatment change the smoke response?

| Approximate published mean | Air + vehicle | Smoke + vehicle | Air + telmisartan | Smoke + telmisartan | Donors |
| --- | ---: | ---: | ---: | ---: | ---: |
| CFTR current, µA/cm² | −23.5 | −12.5 | −23.3 | −16.4 | 3 |
| BK current, µA/cm² | −38.1 | −22.3 | −32.2 | −31.7 | 6 |
| Mucus fluorescence-recovery half-time, seconds | 28.5 | 50.7 | 27.7 | 36.2 | 4 |

Smoke prolonged fluorescence recovery by 22.2 seconds with vehicle and 8.5 seconds with telmisartan. After accounting for the two air controls, the smoke effect was about 13.7 seconds smaller with drug, or 62% attenuated. This is a contrast of the published means. The figure cannot recover the donor pairing or a confidence interval for the interaction. The currents and half-time used different donor sets with possible overlap. Cells received the drug for 24 hours before smoke, and measurements followed four hours after exposure. These data support protection of airway-cell function under this exposure. A post-injury study should document impaired mucus transport before treatment and measure transport, viability and free epithelial concentration in each donor. The single-dose plasma example previously audited gives an estimated unbound peak below 2.4 nM. [Figure 7 JPEG](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/ecf5/12188546/d1af0040a814/nihms-2086612-f0008.jpg) · [Digitized means and interactions](airway.csv) · [Exposure calculation](../assay_exposure/README.md)

### What did randomized participants experience?

| Trial | Comparator | Telmisartan | Comparator COPD events | Difference per 1,000 (95% interval) |
| --- | --- | ---: | ---: | ---: |
| ONTARGET | Ramipril | 61/8,542 | 66/8,576 | −0.55 (−3.17 to +2.05) |
| TRANSCEND | Placebo | 16/2,954 | 24/2,972 | −2.66 (−7.09 to +1.62) |
| PRoFESS | Placebo | 35/10,013 | 30/10,047 | +0.51 (−1.10 to +2.14) |

The safety-table denominator includes people without established COPD. These counts cannot estimate exacerbation risk among smokers with COPD. In the separate LEEP trial, 220 people with COPD and CT-defined emphysema were randomized to the related drug losartan or placebo. At week 48 the difference in change in low-attenuation lung percentage was +0.69 percentage points (95% CI −0.21 to +1.58), with greater values indicating more emphysema. The result weakens a class-wide structural repair hypothesis. It leaves telmisartan’s airway mucus question open. [LEEP clinical trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC9799269/) · [Randomized safety counts and intervals](clinical.csv)

### What the model predicted

The primary model forecast 3.58 COPD-coded events per 1,000 treated PRoFESS participants, versus 3.50 observed. Fourteen of 15 frozen respiratory terms were reported under matching names. “Pulmonary embolism” was absent under that exact name and was left missing. Across the 14 scored terms, mean absolute treated-risk error was 0.175 per 1,000, versus 0.229 for ridge and 0.237 for equal risk. Both antiplatelet strata favored the model over the equal-risk baseline on this measure. On the log odds ratio scale, copying ONTARGET did slightly better. Using raw placebo rates gave errors of 0.157 for the model and 0.223 for equal risks per 1,000. The advantage concerns reported terms in one trial. [External forecasts](scored.csv) · [Missing term](availability.csv) · [All comparators](comparison.csv) · [Stratum sensitivity](sensitivity.csv)

### Forecast design and safety

The source data include 211 eligible serious-event terms across 21 training organ systems. The model learned how the telmisartan-versus-ramipril log odds ratio in ONTARGET related to the telmisartan-versus-placebo log odds ratio in TRANSCEND. It excluded this study’s target organ systems and four named harms during fitting. The two ALZ Unified v17 configurations gave the same ensemble forecasts on these inputs. ONTARGET compared two active drugs. TRANSCEND enrolled participants who could not tolerate ACE inhibitors. Differences between their event rates can reflect population as well as comparator. We froze every method’s odds-ratio estimates before scoring them against PRoFESS, a separate post-stroke trial with median follow-up of 2.4 years. These public results were available during design. To evaluate absolute risk, all methods received the same external placebo rate with a half-count correction. A contributing patient may have several event codes. Method rankings are descriptive across terms. [Protocol and comparators](PROTOCOL.md) · [Frozen forecasts](forecasts.csv) · [Source counts](source.csv) · [External counts by antiplatelet stratum](external.csv)

Serious hypotension in PRoFESS occurred in 45 of 10,013 telmisartan recipients and 17 of 10,047 placebo recipients, a difference of +2.80 per 1,000 (95% CI +1.28 to +4.44). Serious hyperkalaemia occurred in 13 and four, respectively, a difference of +0.90 per 1,000 (+0.07 to +1.85). The intervals are unadjusted for multiple endpoints and refer to the trial’s safety population. [Harms and disjoint randomized strata](clinical.csv) · [PRoFESS results](https://clinicaltrials.gov/study/NCT00153062?tab=results)

### Reproduce the analysis

From the repository root, install the reference environment and verify the release. The study replays the fitted weights locally and scores the public counts. To retrain, run `model.py prepare`, then `model.py fit VARIANT SEED` for each primary or challenger setting and seeds 22 and 251 before replaying. To refresh the count tables into a separate directory, run `python research/telmisartan/registry.py OUTPUT_DIRECTORY`. The export selects the randomized arms by exact title and retains separate denominators for every term.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/telmisartan/model.py freeze
python research/telmisartan/score.py
python research/telmisartan/sensitivity.py
python research/telmisartan/airway.py
```

For the image audit, install Pillow 13.0.0 and pass the downloaded Figure 7 JPEG to `airway.py --figure PATH`. It verifies the checksum and locates the mean bar edges within the recorded pixel windows. [Axis and bar calibration](airway_coordinates.csv)
