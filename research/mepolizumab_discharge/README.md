# Mepolizumab for stable COPD and after hospital discharge

In stable, exacerbation-prone COPD with high eosinophils despite triple inhaled therapy, mepolizumab prevented about 21 moderate or severe exacerbations per 100 patient-years. Starting it at discharge in a separate high-risk group produced no clear gain in time alive before a first readmission. The maintenance trial supports prevention of flare-ups in people matching its eligibility. The discharge trial offers little evidence for using the drug specifically to keep people out of hospital after an admission. Neither trial measured recovery of lost lung structure. [MATINEE](https://doi.org/10.1056/NEJMoa2413181) · [COPD-HELP](https://pubmed.ncbi.nlm.nih.gov/40305842/)

![First-exacerbation benefit in the maintenance trial and event-free survival at four-week visits after discharge](trial_outcomes.png)

## Forecasting maintenance benefit from earlier trials

We trained the ALZ primary and challenger on the high-eosinophil METREX stratum and METREO, using only the 100-mg and placebo arms. Equal-weighted training used seven interval hazards in each of two arms in two trials, with an eight-week exposure scale. These are 28 aggregate readings from two trials. Treatment arm was the only condition. Each generated arm hazard was applied over time. We locked both absolute forecasts and coefficients for predicting treated risk given the target placebo curve. The protocol discloses the published headline results seen before the lock. [Frozen design](PROTOCOL.md) · [Numerical lock](https://github.com/difflabai/copd-perturb-gan/tree/28d57969f614dd114ce4e328a78455ea87ae456d/research/mepolizumab_discharge) · [Earlier maintenance trials](https://doi.org/10.1056/NEJMoa1708208)

MATINEE randomized 804 participants receiving triple therapy. Screening eosinophils had to reach 300/µL, with a second qualifying historical or screening measurement of at least 150/µL. At week 52, first moderate/severe exacerbation risks were 46.1% on mepolizumab (95% CI 41.2–51.2%) and 53.4% on placebo (48.5–58.5%). The absolute difference was 7.3 percentage points. Time to the first event had a hazard ratio of 0.77 (0.64–0.93). The primary recurrent exacerbation rate was 0.80 versus 1.01 per person-year, rate ratio 0.79 (0.66–0.94). Emergency-department or hospital exacerbations were 0.13 versus 0.20 per person-year, a secondary result below the first unsuccessful test in the hierarchy. [MATINEE results and eligibility](https://clinicaltrials.gov/study/NCT04133909?tab=results)

Mean absolute errors below give each of the seven prespecified visits equal weight. “Benefit” is the placebo minus active risk difference. The last column supplies the actual MATINEE placebo risk at each visit and transfers the locked cumulative hazard ratio. No MATINEE active-arm values enter any forecast. The two-arm error averages the placebo and active errors. [Observed curves](matinee_curve.csv) · [Forecasts by visit](evaluation.csv) · [All checkpoints, seeds and repeat draws](scores.csv)

| Forecast | Predicted week-52 benefit, points | Two-arm error, points | Benefit error, points | Benefit error given target placebo, points |
|---|---:|---:|---:|---:|
| ParticleGAN primary | 0.33 | 10.37 | 6.01 | 6.03 |
| ParticleGAN challenger | 0.37 | 10.78 | 5.98 | 6.00 |
| Constant hazard by arm | 9.86 | 10.24 | 1.90 | 1.11 |
| Pointwise mean of earlier trials | 9.70 | 15.45 | 1.97 | 1.34 |
| METREX | 10.60 | 17.88 | 3.16 | 2.00 |
| METREO | 8.80 | 13.02 | 2.64 | 1.75 |
| Equal treatment risks | 0.00 | 19.58 | 6.29 | 6.29 |

The primary forecast placed placebo at 66.8% and active at 66.4% by one year. Even when supplied the observed placebo risk of 53.4%, it forecast 53.1% active. The constant-ratio comparator anchored to placebo gave 44.2%, against 46.1% observed. Across 750, 1,500 and 3,000 updates and two sampling repeats, primary seed-average benefit errors ranged from 6.00 to 6.17 points. This is one target trial with correlated time points. It gives no validated way to select individual responders.

## What happened after discharge

COPD-HELP randomized 119 people per arm to 100 mg mepolizumab or placebo every four weeks, initiated at discharge. All had smoked at least ten pack-years, used inhaled steroids and had an eosinophil count of at least 300/µL during the prior year. Oral steroids before admission can suppress a current count. Mean age was 69 years, 22% currently smoked, 67% had a prior-year hospitalization and 94% used triple therapy. Eighteen participants entered a pandemic-related shortened follow-up schedule. Nine were censored before protocolized follow-up ended. [Manuscript, Figures 2–5](https://figshare.le.ac.uk/articles/journal_contribution/28920905) · [Registered outcomes](https://clinicaltrials.gov/study/NCT04075331?tab=results)

| Horizon | Alive without first readmission, active / placebo | First-event risk difference, active minus placebo | Mean extra days before first readmission or death |
|---|---:|---:|---:|
| 12 weeks | 70.0% / 69.4% | −0.6 points | +3.8 |
| 24 weeks | 50.7% / 52.8% | +2.1 points | +2.1 |
| 48 weeks | 34.0% / 31.1% | −2.8 points | −2.0 |

At 48 weeks the mean time alive without a first readmission was 188 days on active treatment and 190 on placebo. Death ends this measure. Estimating total days at home would require time spent in hospital after each admission. An independent calculation using published risk sets, events and censorings in four-week intervals gave −1.3 days (approximate 95% interval −33.8 to +31.3). It assumes interval-midpoint events, half-interval exposure for censorings and independent censoring. Changing the image threshold moved the 48-week difference by 0.02 day. The plotted median crossing was 24.4 versus 25.8 weeks, close to the registry's 24.4 versus 25.7. The paper reports 25.4 versus 26.1. Its overall hazard ratio was 0.96 (0.70–1.32). At week four the trial had recorded 9 versus 19 first events. By week twelve the counts were 35 versus 36. [Curve estimates](discharge_survival.csv) · [Risk sets and event counts](risk_table.csv)

Over follow-up, 75 versus 79 people experienced a first all-cause readmission or death, 9 versus 11 died, and 52 versus 55 had a respiratory readmission. The paper found no clear difference in time to respiratory readmission or respiratory death. There were 183 versus 211 total all-cause readmissions. Adjusted rates per 48 weeks were 1.65 versus 1.85 for all-cause readmission (rate ratio 0.89, 95% CI 0.64–1.25), 0.96 versus 1.23 for severe exacerbation (0.78, 0.51–1.20) and 2.80 versus 3.45 for moderate or severe exacerbation (0.81, 0.66–1.00). The direction of the last estimate agrees with MATINEE on flare-ups. Its interval reaches equality and it was a secondary endpoint. Differences in setting, eligibility and background risk limit cross-trial comparisons. [Discharge trial](https://pubmed.ncbi.nlm.nih.gov/40305842/) · [Registry](https://clinicaltrials.gov/study/NCT04075331?tab=results)

## Symptoms, independence and harms

At 48 weeks the reported blood eosinophil geometric mean ratio was 0.29 (0.26–0.34). The paper reports baseline values of 150 and 130 cells/µL for active and placebo. The registry posts 0.15 and 0.13 with a conflicting unit label. The extraction preserves the source wording; the dimensionless ratio above comes from the paper. There was no clear adjusted difference in total health status, dyspnea-related daily activities, physical performance or grip strength. One secondary symptom subdomain of the St George’s questionnaire improved by an adjusted 3.91 points more (95% CI 0.72–7.10). Activity and impact subdomains showed no clear advantage. Available measurements and their changing denominators are below. [Full 126 arm–visit measurements with spreads](discharge_outcomes.csv)

| Measure | Active baseline → last visit (n) | Placebo baseline → last visit (n) |
|---|---|---|
| CAT symptom/impact score, mean | 25.2 (117) → 22.3 (81) | 26.1 (119) → 24.0 (82) |
| St George’s total, mean | 69.8 (111) → 60.7 (67) | 72.0 (117) → 62.4 (77) |
| London Chest daily activities, mean | 27.6 (117) → 23.6 (69) | 28.9 (119) → 26.4 (77) |
| Short Physical Performance Battery, median | 7 (117) → 9 (69) | 7 (118) → 8 (76) |
| Grip strength in kg, mean | 27.3 (115) → 28.4 (69) | 24.9 (114) → 26.7 (74) |

The registry calls the last visit week 48. The amended protocol allowed final measurements four weeks after the last dose for late recruits, including earlier calendar visits. Respondent means can change as different people contribute. The reported means cannot identify paired changes or individual responders. MATINEE did report individual response thresholds at 52 weeks. Active versus placebo response was 41% versus 46% for a CAT reduction of at least two points and 50% versus 46% for a St George’s total reduction of at least four points. The symptom and quality-of-life outcomes did not establish an overall advantage. [Trial amendment](https://www.clinicaltrialsregister.eu/ctr-search/trial/2018-003924-35/results) · [MATINEE response data](https://clinicaltrials.gov/study/NCT04133909?tab=results)

**Missing CAT measurements.** Lower scores are better. Observed last-visit means differed by −1.7 points, including a −0.9 point baseline difference. For a survivor sensitivity using the reported visit as the week-48 measurement, assume respondents survived to the horizon and use up to 110 active and 108 placebo survivors after the known deaths. Up to 29 and 26 survivors have missing scores. Allowing missing scores anywhere from 0 to 40 gives a difference ranging from −11.4 to +8.7 points at the reported precision. If missing active survivors averaged 3.37 points worse than observed active patients and missing placebo survivors averaged 3.37 points better than observed placebo patients, the advantage would vanish. No CAT score is assigned to anyone who died. Exact calendar-week status for early final visitors and the overlap of individual symptoms with survival are unavailable. These sensitivity scenarios cannot identify a causal effect among people who would survive under either treatment. [Bounds by arm](cat_bounds.csv) · [Tipping calculation](cat_contrast.csv)

All 11 reported subgroup intervals for the primary endpoint included a hazard ratio of one. They covered baseline dyspnea, prior admissions, their combination and acute respiratory support. The printed forest plot reverses the marginal dyspnea counts relative to the text; its four joint-group counts sum to 190 of 238. We retain its printed rows and draw no count-weighted subgroup conclusions. No reported randomized subgroup comparison identifies responders by smoking, admission eosinophils, pre-steroid eosinophils or triple therapy. The manuscript reports adverse events in 90/118 active and 91/119 placebo recipients, and serious events in two and three respectively, plus one before randomization. Blinded investigators attributed none of the serious events to the intervention. [Printed subgroup estimates](subgroups.csv) · [Trial manuscript](https://figshare.le.ac.uk/articles/journal_contribution/28920905)

## Reproduction

Use the current project ALZ environment with ParticleGAN 0.16.2, PyTorch, NumPy, SciPy, Pillow, Matplotlib, and Poppler’s pdfimages on the path. Run from this directory. The four fits each verify the PyPI release, wheel and installed source against the shared ALZ specification. The registry and PDF readers check pinned hashes. Every script defaults to comparison with committed outputs; pass the write flag to regenerate its files. The figure uses the archived four-week readings; the time integrals use the native figure resolution.

```bash
python -B source.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed"
  done
done
python -B forecast.py
python -B evaluate.py
python -B discharge_curve.py
python -B figure.py
```
