# Can hospital history identify who benefits from home high flow in COPD?

**The held-out data do not justify allocating devices with ParticleGAN.** We trained on 100 people in a Danish randomized trial and froze predictions for a different 100 before scoring them. With 30 devices available, ParticleGAN and logistic regression agreed on 29 offers. Compared with giving priority to the people with the most previous admissions, the ParticleGAN rule yielded an estimated **2.3 more people hospitalized per 100**, with a 95% interval spanning 5.0 fewer to 10.0 more. The underlying control records also have a feature that makes any apparent admission benefit difficult to interpret. [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/80586fafd6b7b175982e593ca6fbe33ab62b8487) · [Paired estimates](paired.csv)

**Prevention of COPD flare-ups is the better-supported treatment use.** The Danish randomized trial found 3.12 versus 4.95 flare-ups per patient-year with high flow added to long-term oxygen versus oxygen alone. An independent Japanese trial in stable hypercapnic COPD found 1.0 versus 2.5 moderate or severe flare-ups over 52 weeks. Both trials leave substantial uncertainty about preventing hospitalization. Neither trial tested model-based device allocation. [Danish trial](https://doi.org/10.2147/COPD.S159666) · [Japanese trial, Table 2](https://doi.org/10.1164/rccm.202201-0199OC)

![Left panel shows paired differences between ParticleGAN and five equal-capacity rules. Right panel shows how the randomized contrast in recorded admissions changes under two interpretations of the control column. Bars show 95% bootstrap intervals.](admissions.png)

## What did the model predict?

The Danish trial randomized 200 adults with COPD and chronic hypoxemic respiratory failure who were already on long-term oxygen. The hospital outcome came from records. The published study defines a COPD-related admission as at least 24 hours of inpatient contact meeting its diagnosis criteria. The deposited workbook provides anonymous participant codes, prior hospital admissions and inpatient days, and follow-up event totals. It lacks individual smoking history, dose of oxygen, lung function, mortality and time under observation for both arms. Device days are available for the high-flow group only. [Workbook](https://doi.org/10.5278/ebe30ad7-292e-4217-9182-9cc4509723e2) · [Trial methods](https://doi.org/10.2147/COPD.S159666)

The enrollment-code hash split reserved 50 people per randomized arm. For each held participant, we estimated the chance of any recorded admission under high flow plus oxygen and under oxygen alone, using prior admission count and bed-days. Separate arm models used the current ParticleGAN 0.16.2 wheel and the same Unified v17 settings as ALZ. Each seed generated 4,096 draws per checkpoint. We combined real and generated development rows with equal total weight to fit each logistic readout. The ranking used predicted absolute risk reduction. We selected the 30-device capacity and five-person-per-100 minimum advantage before inspecting held outcomes. This was a retrospective split of public data. The published overall trial result was already known. [Protocol](PROTOCOL.md) · [ALZ settings](../replication_priorities/inputs/formulation.json) · [Forecast code](predict.py)

| Held-out forecast | Mean predicted admission risk | Assigned-arm Brier error |
| --- | ---: | ---: |
| Training arm means | 54.0% | 0.239 |
| Logistic regression on real records | 50.8% | 0.217 |
| ParticleGAN plus logistic regression, 3,000 updates | 53.0% | 0.213 |

A lower Brier error indicates more accurate probabilities. The workbook recorded 28/50 high-flow patients and 35/50 controls with any admission in the held half. ParticleGAN predicted averages of 40.2% and 65.7% for those arms. All three methods underestimated overall risk. Restoring the final generators reproduced the saved samples exactly. Drawing fresh noise changed no final offers. Across the two reference variants the choices were identical at matching checkpoints. Five of the 30 offers changed between 750 and 3,000 updates. [Calibration by arm and checkpoint](calibration.csv) · [Forecasts and offers](forecasts.csv)

| Comparator, 30 devices per 100 | Estimated people spared an admission by using ParticleGAN instead, per 100 (95% interval) |
| --- | ---: |
| Lottery | +4.5 (−3.1 to +12.1) |
| Real-only logistic regression | +2.1 (0.0 to +6.1) |
| Risks grouped by any prior admission | −2.2 (−8.0 to +3.3) |
| Most previous admissions | −2.3 (−10.0 to +5.0) |
| Most previous bed-days | −1.9 (−9.4 to +5.1) |

These are estimated differences between rules. Each person received only one randomized treatment. All rules used the same frozen logistic adjustment, known 1:1 assignment probability and fractional offers for ties. The intervals use 4,000 participant resamples within randomized arm and hold the learned rules fixed. Without outcome-model adjustment the comparison with most previous admissions changes sign to 3.8 fewer per 100. No comparator cleared the prespecified adoption threshold. [Rule values](policy.csv) · [Paired differences](paired.csv)

## Why the admission column matters

Among the 44 controls with a prior admission, all 44 had at least as many admissions during the study as before it. Across all 100 controls, both admission count and bed-days increased in 44 and each was unchanged in 56. Neither measure fell for anyone. In the high-flow arm, admission counts fell in 36 people and hospital days fell in 43. The workbook stores the control counts as numbers with no formula explaining their derivation. The published supplementary figure reproduces the approximate control means of 0.9 prior and 1.7 in-study admissions, but it does not establish how the individual rows were constructed. [Column audit](column_audit.csv) · [Supplementary figure S1](https://doi.org/10.1371/journal.pone.0227221.s001)

| Across all 100 people per arm | High flow plus oxygen | Oxygen, column as printed | Oxygen, if the column included prior events |
| --- | ---: | ---: | ---: |
| People with any admission | 49 | 68 | 44 |
| Admission count | 87 | 169 | 80 |
| Hospital bed-days | 614 | 1,133 | 606 |

We tested the cumulative interpretation after seeing the pattern, subtracting each control's baseline from the printed follow-up total and keeping all frozen predictions and offers. Both interpretations fit the nonnegative counts. Under subtraction the apparent 19-per-100 reduction in the risk of admission changes to five more per 100 on high flow. The primary model gives an estimated 13.1 more people hospitalized per 100 than a lottery in that scenario (95% interval 3.7 to 22.2 more). This scenario is an unverified sensitivity analysis. Source-period confirmation or separately dated admissions would settle which endpoint the model predicted. The original randomized analysis adjusted for baseline, age, sex and time observed and reported **1.08 versus 1.22 admissions per patient-year, p = 0.373**. Our raw counts lack the exposure time needed to reproduce those rates. [Coding sensitivity](encoding_sensitivity.csv) · [Frozen-rule sensitivity](encoding_policy.csv) · [Original trial, Fig. 2C](https://doi.org/10.2147/COPD.S159666)

On the printed data, previous admission appears to identify a substantial benefit. In people previously hospitalized, 30/55 high-flow patients and 44/44 controls had a recorded study admission. Among patients without a prior admission the counts were 19/45 and 24/56. The apparent additional benefit in the previously hospitalized subgroup was 44.8 percentage points (95% interval 22.4 to 68.5). In that subgroup, mean admission count fell by 0.93 on high flow and rose by 0.73 in controls. A full-cohort linear adjustment for the two baseline hospital measures gives 0.93 fewer printed admissions per person (0.52 to 1.30). All of those contrasts depend on the same control column. [Measured outcomes](clinical.csv) · [Subgroup contrasts](contrasts.csv) · [Baseline adjustment](baseline_adjusted.csv)

## Does frequent exacerbation identify an admission benefit?

The workbook records 289 flare-ups in 100 people on high flow versus 444 in 100 controls during the study. The post-hoc publication proposed that people with at least two prior exacerbations may benefit most. The active arm included 68 such people. In controls only 55/100 have a numeric baseline exacerbation count, of whom eight qualify. The 55 values average 0.58, while Figure S1 shows an overall control baseline near three. Even taking the recorded cells at face value, assigning the 45 missing histories to either group can move the apparent additional *admission-risk* benefit in frequent exacerbators from −25.9 to +61.2 percentage points. Those are bounds on these records, before sampling uncertainty. The supplementary group comparison used the overall controls. An individual treatment-selection claim needs complete, comparable pretreatment histories. [Missing-history analysis](history_bounds.csv) · [Subgroup publication](https://doi.org/10.1371/journal.pone.0227221) · [Supplementary comparison](https://doi.org/10.1371/journal.pone.0227221.s002)

## What treatment decision survives?

The independent Japanese trial enrolled 104 adults on long-term oxygen with stable daytime hypercapnia and a recent moderate or severe exacerbation. Oxygen alone had 2.85 times the adjusted moderate/severe event count of high flow plus oxygen (95% CI 1.48 to 5.47). For severe events alone, the ratio was 1.54 (0.74 to 3.22). Use averaged 7.3 hours/day. In Denmark use averaged six hours/day, 14% stopped the device in the first month, and one-year mortality was 15% with high flow and 12% in controls. The Danish workbook records an average of 247.6 device days, including use beyond 365 days in some participants. Dividing event counts by use time would mix adherence with prognosis. For people resembling these trial populations, flare-up prevention is a reason to evaluate home high flow alongside treatment burden. The present model cannot support a hospital-admission claim or determine who should receive a scarce device. [Japanese randomized trial](https://doi.org/10.1164/rccm.202201-0199OC) · [Danish randomized trial](https://doi.org/10.2147/COPD.S159666)

## Reproduce

From the repository root, install the pinned dependencies in [requirements.txt](requirements.txt). The following commands redownload the checksum-verified author workbook into a cache. The default mode verifies each tracked artifact. Use the study's Python environment and single-threaded numerical libraries for exact replay.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/home_high_flow/fit.py /tmp/copd-home-hf --jobs 8
python -B research/home_high_flow/predict.py /tmp/copd-home-hf
python -B research/home_high_flow/evaluate.py /tmp/copd-home-hf
python -B research/home_high_flow/audit.py /tmp/copd-home-hf
```
