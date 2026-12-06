# Does the lower budesonide dose retain the quality-of-life benefit of triple therapy?

ETHOS enrolled current or former smokers with at least 10 pack-years, moderate-to-very-severe COPD and a history of exacerbations. Three randomized arms shared the same glycopyrrolate/formoterol background, allowing a comparison of zero, 160 or 320 micrograms of budesonide per twice-daily administration. At week 24, 893/2,096, 1,024/2,102 and 1,068/2,119 participants, respectively, achieved at least a four-point improvement in the St George’s Respiratory Questionnaire (SGRQ). The corresponding randomized totals were 2,143, 2,137 and 2,157. The counts are the registered week-24 readout. Publications also report estimates averaged over visits. [ETHOS results and endpoint definitions](https://clinicaltrials.gov/study/NCT02465567?tab=results) · [Quality-of-life paper](https://pubmed.ncbi.nlm.nih.gov/34171789/)

Compared with the two bronchodilators alone, the lower and higher steroid doses increased the responder proportion by 6.1 and 7.8 percentage points. The lower-minus-higher difference was **−1.7 points** (95% CI −4.7 to +1.3). The estimated retained benefit was 78% (approximate Fieller 95% CI 45% to 122%). Even the pointwise test for retaining half crossed zero. Matching the high-dose benefit remains uncertain.

The primary annual moderate-or-severe exacerbation rates were 1.42, 1.07 and 1.08 per patient-year for zero, lower and higher budesonide. Confirmed pneumonia occurred in 2.3%, 3.5% and 4.2%, respectively. These are recurrent-event and safety outcomes with different denominators from SGRQ response. The US COPD label specifies the 320-microgram budesonide dose per administration as two inhalations of the triple product. Reducing the number of puffs also reduces the other two ingredients, a different intervention from the trial. [Randomized trial](https://doi.org/10.1056/NEJMoa1916046) · [US product and dosing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c)

## What could the two observed doses predict?

Only comparator and higher-dose counts entered training. The two binary coordinates record inclusion in the endpoint analysis and a documented favorable outcome. Separate arm fits used ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, 3,000 updates and seeds 22 and 251. Each model generated 4,096 pairs. We pooled generated counts across seeds and used the favorable proportion among included draws. Linear interpolation assumes benefit grows in proportion to dose between the two measured anchors. A plateau assumes the lower dose already delivers the higher-dose rate. Both assumptions were fixed before model fitting.

| Input | Dose assumption | Lower-dose forecast | Error (percentage points) |
| --- | --- | ---: | ---: |
| Observed anchors | linear | 46.50% | 2.21 |
| Observed anchors | plateau | 50.40% | 1.69 |
| Observed anchors | log odds | 46.48% | 2.23 |
| Observed anchors | comparator | 42.60% | 6.11 |
| ParticleGAN | linear | 45.87% | 2.84 |
| ParticleGAN | plateau | 49.77% | 1.05 |

The ParticleGAN plateau forecast had the smallest point error. The two transport settings gave the same probabilities. The difference in per-person log loss between the model and the observed plateau was -0.00035 (conditional 95% interval -0.00088 to +0.00019, smaller favors the model). The interval reflects sampling uncertainty of the held-out arm. [All frozen forecasts and both scores](scores.csv) · [Pairwise loss uncertainty](loss_differences.csv) · [Training receipts and curves](fits)

## Independent study

TELOS randomized people with COPD to both budesonide doses on a formoterol background and to formoterol alone. Its registry reports 41.59%, 47.22% and 48.12% week-24 SGRQ responders, with respective analysis denominators of 640, 635 and 649. These are the published percentages. We have not converted them into integer counts. The background inhaler in TELOS omitted the LAMA used in ETHOS. [TELOS results](https://clinicaltrials.gov/study/NCT02766608?tab=results)

When the measured external comparator and higher-dose rates were available, the best simple rule was **index observed fraction**, with an absolute error of 0.51 percentage points. Carrying over the index model’s linear and plateau increments gave errors of 2.36 and 1.53 points, respectively. This was a retrospective check with no refitting. The plateau transfer was added after the index forecasts had been scored. [External predictions and errors](external_scores.csv) · [What was available when each rule was defined](PROTOCOL.md)

Giving each rule the same two index arms and the external comparator, the observed linear, plateau and log-odds forecasts missed the lower-dose rate by 1.73, 2.17 and 1.75 percentage points. ParticleGAN reduced the plateau error from 2.17 to 1.53 points. The observed linear rule was more accurate than the model under the linear assumption (1.73 versus 2.36 points). This comparison was added after examining the external results. [Forecasts with matched inputs](external_scores.csv)

## Interpreting the retained fraction

For observed comparator, lower- and higher-dose rates C, L and H, the descriptive ratio is (L−C)/(H−C). The criterion for retaining a chosen fraction f is L−fH−(1−f)C ≥ 0. This uses the shared comparator once. We report pointwise Wilson-based intervals for these linear contrasts, a conservative simultaneous band from three exact binomial intervals and a Fieller confidence set for the ratio. The 50%, 80% and 100% thresholds are illustrative. These trials were not designed to establish the thresholds as noninferiority margins. If all excluded participants could have had either outcome, the sample lower-minus-higher contrast ranges from -3.4 to +0.0 percentage points. Those bounds address endpoint coverage and omit sampling uncertainty. [Contrast intervals](contrasts.csv) · [Ratio uncertainty](ratio_limits.json) · [Method for linear contrasts](https://www.sciencedirect.com/science/article/pii/S0167947308004623)

## Reproduce

Use the [clinical response replication environment](../clinical_response_replication/README.md). Run the following from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/dose_retention/anchor.py prepare
python -B research/dose_retention/anchor.py freeze
python -B research/dose_retention/evaluate.py
python -B research/dose_retention/sensitivity.py
python -B research/dose_retention/external.py freeze
python -B research/dose_retention/external.py score
```

To retrain one arm in a separate checkout, run `python -B research/dose_retention/anchor.py fit higher primary 22` after preparing the two anchor tables. In the external input files, a divisor of 100 converts a published percentage, while a participant-count denominator converts a published count. [Trial anchor counts](anchors.csv) · [Held-out lower-dose counts](lower.csv) · [Additional trial counts](additional.csv)
