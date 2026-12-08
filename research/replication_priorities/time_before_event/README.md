# How much time did home ventilation add before readmission or death?

HOT-HMV randomized 116 people with severe COPD who remained hypercapnic (PaCO₂ above 53 mm Hg) two to four weeks after resolution of respiratory acidemia. Adding home noninvasive ventilation to oxygen gave **about 87 additional days before first readmission or death during one year**, averaged across this selected population. The trial’s 12-month composite risk was 63.4% on ventilation plus oxygen and 80.4% on oxygen alone, an absolute reduction of 17.0 percentage points (95% CI 0.1–34.0). The adjusted hazard ratio was 0.49 (95% CI 0.31–0.77). [HOT-HMV trial and Figure 2](https://jamanetwork.com/journals/jama/fullarticle/2627985)

The practical decision is whether adding long-term nocturnal ventilation is worthwhile for people who still meet the trial’s respiratory and oxygen criteria after recovery from the acute episode. Median ventilator use was 4.7 hours per night at six weeks and 7.6 hours at 12 months among those with recorded usage. Sixteen of 57 ventilation participants and 19 of 59 controls died by 12 months. The first-event estimate includes people who died before readmission. It cannot give total days at home after subsequent discharges, a separate survival benefit, or recovery of damaged lung tissue. [Trial population, adherence and mortality](https://jamanetwork.com/journals/jama/fullarticle/2627985)

## Days before the first event

| Follow-up window | Treatment days | Comparison days | Difference in days |
| --- | ---: | ---: | ---: |
| First half | 115.2 | 72.0 | 43.2 |
| Second half | 79.9 | 36.5 | 43.4 |
| Full follow-up | 195.1 | 108.5 | 86.7 |

For each arm, we integrated the published event-free probability over the specified window. Everyone contributes to the average from randomization. The later half includes the chance of already having had an event in the first half. On a four-times finer grid the full-window difference was 86.72 days. Left and right rectangles on the main grid gave a range of 82.58 to 90.79 days for the difference. Moving the traces one vertical pixel each in opposite directions would change it by up to 2.21 days. These checks describe numerical sensitivity. The risk-set analysis below additionally accounts for sampling uncertainty under independent censoring. [Area calculations](areas.csv)

The trace reads 63.4% versus 80.4% readmission or death at month 12. On the dense grid each curve first reaches 50% or below at 4.41 versus 1.36 months, close to the reported medians of 4.3 versus 1.4 months. Median time and mean time restricted to one year describe different aspects of these curves. Withdrawal and incomplete follow-up can affect the Kaplan–Meier estimates.

## Could the first half predict the second?

We froze numeric forecasts at the midpoint before tracing later follow-up. The published results and plots were already available and had been viewed. Each arm supplied eight early hazard increments. These are repeated measurements of a single trial curve. Both ParticleGAN settings used the same ALZ Unified v17 formulation, ParticleGAN 0.16.2, 3,000 updates and seeds 22 and 251. A third forecast applied the earlier MACRO trial’s fitted rate relative to its early mean. The corresponding simple transfer used that trial’s observed change in hazard across halves. [Protocol](https://github.com/difflabai/alz-perturb-gan/blob/beb9a1e3d5310c25f8b73c397c6dba1e88c034e2/research/replication_priorities/time_before_event/PROTOCOL.md) · [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/blob/e2c6f9a8b47fd7df5a2e25cbee46afcf791ccb6b/research/replication_priorities/time_before_event/forecasts.csv) · [Historical inputs](https://github.com/difflabai/copd-perturb-gan/tree/aeff6af37af45a0b95b48a428c3b1108df86f74d/research/event_free_time)

| Forecast | Arm error (percentage points) | Forecast gain (days) | Absolute gain error (days) |
| --- | ---: | ---: | ---: |
| Mean of all eight early intervals | 9.54 | 40.58 | 2.87 |
| Mean of four recent intervals | 3.93 | 49.00 | 5.55 |
| No future events | 3.14 | 46.59 | 3.15 |
| Weibull from early follow-up | 6.07 | 40.34 | 3.10 |
| Transfer of observed historical rates | 6.76 | 42.65 | 0.79 |
| ParticleGAN primary | 11.34 | 30.15 | 13.29 |
| ParticleGAN challenger | 11.49 | 29.64 | 13.80 |
| Transfer of historical ParticleGAN rates | 9.16 | 38.24 | 5.20 |

Carrying forward the midpoint survival gave the smallest average error in the two arm curves. Transferring the observed hazard ratio between time windows from the earlier azithromycin trial came closest to the treatment difference. Those two results illustrate why we scored both quantities. None of the three ParticleGAN forecasts beat every simple comparator on both measures. The decision rule therefore gives no reason to prefer the model for extrapolating this trial. Differences in absolute days across diseases depend on the event and follow-up window. [Scores](scores.csv)

## How much gain is supported?

| Through 12 months | Estimate |
| --- | ---: |
| Additional days before first event | 86.7 |
| Approximate 95% sampling interval (days) | 33.9 to 139.5 |
| Sampling interval allowing for risk-table and tracing choices (days) | 20.3 to 153.0 |

For the 116 participants with persistent post-exacerbation hypercapnia, the one-year mean gain was about 87 days before readmission or death. The full sensitivity range supports a gain greater than one week. It leaves gains smaller than a month plausible. For comparison, the same risk-table method estimates a one-year reduction in the probability of readmission or death of 17.1 percentage points (approximate 95% interval 0.4 to 33.8). The trial reported 17.0 points (95% CI 0.1–34.0). [HOT-HMV, Figure 2](https://jamanetwork.com/journals/jama/fullarticle/2627985)

### How much of the later gain was already present?

| From 6 to 12 months | Days |
| --- | ---: |
| Additional event-free time averaged over the original groups | 43.4 |
| Contribution from the difference in event-free proportions at the midpoint | 42.4 |
| Contribution from subsequent differences among those still event-free | 1.0 |
| Mean remaining time in the active arm among midpoint survivors | 167.7 |
| Mean remaining time in the comparison arm among midpoint survivors | 164.8 |

Nearly all of the second-half advantage arose because more people on ventilation plus oxygen had reached month six without readmission or death. The primary ParticleGAN forecast put 27.4 days into that component and 2.8 days into the subsequent component. The earlier azithromycin trial’s observed-rate transfer came close on total days, but its 32.4 and 10.3 days also missed how the gain was distributed. At month six only 26 and 10 participants remained at risk. The trial provides no randomized comparison of stopping versus continuing ventilation then. Treatment burden included a median 4.7 hours of ventilator use per night at six weeks. [HOT-HMV trial](https://jamanetwork.com/journals/jama/fullarticle/2627985)

The conditional difference among survivors was 2.9 days (approximate 95% interval −31.0 to 36.8). A prior event removes a person from this comparison. Randomization at baseline does not make these two survivor groups comparable at the midpoint. We computed each contribution symmetrically using the average of the two arms’ conditional remaining times or midpoint survival probabilities, respectively. The two contributions sum to the randomized groups’ later difference. All eight frozen forecasts appear alongside the observed figures. [Decomposition and forecasts](later_components.csv) · [Conditional intervals](midpoint_survivors.csv)

### What happened when stable patients were randomized to stop ventilation?

A separate Austrian trial randomized 26 people with COPD who remained hypercapnic and stable after six months on home ventilation. During the next year, **10 of 13 assigned to withdrawal and 2 of 13 assigned to continue** met the study’s definition of worsening. The definition included restarting ventilation for severe breathlessness or rising carbon dioxide in the withdrawal arm. [Randomized withdrawal trial](https://pubmed.ncbi.nlm.nih.gov/21111590/)

| First reason counted as worsening | Withdrew ventilation (13) | Continued ventilation (13) |
| --- | ---: | ---: |
| ICU admission for acute-on-chronic respiratory failure | 3 | 2 |
| Restart for severe breathlessness | 4 | Inapplicable |
| Restart for rising carbon dioxide | 3 | Inapplicable |

The strongest practical finding is that seven people assigned to withdrawal restarted because of symptoms or worsening hypercapnia. Only five ICU admissions contributed to the comparison common to both arms. The study gives little precision about the effect on ICU admission. Its stable, adherent participants and endpoint differ from HOT-HMV’s post-discharge population and first readmission-or-death outcome. [Endpoint definitions and event breakdown](https://www.resmedjournal.com/article/S0954-6111%2810%2900391-4/fulltext)

### How the uncertainty was estimated

We combined the traced survival decrements with each arm’s published number still at risk. We approximated Greenwood’s restricted-mean variance using the area remaining after each decrement and added the two independent arm variances. The estimate assumes noninformative censoring and a normal approximation. Individual event and censoring times were unavailable. We repeated the calculations with each bracketing risk count and both digitization grids. The last row of the first table uses the wider count assumption on both grids and allows opposing vertical shifts of one pixel. It describes sensitivity to these choices and has no guaranteed coverage. The 0-, 7-, 30- and 60-day benchmarks are illustrative. [Methods and formula](https://journals.sagepub.com/doi/10.1177/17407745241254995) · [Analysis plan](https://github.com/difflabai/alz-perturb-gan/blob/89125fd445603dd3c5a57ade6c4f8801ffd8ee44/research/replication_priorities/time_before_event/PRECISION_PROTOCOL.md) · [Variance and endpoint results](precision.csv) · [Source counts](at_risk.csv) · [Benchmark comparisons](day_benchmarks.csv)

## Reproduction

Run from the repository root in the shared training environment with pandas and Pillow. Figure extraction verifies the original image digest and also accepts a local copy through `--image`. The figure coordinates and endpoint definitions are in the design file. The training command checks the installed package against the current PyPI wheel and the ALZ settings against the pinned formulation. [Study design](design.json) · [Training environment](../risk_readout/README.md) · [Formulation](../inputs/formulation.json)

```sh
study=research/replication_priorities/time_before_event
python3 -B "$study/read_curve.py" early
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$study/fit_hazards.py" "$setting" "$seed" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/read_curve.py" later
python3 -B "$study/read_curve.py" dense
python3 -B "$study/score.py"
python3 -B "$study/precision.py"
python3 -B "$study/check_precision.py"
```
