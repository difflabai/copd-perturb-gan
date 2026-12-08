# Choosing a mucolytic after discharge for a COPD exacerbation

In a 52-person randomized trial at Respira Lung Hospital in Yogyakarta, **the data do not support using ParticleGAN to choose acetylcysteine or ambroxol for an individual patient**. We froze a choice for each of the 26 later recruits using only their age, starting cough scores and COPD Assessment Test (CAT) score. On the randomized treatment actually received, 6/12 acetylcysteine patients and 7/14 ambroxol patients improved in both cough and health status. The model's estimated advantage over either fixed drug choice was uncertain. [Participant records](https://doi.org/10.6084/m9.figshare.32515368.v1) · [Frozen choices](https://github.com/difflabai/copd-perturb-gan/commit/90ba0b682aa025bf5d2411580a8c50a8c275a995)

**Ambroxol merits a blinded comparison for complete cough relief.** At day 15, 20/26 assigned ambroxol reported neither daytime nor nighttime cough, compared with 9/26 assigned acetylcysteine. The ambroxol group began with milder nighttime cough and 23/26 received all three maintenance inhaler classes, compared with 9/26 on acetylcysteine. Our exploratory analysis accounting for starting symptoms and concurrent therapy gave an imprecise estimate. The study cannot determine whether either mucolytic adds benefit to usual care alone. [Cough resolution](resolution.csv) · [Concurrent treatment](concurrent_therapy.csv)

![Randomized symptom differences and held-out differences in joint improvement for the model versus fixed drug choices or logistic regression. Bars give 95% intervals.](choices.png)

## What did patients receive and report?

The trial assigned oral acetylcysteine (NAC) 200 mg or ambroxol (AMB) 30 mg every eight hours for 14 days after discharge. The protocol specified an independent randomized sequence and sealed envelopes. Patients and treating clinicians knew the assignment. Separate assessors collected symptom scores. The source protocol specified daytime and nighttime cough change at day 15 and CAT change at day 30. Its analysis plan lists TCTR20260523016 and is dated March 2026, after the protocol's October 2025–February 2026 study period. We used the author-deposited data and documents. [Protocol and statistical analysis plan](https://doi.org/10.6084/m9.figshare.32515440.v1) · [CONSORT flow](https://doi.org/10.6084/m9.figshare.32515509.v1)

Our prespecified joint target required a fall of at least one point in the mean of daytime and nighttime cough and at least two points in CAT. The cough threshold and the joint definition were study choices. Two CAT points is a published estimate of a meaningful individual change. The workbook contains baseline scores for all 52 randomized patients and both endpoints for 50. All 150 recorded change fields agreed with subtraction of the original scores. One person on NAC was rehospitalized and one on AMB was lost to follow-up. Neither had a follow-up score. Both count as lacking documented improvement. [Our protocol](PROTOCOL.md) · [CAT threshold study](https://pubmed.ncbi.nlm.nih.gov/24621681/) · [Source checks](source_audit.csv)

| Documented outcome | Acetylcysteine | Ambroxol | NAC minus AMB, percentage points (95% CI) |
| --- | ---: | ---: | ---: |
| Cough improved | 18/26 | 19/26 | −3.8 (−27.2 to +20.0) |
| CAT improved | 20/26 | 19/26 | +3.8 (−19.3 to +26.5) |
| Both improved | 17/26 | 14/26 | +11.5 (−14.3 to +35.4) |
| Both improved, later recruits | 6/12 | 7/14 | 0.0 (−33.8 to +33.8) |
| Both improved, current or former smokers | 8/14 | 7/11 | −6.5 (−38.9 to +29.0) |

Both withdrawals were recorded as never-smokers. Allowing either possible joint outcome for each withdrawal changes the full-cohort observed difference to between +7.7 and +15.4 points. Those are bounds on missing outcomes in these 52 people. Sampling uncertainty is wider. Only 25 participants reported current or former smoking, including six current smokers. Pack-years, cessation timing and spirometric severity are unavailable. [Arm counts](clinical.csv) · [Intervals and smoking subgroups](effects.csv) · [Missing-outcome bounds](bounds.csv)

## Why did cough relief look different from overall recovery?

Among the 25 completers in each arm, mean daytime cough fell 1.40 points on NAC and 1.76 on AMB. Mean nighttime cough fell 1.36 and 1.12 points respectively. The average of the two fell 1.38 and 1.44 points. The unadjusted advantage for AMB on mean cough change was 0.06 points (95% CI −0.46 to +0.58). CAT fell 3.88 points on NAC and 3.28 on AMB, a difference of +0.60 in improvement (−1.59 to +2.79). Starting nighttime cough averaged 2.19 on NAC and 1.31 on AMB across all randomized patients. A group starting closer to zero can have more people symptom-free even when mean improvements are similar. [Baseline scores](clinical.csv) · [Measured changes](effects.csv)

The complete-resolution comparison was added after looking at the scores. The AMB advantage was +42.3 percentage points (95% CI +15.3 to +61.7) overall and +22.6 points in later recruits (−14.1 to +52.2). All 11 assessed AMB recipients in the development half recorded zero for both cough scores, versus nine of 14 later recipients. These are patients at one hospital, and the exploratory comparisons share participants. [Cough resolution by enrollment period](resolution.csv)

To compare starting severities, we estimated differences in mean cough improvement. Adjusting for starting mean cough gave AMB a 0.51-point advantage (95% CI +0.16 to +0.86). Within six exact starting-score strata containing at least two people per arm, the estimate was +0.52 (+0.10 to +0.94) across 47 completers. The other three started with mean cough above 3 and all received NAC. Adding concurrent triple inhaler use and antibiotics to the regression gave +0.45 (−0.04 to +0.93). The workbook does not establish when the other drugs started. This last adjustment is a sensitivity analysis and cannot isolate the mucolytic's effect. [Severity adjustment](baseline_adjusted.csv) · [Exact score groups](cough_strata.csv) · [Common-score estimate](same_baseline.csv) · [Concurrent treatments](concurrent_therapy.csv)

Median apparent use was 42 of 42 tablets in each arm, inferred from medication remaining. The workbook labeled 19/25 assessed NAC patients and 18/25 AMB patients adherent. Antibiotics were listed for 18/26 and 23/26 respectively. The workbook lacks systematic adverse-event data, follow-up spirometry, walking tests and subsequent exacerbation surveillance. The single readmission cannot establish comparative safety. [Exposure counts](exposure.csv)

## Did predicting both treatments improve the choice?

We trained separate joint distributions in the first 26 recruits. Thirteen NAC and 11 AMB recipients had both outcomes. We estimated each held person's probability of documented improvement from generated patients with similar baseline features, allowing for incomplete development follow-up in each arm. The primary model chose NAC for 15 people and AMB for 11. Real-only logistic regression also chose NAC 15 times, but the two methods disagreed for ten people. Seventeen randomized assignments matched the ParticleGAN choice. Seven of those 17 met the joint outcome. Because each patient received only one drug, this count alone cannot measure the value of applying the choice to everyone. [Predictions](forecasts.csv) · [Protocol commit](https://github.com/difflabai/copd-perturb-gan/commit/a446407790534f31455f7358b3010108e0e63766)

| Rule in the held cohort | Assigned NAC by rule | Estimated joint improvement | Estimate without regression adjustment |
| --- | ---: | ---: | ---: |
| Always AMB | 0/26 | 49.6% | 50.0% |
| Always NAC | 26/26 | 48.7% | 50.0% |
| Real-only logistic | 15/26 | 31.1% | 45.2% |
| Primary ParticleGAN, 3,000 updates | 15/26 | 31.9% | 54.8% |

The primary estimator combines the same frozen logistic outcome forecasts for all rules with residuals from randomized assignments that match each rule. The unadjusted estimator uses assignment probabilities and observed outcomes alone. The model's estimated advantage was −17.7 percentage points over always AMB (paired 95% interval −42.4 to +6.3), −16.9 over always NAC (−38.9 to +5.2), and +0.8 over logistic (−14.3 to +16.3). With only 26 held patients, adjustment substantially changes the estimates. The adoption rule required evidence of improvement over all three alternatives. [Policy values](policy.csv) · [Paired comparisons](paired.csv)

Assigned-arm Brier error was 0.320 for ParticleGAN, 0.257 for logistic and 0.291 for the development arm means (lower is better). At 750, 1,500 and 3,000 updates ParticleGAN chose NAC for 26, 19 and 15 patients. Fresh draws changed two final choices. The reference settings yielded the same forecasts for each checkpoint. The synthetic rows added no randomized participants. [Checkpoint results](policy.csv) · [Paired choice changes](paired.csv)

## What would change the treatment decision?

An earlier 60-person prospective cohort at the same hospital also compared the drugs after discharge. Mean morning and night cough improvements at day four were 1.10 and 1.53 points with NAC and 0.87 and 1.13 with AMB. Day-30 CAT improvement averaged 2.43 and 2.90 points respectively. That observational comparison at an earlier cough time supplies no independent replication of day-15 resolution. A separate placebo-controlled trial in 50 hospitalized COPD patients with at least ten pack-years found similar breathlessness and lung-function recovery and a median stay of six days in both arms using NAC 600 mg twice daily. It tested a higher dose starting during admission. [Earlier same-hospital cohort](https://jsfk.ffarmasi.unand.ac.id/index.php/jsfk/article/view/1524/0) · [Randomized acute-treatment trial](https://pubmed.ncbi.nlm.nih.gov/15581425/)

Long-term prevention addresses a different decision. In PANTHEON, one year of NAC 600 mg twice daily in moderate-to-severe COPD yielded 1.16 versus 1.49 exacerbations per patient-year on placebo. A separate two-year, 968-person randomized trial in mild-to-moderate COPD found no clear improvement in either total exacerbation rate or pre-bronchodilator FEV₁ on the same dose. Neither trial compared ambroxol during recovery. A useful follow-up to the discharge study would blind treatment, record background inhalers before randomization and prespecify complete cough relief, CAT, adverse effects and rehospitalization. A usual-care-only group would allow estimation of benefit beyond recovery on standard therapy. [PANTHEON](https://pubmed.ncbi.nlm.nih.gov/24621680/) · [Two-year randomized trial](https://pubmed.ncbi.nlm.nih.gov/39349461/)

## Reproduction

The source reader verifies Luthfiah Pertiwi and colleagues' uploaded workbook by SHA-256. The fit command checks the installed ParticleGAN sources against the current PyPI wheel and uses the exact ALZ Unified v17 specification, two variants, seeds 22 and 251, and 750/1,500/3,000 updates. Eight fits are saved with generator, critic and prior state. A clean replay re-downloads the workbook, refits and compares every array, restores the generators and checks every table. All reported effects have positive values in the direction indicated in the table headers. Risk-difference intervals use Newcombe's method. Continuous unadjusted differences use Welch intervals, adjusted differences use HC3 standard errors and t intervals, and policy intervals resample held patients within their randomized arms. Exploratory intervals have no multiplicity adjustment. [Data authors and source](https://doi.org/10.6084/m9.figshare.32515368.v1) · [Formulation](../replication_priorities/inputs/formulation.json) · [ParticleGAN 0.16.2](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/mucolytic_choice/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/mucolytic_choice/fit.py /tmp/copd-mucolytics --jobs 8
python -B research/mucolytic_choice/predict.py /tmp/copd-mucolytics
python -B research/mucolytic_choice/evaluate.py /tmp/copd-mucolytics
python -B research/mucolytic_choice/cough.py /tmp/copd-mucolytics
python -B research/mucolytic_choice/plot.py /tmp/copd-mucolytic-choices.png
```
