# How many patients might gain three months before readmission or death?

For people with severe COPD, hypoxemia and PaCO₂ still above 53 mm Hg when reassessed 2–4 weeks after resolution of respiratory acidemia, HOT-HMV compared nocturnal ventilation plus oxygen with oxygen alone. The published curves imply a mean gain of 2.85 months alive before the first readmission or death within one year. The randomized trial reported an adjusted hazard ratio of 0.49 (95% CI 0.31 to 0.77) for this composite. Mortality alone was uncertain, with 16/57 versus 19/59 deaths. [HOT-HMV randomized trial](https://doi.org/10.1001/jama.2017.4451) · [Original survival curves and reconstruction](../treatment_timing/README.md)

**How many could gain at least three months?** Holding the two estimated survival curves fixed, **25.6% to 54.9%** could gain at least three months before a first event. Between 0% and 28.2% could lose at least three months. Either bound for a single comparison is attainable by a possible pairing of the two groups’ outcome distributions. These are identification bounds. Sampling uncertainty from the 116-person trial would widen the uncertainty about the population. The estimates apply to first-event-free time capped at one year and cannot identify which patients would benefit.

| Change in first-event-free time within one year | Proportion who could gain at least this much | Proportion who could lose at least this much |
|---|---:|---:|
| 1 month | 27.4–80.4% | 0–50.5% |
| 3 months | 25.6–54.9% | 0–28.2% |
| 6 months | 20.1–47.6% | 0–22.1% |

We used each fall in the digitized Kaplan–Meier curves as probability mass and placed the event-free remainder at 12 months. A linear program finds the least and greatest proportion satisfying each time difference while preserving both marginals. This assumes each curve estimates its arm’s event distribution under independent censoring. Varying the three-month threshold by 0.01 month left the gain bounds unchanged at the displayed precision. The maximum loss fraction rose to 30.25% at 2.99 months, illustrating sensitivity to ties near the threshold. Bounds at different thresholds can be attained by different pairings. These curves describe the selected post-exacerbation population and the burden of ongoing nocturnal ventilation matters to the decision. [Original Figure 2](https://discovery.ucl.ac.uk/id/eprint/1555708/7/Rehal_jama_Murphy_2017_oi_170040.pdf#page=7) · [Calculation](event_time.py) · [All bounds](time_bounds.csv)

## Can the model recover the trial’s arm risks?

The model source endpoint was one-year mortality in stable hypercapnic COPD, used to forecast one-year mortality in HOT-HMV. We pooled two seeds, weighted arms equally and used only source outcomes to choose a single event cutoff. The calibrated cutoff minimizes the largest absolute arm-risk error on these draws. At that cutoff the two signed errors are equal and opposite. Raising the cutoff lowers both risks, and lowering it raises both. Either change preserves or worsens the larger error. [Source estimates](source_risks.csv) · [Frozen design and numerical sensitivity amendment](PROTOCOL.md)

| Source risk | NIV | Control | Comparator minus active (points) |
|---|---:|---:|---:|
| Recorded | 11.76% | 33.33% | +21.57 |
| Cutoff at zero | 21.61% | 21.61% | +0.00 |
| Clipped linear probability | 21.45% | 21.85% | +0.40 |
| Calibrated cutoff | 22.05% | 23.05% | +1.01 |

With the primary model, changing the cutoff can produce source risk contrasts from +0.00 to +17.61 percentage points. Even the best common cutoff left a 10.28-point error in at least one arm. With the calibrated cutoff held fixed, eight fresh batches of simulated draws gave contrasts from +0.85 to +1.03 points. These batches measure numerical variability only. Pairing draws at the same latent noise value is one arbitrary assignment of counterfactuals and supplies no patient-level validation. [Threshold diagnostics](cutoffs.csv) · [Independent draws](resamples.csv)

## Does calibration improve prediction of subsequent events?

Both source and target cover one year, so the empirical and carry-forward reference forecasts coincide. Mortality and readmission-free time are different outcomes. On the primary evaluation, **the calibrated readout did not beat all three prespecified references**. Negative Brier differences favor calibration. The bounds give the two arms equal weight and treat predictions as fixed. This study revisits publicly known outcomes from the prior attempt. It provides a retrospective check of the readout. [All forecasts](forecasts.csv) · [All loss comparisons](paired.csv)

| Reference | Calibrated minus reference Brier loss | Paired 95% bounds |
|---|---:|---:|
| Original cutoff | -0.00170 | -0.00458 to +0.00071 |
| Empirical source rates | -0.00736 | -0.03645 to +0.02107 |
| Carry-forward | -0.00736 | -0.03645 to +0.02107 |

## Reproduce

This study replays the two variants and two seeds trained in the timing study, using ParticleGAN 0.16.2 and the identical ALZ `unified_v17` formulation. Each seed generates 4,096 draws per arm for the primary calculation. All outcome counts and curves come from randomized groups. The synthetic draws add no participants. From the repository root, run the integrated replay to regenerate the results. [Formulation](../patient_outcomes/formulation.json) · [Source training and trial data](../treatment_timing/README.md) · [Individual effect bounds from marginal distributions](https://doi.org/10.1016/j.jeconom.2019.04.012)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```
