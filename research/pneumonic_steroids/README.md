# Clinical reassessment and systemic steroids in COPD exacerbation with pneumonia

Among 526 patients still at Kameda Medical Center after day three, 26 of 309 without documented clinical stability subsequently died in hospital (8.4%), compared with 1 of 217 who had stabilized (0.5%). The absolute difference was 8.0 percentage points (95% CI 4.6 to 11.6). An admission-only ParticleGAN missed 230 of the 316 patients who lacked documented stability by day three when given 133 priority review slots. Measured recovery deserves a place in reassessment. The cohort does not establish whether an additional review improves survival. [Landmark outcomes](landmark.csv) · [Frozen predictions](forecasts.csv) · [Protocol](PROTOCOL.md)

![Subsequent in-hospital mortality by observed day-three stability in two hospital sets, and adjusted differences in day-three stability associated with steroid exposure.](outcomes.png)

## What was measured

The 1,237 patients were admitted to five Japanese hospitals with a COPD exacerbation and pneumonia. Median age was 80 years and 1,114 were men. The study excluded people requiring intubation or vasopressors on admission and those already on daily systemic steroids. Stability required temperature, heart rate, systolic pressure and oxygenation to meet prespecified thresholds on room air or the patient's preadmission oxygen flow. Smoking status, spirometric severity, eosinophils, steroid start times and individual doses are absent from the public file. Steroid exposure means any systemic use during the stay. Several oral and intravenous regimens were used. [Original cohort and definitions](https://doi.org/10.2147/COPD.S271844) · [Patient file and dictionary](https://doi.org/10.5061/dryad.m63xsj3zd)

## What could be predicted at admission?

The model learned from 703 people at four hospitals. Kameda contributed only baseline measurements until the 534 individual forecasts were committed. The nine predictors cover age, sex, dependence in daily activities, wheeze, urea nitrogen, respiratory rate, mental status, heart rate and prior home oxygen. Preprocessing used the development patients. Synthetic and observed data had equal total weight within each outcome class. The fitted logistic model predicted the chance of lacking documented stability by day three. The fixed capacity of 133 reviews is an evaluation scenario. [Forecast commit](https://github.com/difflabai/copd-perturb-gan/commit/5b01f79525e8b92bb93e5a9cfe4cbb3baffa252c) · [ALZ formulation](../replication_priorities/inputs/formulation.json)

| Admission rule | Patients identified out of 316 at 133 reviews | Predicted risk on average | Brier error, lower is better | AUROC |
|---|---:|---:|---:|---:|
| Training prevalence, share ties | 78.7 | 55.5% | 0.243 | 0.500 |
| Four-item bedside severity count, share ties | 86.6 | 52.9% | 0.244 | 0.543 |
| Logistic regression on observed patients | 83 | 54.3% | 0.253 | 0.540 |
| ParticleGAN-augmented logistic regression | 86 | 54.8% | 0.253 | 0.549 |

Observed risk was 59.2%. Compared with the real-only regression, the augmented model identified three additional patients (paired 95% bootstrap interval −1 to +7) with a Brier difference of +0.00014 (−0.00138 to +0.00168). It missed the prespecified criteria for use in triage. At 750, 1,500 and 3,000 updates it identified 84, 86 and 86 cases. Fresh sampling identified 84. Both formulation variants gave identical forecasts here. Excluding the four Kameda records with stability on day zero retained 86 detections in 132 slots. The bedside score uses four available components of pneumonia severity and omits blood pressure. Fractional counts represent ties. [All checkpoints and sensitivity](scores.csv) · [Paired model differences](comparison.csv)

## What changed once day three was observed?

| Patients still hospitalized after day three | Subsequent in-hospital deaths, delayed vs early stability | Live discharge by day seven, delayed vs early stability |
|---|---|---|
| Four development hospitals | 40/380 (10.5%) vs 1/304 (0.3%) | 22/380 (5.8%) vs 66/304 (21.7%) |
| Kameda | 26/309 (8.4%) vs 1/217 (0.5%) | 24/309 (7.8%) vs 52/217 (24.0%) |

Both hospital sets showed a 16 percentage-point gap in live discharge by day seven. This comparison starts after day three and uses only patients still in hospital. The endpoint includes people who never had documented stability. In the full cohort, 17 patients with no stability by day three had already left the hospital or died by then, including 14 recorded deaths. Twelve records show day-zero stability despite the published exclusion. Three list a stability time after the end of the stay, all beyond day three. Two list both death and discharge and seven list neither. Live discharge requires recorded discharge without recorded death. [Counts and intervals](landmark.csv) · [Coding checks by site](coding.csv)

## Does admission wheeze identify a steroid-responsive subgroup?

Steroids were given to 290/385 patients with wheeze and 368/852 without it. Use varied from 17% to 75% by hospital. Unadjusted, 272/658 steroid recipients and 259/579 other patients reached stability by day three. We weighted patients according to how often people with similar admission findings and hospital received either treatment. The resulting estimates describe associations in the population where the prescribing groups overlap. [Observed outcomes by hospital](clinical.csv) · [Adjusted rates, balance and effective sample sizes](associations.csv)

| Group | Adjusted stable by day three, steroid use | Adjusted stable by day three, no use | Difference per 100 (95% interval) |
|---|---:|---:|---:|
| All admissions | 38.3% | 45.4% | −7.1 (−13.2 to −1.8) |
| No wheeze | 36.3% | 48.3% | −12.0 (−18.2 to −5.5) |
| Wheeze | 43.6% | 35.7% | +7.8 (−4.6 to +18.8) |

The difference between the two wheeze strata was 19.8 per 100 (95% interval 6.6 to 33.2). In an exploratory split, the difference was 24.4 per 100 in the four development hospitals and 19.8 at Kameda (Kameda interval −0.04 to +37.7). Only 29 wheezing patients in the four development hospitals went without steroids. Within each stratum the weighted analysis balanced measured admission differences. A clinician could have started steroids after delayed recovery, and severity, eosinophils and other unmeasured indications could explain the observed pattern. This supports stratifying a randomized comparison by wheeze and recording treatment start, subsequent stability and harms. It supplies insufficient evidence to select steroids by wheeze. [Hospital sensitivity](site_check.csv)

The apparent early advantage among people with wheeze did not carry over to later outcomes. In exploratory overlap-weighted comparisons, steroid recipients with wheeze were 5.3 percentage points less likely to leave hospital alive by day seven (95% interval −13.6 to +3.7) and 1.8 points more likely to die in hospital (−2.8 to +6.5). Both estimates are imprecise. [Adjusted discharge and mortality outcomes](later_outcomes.csv)

In the original charts, new insulin use was reported in 48/658 steroid recipients and 28/579 other patients. The public CSV omits this field. A subsequent Japanese database study using steroid initiation within two days found an adjusted 30-day mortality difference of +2.65 per 100 (95% CI −1.23 to +6.54). In the Swiss STEP randomized trial in broader hospitalized pneumonia, median stability time was 3.0 days with prednisone and 4.4 with placebo, with insulin-treated hyperglycemia in 19% versus 11%. Its prespecified analysis found no clear treatment interaction with a previous COPD diagnosis. The ATS pneumonia guideline distinguishes nonsevere and severe pneumonia and allows separate indications for systemic steroids, including COPD. [Original harms](https://doi.org/10.2147/COPD.S271844) · [Japanese database study](https://doi.org/10.1371/journal.pone.0290647) · [STEP trial](https://doi.org/10.1016/S0140-6736(14)62447-8) · [ATS guideline](https://doi.org/10.1164/rccm.202507-1692ST)

## Reproduce

From the repository root, install the pinned requirements. These commands download the public archive copy, verify the file and the released ParticleGAN wheel, refit all eight archives and compare their arrays, restore the generators, and check every output against its committed version. The propensity intervals resample patients within the same hospital and wheeze stratum. They describe patient sampling within these five sites.

```sh
python -m pip install -r research/pneumonic_steroids/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
study=research/pneumonic_steroids
cache=/tmp/pneumonic-copd
python -B "$study/fit.py" "$cache" --jobs 8
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/landmark.py" "$cache"
python -B "$study/associations.py" "$cache"
python -B "$study/site_check.py" "$cache"
python -B "$study/plot.py" "$cache/outcomes.png"
cmp "$cache/outcomes.png" "$study/outcomes.png"
```
