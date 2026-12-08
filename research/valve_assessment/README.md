# Should a six-minute walk of 140 metres or less rule out valve assessment?

**A very short walk alone is a poor reason to exclude someone from specialist assessment.** In the German registry, 26/54 selected valve recipients who initially walked ≤140 m gained at least 26 m by three months, compared with 86/365 who initially walked >140 to 450 m. A 140 m exclusion would have removed 54 of the 419 recipients, including 26 of the 112 documented walking responders. Eight of those 54 had a pneumothorax. The study included patients whose breathlessness was attributed primarily to hyperinflation. Both groups received valves, so it cannot establish how much of the gain valves caused in the lowest-distance group. [German registry, Tables 1–5](https://doi.org/10.1183/23120541.00410-2024)

**ParticleGAN did not improve the referral decision.** It forecast ≥26 m gains for 100% and 97.1% of the two German groups, compared with 48.1% and 23.6% observed. In the independent IMPACT trial it forecast 100% in the valve arm, compared with 45.2% observed. The six people used for the primary fit were elective valve recipients in a Korean case series. Only one began at ≤140 m, and five of the six exceeded the response threshold. The forecasts carry that optimism into other populations. Use the measured rates to describe what happened in comparable groups. Neither these models nor the German two-group comparison can estimate an individual’s benefit from valves. [Frozen protocol](PROTOCOL.md) · [Source measurements](korea.csv) · [All forecasts](forecasts.csv) · [Scores](scores.csv)

![Measured three- or six-month walking outcomes with forecasts from the Korean and UK sources. Bars on the response percentages show Wilson 95% intervals.](walking.png)

## Transfer to different patients

| Source and method | Mean gain, German ≤140 m | Mean gain, German >140–450 m | Gaining ≥26 m, same two groups | Mean gain, IMPACT valve arm | Gaining ≥26 m, IMPACT |
| --- | ---: | ---: | ---: | ---: | ---: |
| Measured | 100.0 m | 21.7 m | 48.1% / 23.6% | 21.3 m | 45.2% |
| Korean conditional ParticleGAN | 124.1 m | 90.5 m | 100% / 97.1% | 131.2 m | 100% |
| Korean empirical distribution | 85.7 m | 85.7 m | 83.3% / 83.3% | 85.7 m | 83.3% |
| Korean linear regression | 89.5 m | 83.4 m | 83.3% / 83.3% | 82.1 m | 83.3% |
| UK empirical distribution | 32.7 m | 32.7 m | 55.2% / 55.2% | 32.7 m | 55.2% |
| UK empirical with Dutch baseline adjustment | 104.9 m | 53.0 m | 95.4% / 68.7% | 42.2 m | 55.2% |
| UK normal distribution | 32.7 m | 32.7 m | 53.8% / 53.8% | 32.7 m | 53.8% |
| UK ParticleGAN, unadjusted | 43.4 m | 43.4 m | 75.0% / 75.0% | 43.4 m | 75.0% |

The Dutch adjustment added 0.30 m to predicted gain per metre below the UK baseline anchor. It reduced the UK empirical forecast’s average absolute error in mean gain across the two German groups from 39.2 to 18.1 m. It increased the error in the fraction reaching 26 m from 19.3 to 46.2 percentage points. The primary conditional ParticleGAN’s corresponding errors were 46.5 m and 62.7 points. Its predicted between-group difference in response was 2.9 points, versus 24.6 observed. Identifying the group with the larger mean gain did not produce accurate probabilities of response. [External measurements](external.csv) · [Dutch regression with post-treatment covariates held fixed](https://doi.org/10.1136/thoraxjnl-2018-211931)

In the registry the lower-distance group went from a mean 98.8 to 199.7 m, while the other went from 271.9 to 295.9 m. The initially weaker walkers remained substantially more limited. A ≥7-point improvement in respiratory health status occurred in 12/54 and 89/365, respectively. Pneumothorax occurred in 8/54 and 51/365, exacerbations in 7/54 and 29/365, and death in 0/54 and 2/365. The published counts permit **18 to 26** initial very-low-distance recipients to have gained ≥26 m without pneumothorax. The study does not identify which people had both outcomes. Entry required optimized treatment, verified smoking cessation for over three months, FEV₁ <45% predicted, residual volume >180% predicted and specialist evaluation of emphysema anatomy and collateral airflow. Rehabilitation participation and complete walking measurements across the original registry were unavailable. [Safety and overlap bounds](safety.csv) · [Registry selection and limitations](https://pmc.ncbi.nlm.nih.gov/articles/PMC11726540/)

IMPACT randomized people with severe *homogeneous* emphysema and little or no collateral ventilation, a baseline walk ≥150 m and smoking cessation for more than eight weeks. At six months mean walking change was +21.3 m with valves and −7.1 m with standard care. Responder rates were 45.2% versus 22.0%, consistent with 19/42 and 11/50 assessed (43 and 50 randomized). The trial used last observation carried forward for missing follow-up data. It provides a controlled comparison for its enrolled population. Its entry criterion leaves the ≤140 m population outside that comparison. [IMPACT baseline characteristics](https://doi.org/10.1164/rccm.201607-1383OC) · [IMPACT Table 1 and eligibility](https://doi.org/10.1159/000517034)

## What the baseline can support

Subtracting the German baseline mean from the follow-up mean gives gains of 100.9 and 24.0 m, while Table 3 prints 100.0 and 21.7 m. Neither discrepancy fits rounding to one decimal place. We retain Table 3 for scoring the change endpoint. Table 4 counts yield 23.6% in the higher-distance group, while the authors print 23%. Without confirmation that the three variances describe exactly the same pairs, the within-group association of starting distance with gain cannot be recovered reliably. The model’s individual rankings therefore have no validation here. [Paired-data audit](paired_audit.csv) · [German primary article](https://doi.org/10.1183/23120541.00410-2024)

Park et al. published individual baseline and follow-up walks in Tables 2 and 4. All seven were men with smoking histories. One underwent the procedure for a persistent air leak after spontaneous pneumothorax. Of the other six, one was measured at three months after post-procedure pneumothorax and the rest at one month. For UK training, the 17 recipients with confirmed absent collateral ventilation and the 12 measured crossover participants are disjoint. The UK anchor uses arm-level baseline means, since individual baseline–change pairs were unavailable for those 29. The Dutch slope adjusts for post-treatment muscle, fat and residual-volume changes and was used as a sensitivity assumption. [Korean participant tables](https://doi.org/10.3346/jkms.2014.29.10.1404) · [UK source audit](../valve_walking/README.md)

All 16 fits used the same ALZ Unified v17 recipe, both settings and both seeds on the verified latest ParticleGAN 0.16.2 wheel. Forecasts were frozen before extraction of the external outcome tables. The public registry’s direction of association was known during design. We integrated over baseline-distance distributions matching the German means and standard deviations because individual distances were unavailable. Using just the stratum means gave 100% predicted response in both groups. The primary two-seed forecast for the higher group was 96.1%, 97.0% and 97.1% at 750, 1,500 and 3,000 updates. Both final settings produced the same primary endpoints. Refitting only the five elective people measured at one month predicted 100% response in both groups. Adding the non-elective case produced 100% and 97.9%. Generated samples do not increase the number of treated people. [Generated predictor coverage](support.csv) · [All sensitivities](scores.csv)

After scoring, we checked whether the missing distribution of baseline distances could explain the overprediction. We minimized and maximized each frozen forecast over **every distribution of whole-metre starting distances on the specified ranges** with the published mean and standard deviation. Even the minimum predicted response was 100% for the ≤140 m group and 78.5% for the higher group. In the higher group the smallest predicted mean gain was 61.2 m, versus 21.7 m reported. Changing the mix of starting distances within those constraints cannot reconcile the model with the registry. [Bounds and the distributions attaining them](moment_bounds.csv)

## Reproduction

Use the [pinned model environment](../../requirements.txt) with pandas, SciPy, lxml, Matplotlib and Poppler. From this directory, the following commands check the sources, models, forecasts, clinical tables and scores. Commands with `--write` regenerate their outputs. The figure command creates a separate copy.

```bash
python source.py /tmp/valve-assessment
python baseline.py /tmp/valve-assessment
OPENBLAS_NUM_THREADS=1 python fit.py --jobs 4
python forecast.py
python external.py /tmp/valve-assessment
python score.py
python checks.py /tmp/valve-assessment
python bounds.py
python figure.py /tmp/valve-assessment/walking.png
```
