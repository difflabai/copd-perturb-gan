# Can a bronchodilator’s spirometry result predict how patients feel?

In ENHANCE-1 and ENHANCE-2, nebulized ensifentrine 3 mg twice daily improved week-12 morning trough FEV1 by 35 and 49 mL versus placebo. The primary endpoint was **average** FEV1 over the 12 hours after dosing, for which the advantages were 87 and 94 mL. At week 24 the mean SGRQ advantage was 2.3 points in ENHANCE-1 (95% CI 0.3–4.3) and 0.5 in ENHANCE-2 (−1.7 to 2.7). The larger trough improvement accompanied the smaller quality-of-life difference. [ENHANCE trials, Table 2](https://doi.org/10.1164/rccm.202306-0944OC)

The proportion with an individual SGRQ improvement of at least four points was 58.2% versus 45.9% in ENHANCE-1, a crude difference of 123 extra responders per 1,000 (reported OR 1.49, 95% CI 1.07–2.07). In ENHANCE-2 it was 45.4% versus 50.3%, or 49 fewer per 1,000 (OR 0.92, 0.66–1.29). Failing to achieve a four-point *average difference* is compatible with individual responders in both arms. Moderate or severe exacerbation rate ratios over 24 weeks were 0.64 (0.40–1.00) and 0.57 (0.38–0.87). These trials did not test recovery of lung structure. Adverse-reaction discontinuations across the trials were 7.6% versus 8.2%. About 55–58% were current smokers, and the trials excluded concurrent dual LAMA/LABA and triple inhaler therapy. The trials support a bronchodilator effect. The probability of symptom relief on top of those excluded regimens remains unresolved. [Primary randomized outcomes](https://doi.org/10.1164/rccm.202306-0944OC) · [Prescribing information, sections 6 and 14](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=e6433c98-41a0-4f99-8f7f-d0e9db6e3f40)

## Forecasts for drugs held out of training

The nearest measured source contrast came from GLOW1 (52 mL, 2.58 SGRQ points). Both neural predictions were also approximately 2.58 points. Regression through zero had the lowest external error and distinguished the two magnitudes, although it ordered the trials opposite to their observed means. Five development trials and one new drug offer little precision about which model would generalize.

Forecasts and observations below use SGRQ points of additional improvement. Positive values favor treatment.

| Trial | trough FEV1 gain, mL | Primary model | Observed | Outside source range |
| --- | ---: | ---: | ---: | --- |
| ENHANCE-1 | 35 | 2.58 | 2.30 | Yes |
| ENHANCE-2 | 49 | 2.58 | 0.50 | Yes |

Five eligible placebo-controlled bronchodilator trials supplied one active comparison each. We recalculated both treatment differences from arm-level changes to avoid counting placebo improvement as a drug effect. Source FEV1 and SGRQ measurements were from 24–26 weeks. The external trials measured trough FEV1 at week 12 and SGRQ at week 24. Both external FEV1 gains were below the 52–200 mL source range. A difference in a mean SGRQ score and the proportion of individual four-point responders are separate quantities. [Source arm table](https://journal.copdfoundation.org/Portals/0/JCOPDF/images/Volume3-Issue2/JCOPDF-2015-0152-SupTable1.jpg) · [Source study](https://pubmed.ncbi.nlm.nih.gov/28848877/)

| Method | Source error, holding out each drug | External error |
| --- | ---: | ---: |
| No effect | 3.442 | 1.400 |
| Median drug effect | 1.416 | 2.240 |
| Regression through zero | 1.711 | 1.090 |
| Ridge regression | 1.609 | 1.319 |
| Nearest measured biomarker | 0.580 | 1.180 |
| ParticleGAN primary | — | 1.178 |
| ParticleGAN challenger | — | 1.178 |

Errors are mean absolute errors in SGRQ points of additional improvement, with equal weight per drug. Source cross-validation was specified for the five classical methods. The external test includes both prespecified ParticleGAN settings. Their seed-matched forecasts were identical here, so the agreement adds no independent evidence. The protocol predates fitting, and the numerical forecasts were committed before scoring. The trial outcomes were already public at study design. [Protocol](PROTOCOL.md) · [Frozen forecast commit](https://github.com/difflabai/copd-perturb-gan/commit/1bddc3b6c3a3e9169ec1d29ca442298a9f4d171f) · [Scores and screening benchmarks](scored.csv) · [Training curves](fits/)

## Does the projection depend on how the source trials report treatment effects?

We reran the same five-drug analysis after finding differences between the arm summaries and the adjusted pairwise estimates in two original reports. GLOW1 reported a 113 mL trough FEV1 advantage and a 2.81-point SGRQ advantage at 26 weeks, compared with the 52 mL and 2.58 points derived from the synthesis table. SHINE reported a 200 mL and 3.01-point advantage. Subtraction of the tabulated arm changes gave 200 mL and 3.64 points. The other three source contrasts, model settings, external biomarker inputs and external outcomes were held fixed. This is a post hoc sensitivity analysis. [GLOW1 results and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3266210/) · [SHINE study](https://doi.org/10.1183/09031936.00200212)

The source range became 74.5–200 mL. The primary ParticleGAN projection changed from 2.58 points in both trials to 1.72 in ENHANCE-1 and 1.72 in ENHANCE-2. Its mean absolute error changed from 1.18 to 0.90 points. The neural fits and the nearest measured source tied at 0.90, the lowest error in this sensitivity. Both external inputs still required extrapolation. Two quality-of-life results from one drug offer limited support for choosing among these predictors. [Direct source contrasts](direct_contrasts.csv) · [Sensitivity forecasts](reported_contrasts/frozen.csv) · [Errors by method](reported_contrasts/comparison.csv)

## Reproduce

From the repository root, install the [pinned dependencies](../patient_outcomes/requirements.txt) and run the following commands.

```sh
python -B research/clinical_surrogates/study.py freeze
python -B research/clinical_surrogates/score.py
python -B research/clinical_surrogates/sensitivity.py replay
```

The first command reconstructs the treatment contrasts and classical comparisons and replays all four checkpoints using the biomarker input alone. The second opens the [held-out clinical results](observed.csv). To retrain, run `python study.py prepare` and then `python study.py fit VARIANT SEED` from this study directory for each combination of `primary` or `challenger` with seed 22 or 251. All four fits use the ALZ `unified_v17` formulation, ParticleGAN 0.16.2 and 3,000 updates. Each seed contributes the median clinical outcome of the 64 nearest biomarker values among 512 generated pairs. Two seeds do not increase the number of independent trials. [Formulation](../patient_outcomes/formulation.json) · [Shared conditional model](../functional_transfer/forecast.py)

The third command reconstructs the two adjusted contrasts and replays the four additional sensitivity fits. To retrain those weights, use `python sensitivity.py prepare` and `python sensitivity.py fit VARIANT SEED` from this study directory.
