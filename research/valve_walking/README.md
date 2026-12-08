# Can a valve trial predict how much farther people with emphysema will walk?

In LIBERATE, 41.8% of people assigned endobronchial valves gained at least 25 metres on the six-minute walk test by one year, compared with 19.6% on standard care. Gains of at least 54 metres occurred in 30.5% and 11.5%, respectively. Through day 45, 34/128 valve recipients had a serious pneumothorax (collapsed lung), compared with 0/62 controls. Four valve recipients died during that period, three in connection with pneumothorax. Clinical selection matters. The trial studied people who had stopped smoking and had severe, hyperinflated heterogeneous emphysema, with little or no collateral airflow into the target lobe. These results support discussing valve assessment and procedural risk with a specialist for people meeting those criteria. [FDA review, pp. 15–18, 32 and 41](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002B.pdf)

**The UK-trained ParticleGAN failed the prespecified test for predicting walking benefit.** It forecast that 92.0% of valve recipients would gain at least 25 metres and 0% would gain at least 54. Its mean valve–control walking advantage was close to LIBERATE (36.2 m forecast, 39.3 m measured). Yet it assigned the wrong sign to the advantage at 54 m (−6.4 vs +19.0 percentage points). Use the randomized trial rates for group discussions. This fit provides no reliable basis for deciding who should get a valve. [Frozen protocol](PROTOCOL.md) · [Source forecasts](forecasts.csv) · [Treatment contrasts](contrasts.csv)

![At one year the model assigned 92% to gains between 25 and 54 metres, compared with 11.3% in LIBERATE. Its forecasts are far more concentrated than the six-month TRANSFORM walking results.](valve_walking.png)

## What the trials measured

| Study and comparison | Walking outcome | Interpretation |
| --- | --- | --- |
| BeLieVeR-HIFi, 25 valve vs 25 sham, 90 days | 12/23 vs 4/24 measured people gained >26 m | Two valve recipients died and one sham participant was too ill for follow-up. The measured rates exclude those three. Participants had symptoms despite optimized treatment, gas trapping, an apparently intact fissure on CT and baseline walk <450 m. |
| UK open-label extension, former sham group | 6/12 measured valve recipients gained >26 m, mean +29 m (SD 48). Eight of 12 improved their respiratory health score by >4 points. | Fourteen underwent treatment. One died following a pneumothorax and one had the valves removed for cough and missed follow-up. These 12 are distinct from the UK valve training arm. The 19 previously treated people reprinted in the extension contribute no external outcomes. |
| TRANSFORM, 65 valve vs 32 standard care, six months | 33/63 vs 4/31 gained ≥26 m. Difference +39.5 percentage points (Newcombe 95% interval +19.5 to +53.6). Mean changes +36.2 vs −42.5 m, difference +78.7 m (95% CI +46.3 to +111.0). | Trial eligibility included FEV₁ 15–45% predicted, residual volume ≥180% predicted and baseline walk 150–450 m. Last observation was carried forward for missing visits. A missing variable at a completed visit was left missing. |
| LIBERATE, 128 valve vs 62 standard care, 12 months | ≥25 m difference +22.2 points and ≥54 m difference +19.0 points. Adjusted mean difference +39.31 m (95% CI +14.64 to +63.98). | The FDA gives percentages for both thresholds. Exact threshold counts are unavailable in that passage. The reported continuous outcomes use an intention-to-treat, baseline-adjusted analysis with multiple imputation. Eligibility included pulmonary rehabilitation. |

These studies tested a procedure that reduces target-lobe volume. Walking and respiratory health are functional outcomes. Lung tissue regeneration and survival benefit remain unestablished here. Differences in anatomy, rehab, follow-up time, bronchoscopy blinding, missingness and the control treatment limit transfer between trials. [UK trial and patient tables](https://doi.org/10.3310/eme02050) · [Open-label follow-up](https://doi.org/10.1136/thoraxjnl-2016-208865) · [TRANSFORM](https://doi.org/10.1164/rccm.201707-1327OC) · [LIBERATE registry](https://clinicaltrials.gov/study/NCT01796392?tab=results) · [FDA review](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002B.pdf)

In TRANSFORM, 19/65 experienced a pneumothorax through six months, including 14 serious cases and one associated death. The published totals allow **14 to 33 of the 65** to have a *recorded* ≥26 m gain without pneumothorax. Allowing either of the two unavailable walk responses to qualify widens the upper bound to 35. These bounds reflect the unknown overlap. The report gives no exact count that satisfies both conditions. In LIBERATE the serious early pneumothorax endpoint and the one-year walk thresholds also have different windows and analysis populations. Subtracting their percentages would give a misleading estimate of net benefit. [TRANSFORM manuscript and supplement](https://pure.rug.nl/ws/files/49360155/A_Multicenter_RCT_of_Zephyr_Endobronchial_Valve_Treatment_in_Heterogeneous.pdf) · [FDA review](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002B.pdf)

## What the model learned

We trained ParticleGAN 0.16.2 using the identical [ALZ Unified v17 formulation](https://github.com/difflabai/alz-perturb-gan/blob/fad42b675273ac1c09b0562e0bcb55ae7ff4eaf4/research/replication_priorities/inputs/formulation.json). Each fit checks the live PyPI release and published wheel, uses the shared [trainer](../replication_priorities/risk_readout/train.py) and takes 3,000 updates. The two canonical settings and seeds 22 and 251 were run for five groups or outcome definitions (20 fits). Each archive includes model states, UK scaling, an input digest and 4,096 draws at each of three checkpoints. Synthetic draws add no participants. The primary fit learned the joint distribution of walking and respiratory health changes in 17 measured UK participants with documented absent collateral ventilation. It received no personal baseline features. The sham model learned walking changes from 24 measured UK controls. [UK inputs](patients.csv) · [Model archives](weights/) · [Formulation and wheel digest](../replication_priorities/inputs/formulation.json)

| Forecast for valve recipients | TRANSFORM ≥26 m at 6 months | LIBERATE ≥25 m at 1 year | LIBERATE ≥54 m at 1 year | Six-month distribution score¹ |
| --- | ---: | ---: | ---: | ---: |
| External trial observation | 52.4% | 41.8% | 30.5% | — |
| UK empirical distribution, 17 people | 58.8% | 58.8% | 52.9% | 42.62 m |
| Normal distribution fitted to the same 17 people | 54.5% | 54.9% | 41.2% | 42.21 m |
| Frozen joint ParticleGAN, primary seed ensemble | 83.3% | 92.0% | 0.0% | 55.23 m |
| Exploratory walking-only ParticleGAN | 59.3% | 59.7% | 50.1% | 42.70 m |
| Exploratory walking-only fit, rescaled to UK mean and SD | 56.3% | 56.6% | 48.9% | 42.07 m |

¹ Mean continuous ranked probability score (CRPS) in metres, lower is better. It scores the full forecast against 63 walking changes reconstructed from the TRANSFORM valve group. The UK normal comparator uses the source mean and sample SD throughout. [Per-trial scores](scores.csv) · [Distribution scores](distribution_scores.csv) · [Exploratory threshold scores](spread_scores.csv)

For the primary one-year ≥25 m outcome, the final two seeds forecast 100% and 84.0%. Both missed by more than the UK empirical rate. At 750 and 1,500 updates both settings' ensembles forecast 100% at ≥25 m and 0% at ≥54 m. At 3,000 updates the two settings had identical joint draws within each seed. The primary ensemble's walking SD was 4.75 m, compared with 83.85 m in its 17 training patients and 76.9 m in TRANSFORM. Its predicted mean was 31.3 m, compared with 36.2 m in TRANSFORM. For LIBERATE controls the sham forecast was close at ≥25 m (20.1% vs 19.6%), but too low at ≥54 m (6.4% vs 11.5%). For the UK extension, the sensitivity fit including the two indeterminate UK measurements predicted 100% for both walking and health improvement, against 6/12 and 8/12 observed.

We froze the joint predictions before automated external scoring. Some published external results were visible during design. After seeing the narrow forecasts, we specified four fresh walking-only fits in a separate [protocol amendment](PROTOCOL.md#follow-up-after-comparing-the-frozen-results-with-the-published-thresholds). Removing health status increased the primary walking SD to 69.76 m. Calibrating each seed to the UK spread slightly improved six-month CRPS over the simple normal fit (42.07 vs 42.21 m). The normal fit still estimated both one-year thresholds more accurately. This exploratory result needs a new cohort before it can change clinical selection.

## How much of the patient-level evidence is usable?

In the original UK trial, Table 7's values and Table 8's flags agree that 12/23 gained >26 m. They disagree on which participants qualified in 12 of those 23 cases. Both readings show that seven of the 12 walking responders did not gain >15% on FEV₁. Four of the nine spirometric responders missed the walking threshold. Measure walking directly after treatment. Either source also gives nine patients who improved both walking and health. The health totals differ across the report (13 from the continuous rows, 12 from the flags and 11 in the arm-level Table 6). The participants with absent versus indeterminate collateral ventilation must remain distinguishable. Table 6 reports 12/19 walk responders after excluding confirmed positive collateral ventilation, while both linked tables give 11/19. The four Figure 6a marks designated as positive all lie below the walk threshold, while both linked tables have one such responder. The audit preserves the original IDs and all conflicting readings. [Patient-level comparisons](flag_audit.csv) · [Paired outcomes](paired_outcomes.csv) · [UK report](https://doi.org/10.3310/eme02050)

The UK figure displays 25 walking changes per arm, including trial imputations. The sham plot contains one zero after rounding to the nearest metre, consistent with the report's baseline carry-forward. We removed that mark from training. A different sham point lies at 25.02 m on the calibrated axis. A ±0.5 m tolerance changes the empirical UK sham ≥25 m count from 4 to 5 of 24. We verified all 50 vector markers in a separate 300 dpi render. For TRANSFORM, we read ranked bars at 300 and 420 dpi, with a maximum difference of 1.78 m. Nine treated and one control bar had no resolvable height at 300 dpi and are represented as zero. The lowest control bar reaches the −200 m display limit. The reconstructed treated mean and SD are +36.17 and 76.87 m, against +36.2 and 76.9 m printed. At cutoffs 25, 26 and 27 m the reconstruction counts 33, 33 and 31 treated participants. Use the table for the published response rate. The open-label plot reproduced its reported +29 m mean and 48 m SD. The TRANSFORM manuscript also prints an inconsistent respiratory health response, 35/62 (61.7%). The count gives 56.5%. Both readings are retained. [UK figure values](figure_walk.csv) · [External outcomes](external.csv) · [Ranked TRANSFORM values](transform_walk.csv) · [Open-label walking values](crossover_walk.csv)

## Reproduce

From this directory, use the [repository environment](../../requirements.txt) with Pillow and Poppler installed. The readers download and checksum the primary sources if missing. Default commands check CSVs against their committed versions. Each fit without `--write` reproduces the generator, critic, prior and sampled draws and compares every archived array.

```bash
mkdir -p /tmp/valve-trials
python source.py /tmp/valve-trials/nihr.pdf
python external.py /tmp/valve-trials
python curves.py /tmp/valve-trials
python audit.py
for arm in all absent nonpositive sham absent_walk; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python fit.py "$arm" "$setting" "$seed" || exit 1
    done
  done
done
python forecast.py
python score.py
python spread.py
python verify.py /tmp/valve-trials
python figure.py /tmp/valve-trials/valve_walking.png
```
