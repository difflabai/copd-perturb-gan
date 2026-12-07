# How much time did home ventilation add before readmission or death?

HOT-HMV randomized 116 people with severe COPD who remained hypercapnic (PaCO₂ above 53 mm Hg) two to four weeks after resolution of respiratory acidemia. Adding home noninvasive ventilation to oxygen gave **about 87 additional days before first readmission or death during one year**, averaged across this selected population. The trial’s 12-month composite risk was 63.4% on ventilation plus oxygen and 80.4% on oxygen alone, an absolute reduction of 17.0 percentage points (95% CI 0.1–34.0). The adjusted hazard ratio was 0.49 (95% CI 0.31–0.77). [HOT-HMV trial and Figure 2](https://jamanetwork.com/journals/jama/fullarticle/2627985)

The practical decision is whether adding long-term nocturnal ventilation is worthwhile for people who still meet the trial’s respiratory and oxygen criteria after recovery from the acute episode. Median ventilator use was 4.7 hours per night at six weeks and 7.6 hours at 12 months among those with recorded usage. Sixteen of 57 ventilation participants and 19 of 59 controls died by 12 months. The first-event estimate includes people who died before readmission. It cannot give total days at home after subsequent discharges, a separate survival benefit, or recovery of damaged lung tissue. [Trial population, adherence and mortality](https://jamanetwork.com/journals/jama/fullarticle/2627985)

## Days before the first event

| Follow-up window | Treatment days | Comparison days | Difference in days |
| --- | ---: | ---: | ---: |
| First half | 115.2 | 72.0 | 43.2 |
| Second half | 79.9 | 36.5 | 43.4 |
| Full follow-up | 195.1 | 108.5 | 86.7 |

For each arm, we integrated the published event-free probability over the specified window. Everyone contributes to the average from randomization. The later half includes the chance of already having had an event in the first half. On a four-times finer grid the full-window difference was 86.72 days. Left and right rectangles on the main grid gave a range of 82.58 to 90.79 days for the difference. Moving the traces one vertical pixel each in opposite directions would change it by up to 2.21 days. These checks describe numerical sensitivity. Estimating a confidence interval for the mean time difference requires accounting for sampling and censoring. [Area calculations](areas.csv)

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
```
