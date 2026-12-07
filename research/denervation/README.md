# Does targeted lung denervation prevent COPD hospitalizations?

In AIRFLOW-3, the estimated one-year risk of a COPD exacerbation requiring hospitalization was **21.0% after denervation and 13.8% after sham bronchoscopy**. On average, the first severe flare occurred earlier in the denervation arm. Serious adverse events within three months affected 43/198 versus 20/190 people, an excess of **11.2 per 100 treated** (95% interval 3.9 to 18.4). These results do not support choosing denervation to prevent admissions in the frequent-exacerbator population studied. A secondary breathlessness outcome favored treatment. [AIRFLOW-3 randomized trial](https://pubmed.ncbi.nlm.nih.gov/40920914/) · [Trial figures 2 and 3 and safety tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700255/)

![External hospitalization curves and forecasts for the treatment difference](hospitalization.png)

## Why the small trial led to a different expectation

AIRFLOW-2 randomized 82 symptomatic people with FEV1 of 30–60% predicted to bronchoscopic radiofrequency denervation or a sham procedure. Both groups continued inhaled therapy. Participants averaged 43–49 pack-years across arms. In the prespecified 3–6.5-month window, 13/41 treated and 29/41 sham participants had a respiratory adverse event. Over the entire 0–12.5 months the corresponding counts were 34/41 and 37/41. Hospitalization for a COPD flare was a secondary outcome. Five treated and 13 sham participants were admitted. Among people with a prior-year hospitalization, the counts were 2/10 and 7/10. Without one, they were 3/31 and 6/31. The eligibility rule excluded people with more than two prior-year respiratory hospitalizations. [AIRFLOW-2 trial](https://pubmed.ncbi.nlm.nih.gov/31404499/) · [Source counts](development.csv)

AIRFLOW-3 randomized 388 people with at least two moderate flares or one severe flare in the prior year despite maintenance therapy. Mean age was about 68, tobacco exposure averaged 46–48 pack-years and over 90% used triple inhaler therapy. The proportion with a prior COPD admission was reported as 42%, compared with 24% in AIRFLOW-2. Published aggregates leave smoking-cessation duration and the randomized hospitalization effect within each history stratum unresolved. Standardizing both arms to 42% prior admissions made the pilot's predicted reduction larger. Even assigning the target population entirely to either pilot stratum gave estimated reductions of 9.7 or 50.0 points. Changing this history mix alone cannot reproduce the observed direction. Other population differences, event ascertainment, procedural factors and sampling variation remain possible. [Trial population](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700255/) · [History sensitivity](results.json)

## How much time passed before a first flare?

| Outcome | Restricted mean days before first event with denervation, through day 365 | Sham | Difference in days | Difference through day 300 (wider approximate 95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Severe flare requiring hospitalization | 312.6 | 337.6 | −25.1 | −20.4 (−36.1 to −4.8) |
| Moderate or severe flare | 153.5 | 191.2 | −37.7 | −34.2 (−62.1 to −6.3) |

These are areas under the published event-free curves from randomization. They count time until a first flare under the trial's censoring assumptions. Hospital length of stay and survival free of both exacerbation and death are different outcomes. The severe-flare hazard ratio was 1.62 (95% CI 0.98 to 2.69). The trial missed its primary endpoint, time to a moderate or severe flare (HR 1.27, 95% CI 0.99 to 1.63). Proportional hazards failed for the full-window primary analysis. Starting the clock at month three gave HR 0.79 (0.53 to 1.18) for moderate or severe flares and 1.12 (0.59 to 2.11) for severe flares. Patients deciding whether to have the procedure experience the first three months too. [Primary analyses](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700255/) · [Daily extractions](curves.csv)

The restricted mean analysis was added after reading the trial. We calibrated the PDF and web rasters separately against their axis ticks, traced the colored centers of both curves, interpolated across gaps in the dashed line and enforced monotonicity. The web image gave −25.0 and −37.3 days. These are two readings of the same people. For sampling uncertainty we used day 300, the last published landmark with positive risk counts in both arms. The reported interval uses the larger estimated Greenwood variance compatible with the grouped risk sets and daily curve values. It treats digitization as fixed, assumes independent trial arms and ordinary noninformative censoring, and uses an approximate normal interval. The alternative raster and the narrower variance estimate are archived. [Extraction checks](digitization.json) · [Uncertainty calculation](uncertainty.py) · [Risk and timing results](results.json)

For the variance calculation, let A(t) be the remaining area under event-free survival through day 300. A jump from S₋ to S contributes A(t)² × (S₋/S − 1) / Y to the Greenwood variance, where Y is the number at risk before the jump. For each day, we bounded A by left and right rectangular integrals and Y by the surrounding risk-table counts. If several jumps fall in the day and their survival ratios multiply to R, their summed ratio increments lie between log(R) and R−1. An independent implementation checks the range against exact event times with tied events and censoring. [Numerical checks](verify.py)

## What patients experienced after the procedure

| AIRFLOW-3 outcome | Denervation | Sham | Difference per 100 (unadjusted 95% interval) |
| --- | ---: | ---: | ---: |
| Any serious adverse event by three months | 43/198 | 20/190 | +11.2 (+3.9 to +18.4) |
| First serious adverse event occurring after three months, through one year | 31/198 | 45/190 | −8.0 (−15.9 to −0.1) |
| Any serious adverse event by one year | 74/198 | 65/190 | +3.2 (−6.3 to +12.6) |
| At least one point better on the Transition Dyspnea Index at one year, among assessed participants | 63/178 | 42/174 | +11.3 (+1.7 to +20.5) |

The later period had 54 treated and 56 sham participants with at least one serious event. Combining both period totals with the annual totals identifies 23 treated and 11 sham participants with an event in both periods. A first event can occur only once, so an early event removes the opportunity for a first event later. The lower later-first risk cannot establish a protective late effect. Deaths through one year were 9/198 and 8/190. The trial also described a bronchial-esophageal fistula after denervation. The prespecified ceiling of three additional early serious events per 100 was exceeded. The one-year improvement in respiratory quality of life on the SGRQ-C averaged 3.1 versus 2.1 points, with between-group p = 0.42. [Safety, symptoms and supplement table E7](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700255/) · [Extracted outcomes](trial_data.json)

Individual overlap between dyspnea improvement and an early serious event was unavailable. Allowing missing dyspnea assessments to go either way, the randomized difference in **improved breathlessness without an early serious event** could range from −20.4 to +30.3 per 100. These are bounds from the counts, without sampling uncertainty. The dyspnea result alone cannot determine that combined benefit. [Joint bounds and interval calculations](score.py)

## What the ALZ formulation predicted

The model used four pilot groups and no AIRFLOW-3 outcomes. All four fits used the released ParticleGAN 0.16.2 wheel, ALZ Unified v17 trainer, primary and challenger settings, seeds 22 and 251, 3,000 updates and 4,096 draws per group and seed. The shared check compared the current PyPI wheel with the installed Python files. The protocol and forecasts were committed before numerical extraction of AIRFLOW-3. This is a retrospective external comparison of two published trials. The synthetic draws add no participants. [Protocol](PROTOCOL.md) · [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Shared trainer](../replication_priorities/risk_readout/train.py) · [Learning curves and forecasts](forecasts.json)

| Forecast for AIRFLOW-3 | Sham risk | Denervation risk | Difference per 100 | Absolute difference error per 100 |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN primary | 44.7% | 18.4% | −26.3 | 33.5 |
| ParticleGAN challenger | 44.9% | 19.3% | −25.6 | 32.8 |
| Pilot rates, adjusted for history | 40.6% | 14.0% | −26.6 | 33.8 |
| Pilot rates, unadjusted | 31.7% | 12.2% | −19.5 | 26.7 |
| Equal risk in both arms, calibrated to pilot sham | 40.6% | 40.6% | 0.0 | 7.2 |
| Measured one-year Kaplan–Meier estimate | 13.8% | 21.0% | +7.2 | — |

The primary assigned the same event probability to both treated groups and to the sham group without prior admission. It predicted a large benefit in the higher-risk subgroup. The trial-level comparison failed the frozen advancement criteria. The equal-risk comparator had the smallest error for the treatment difference. The unadjusted pilot estimate had the smallest mean error for absolute arm risks (13.4 percentage points). The pilot used reported admission counts through 12.5 months and AIRFLOW-3 reported censored one-year curves. Trial safety-table counts of serious exacerbations follow a separate definition and were kept out of forecast scoring. [Forecast scores](results.json)

## The next trial and the decision it can change

AIRFLOW-3's analysis of greater hyperinflation with less emphysema as a predictor of response was post hoc. AIRFLOW-4 plans to enroll 200 participants and restricts entry by hyperinflation, including residual volume ≥175% predicted and RV/TLC >55%. It compares denervation plus standard care with continued standard care in an open-label design. It was listed as recruiting with no results posted on December 7, 2026. Its primary endpoint is the **six-month between-arm difference in change in postbronchodilator FEV1**. Its secondary exacerbation rate begins on day 91. A positive lung-function result would address airflow in this selected population. Evaluating the procedure for preventing admissions still requires outcomes and serious adverse events starting at randomization. [AIRFLOW-4 registry](https://clinicaltrials.gov/study/NCT07051707)

For future scoring, the six-month FEV1 benchmarks are zero and +41 mL from the pilot change contrast. The pilot measured baseline off medication and follow-up on medication. At 12 months the pilot and pivotal changes give −29 and +40 mL, respectively. The one-year dyspnea-response benchmarks are zero and +11.3 percentage points from the assessed AIRFLOW-3 participants. Compare absolute errors on corresponding randomized estimates and report missing outcomes and intervals. The design and eligibility differences limit direct transfer. [Frozen reference values](results.json) · [Pilot functional measurements](https://pubmed.ncbi.nlm.nih.gov/31404499/)

## Replay

From the repository root, use Python with NumPy, SciPy, statsmodels, lxml, Pillow, Matplotlib and Poppler's pdfimages. The fit additionally uses the [pinned ALZ environment](../replication_priorities/inputs/formulation.json). Each command below checks archived results. The figure command redraws the chart.

```sh
cd research/denervation
python -B sources.py /tmp/airflow-denervation --download
python -B curves.py /tmp/airflow-denervation
python -B forecast.py
python -B score.py
python -B verify.py
python -B figure.py
for variant in primary challenger
do
  for seed in 22 251
  do
    python -B fit.py "$variant" "$seed"
  done
done
cd ../..
python -B research/build.py --check
```
