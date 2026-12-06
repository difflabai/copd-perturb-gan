# What does adding fluticasone to salmeterol change in smoking-related COPD?

TORCH randomized current or former smokers with at least 10 pack-years and prebronchodilator FEV₁ below 60% predicted. The efficacy analysis included 6,112 people assigned placebo, salmeterol 50 micrograms, fluticasone propionate 500 micrograms, or both twice daily. Vital status at three years was known in 6,111. The primary event here is a documented death from any cause. The categories use the adjudicated primary cause. [TORCH](https://doi.org/10.1056/NEJMoa063070) · [Mortality and cause tables, pages 8–9](https://www.cebm.net/wp-content/uploads/2016/09/Final-TORCH-study.pdf#page=8)

## Randomized outcomes

| Assignment | People | no documented death | cardiovascular death | pulmonary death | other or unknown cause of death | Primary event |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Placebo | 1,524 | 1,293 | 71 | 74 | 86 | 231 (15.2%) |
| Salmeterol | 1,521 | 1,316 | 45 | 80 | 80 | 205 (13.5%) |
| Fluticasone propionate | 1,534 | 1,288 | 61 | 91 | 94 | 246 (16.0%) |
| Salmeterol + fluticasone | 1,533 | 1,340 | 60 | 61 | 72 | 193 (12.6%) |

Adding fluticasone to salmeterol changed three-year mortality by **−0.9 (95% CI −3.3 to +1.5) per 100**. The combination-minus-neither difference was −2.6 (95% CI −5.0 to −0.1) per 100. The additive interaction was −1.8 (95% CI −5.3 to +1.7) per 100. It measures how much the observed combination effect differed from the sum of the two individual effects. The cited intervals are pointwise. [All randomized comparisons and simultaneous bounds](contrasts.csv)

Compared with placebo, the prespecified TORCH survival analysis gave an interim-adjusted hazard ratio of 0.825 (95% CI 0.681 to 1.002, P=0.052). The crude difference of 2.6 fewer deaths per 100 uses the three-year counts without an interim adjustment. For combination versus salmeterol, the reported mortality hazard ratio was 0.932 (0.765 to 1.134). Moderate or severe exacerbations were less frequent on the combination than on salmeterol alone (0.85 versus 0.97 per year, rate ratio 0.88, 95% CI 0.81 to 0.95). Three-year probabilities of pneumonia reported as an adverse event were 19.6% and 13.3%, respectively. These outcomes favor assessing exacerbation history and the pneumonia trade-off when considering the added steroid. A survival advantage over salmeterol remains uncertain. [TORCH outcomes and harms](https://doi.org/10.1056/NEJMoa063070)

SUMMIT independently tested once-daily fluticasone furoate 100 micrograms and vilanterol 25 micrograms in moderate COPD with elevated cardiovascular risk. Deaths through the common study end date were 275/4,111 on placebo, 265/4,118 on vilanterol, 251/4,135 on fluticasone furoate and 246/4,121 on both. The combination-minus-vilanterol difference was −0.5 (95% CI −1.5 to +0.6) per 100. The published combination-versus-placebo hazard ratio was 0.88 (0.74 to 1.04). These are different medicines, risks and follow-up periods. [SUMMIT report](https://pubmed.ncbi.nlm.nih.gov/27203508/) · [Registered death counts](https://clinicaltrials.gov/study/NCT01313676?tab=results) · [Unadjusted contrasts](summit_contrasts.csv)

## Predicting the held-out combination

We trained on the group receiving neither treatment and the two groups receiving one treatment. Each treatment arm had two seeds and two transport settings, using the ALZ Unified v17 formulation on ParticleGAN 0.16.2 for 3,000 updates. Each fitted model generated 4,096 draws. Both the empirical and model-based predictions used the same source arms. An additive rule sums the probability changes for each category. A multiplicative rule sums changes in category log odds. Both impose a specified interaction assumption. The held-out combination supplies the only test arm. [Protocol and amendments](PROTOCOL.md) · [Training receipts](fits)

| Source | Rule | Event forecast | Error (percentage points) | Log loss |
| --- | --- | ---: | ---: | ---: |
| Observed | additive | 14.44% | 1.85 | 0.5274 |
| Observed | multiplicative odds | 14.70% | 2.11 | 0.5262 |
| Observed | neither | 15.24% | 2.65 | 0.5192 |
| Observed | first alone | 13.56% | 0.97 | 0.5199 |
| Observed | second alone | 16.11% | 3.52 | 0.5227 |
| Observed | mean of single agents | 14.84% | 2.25 | 0.5206 |
| ParticleGAN | additive | 8.15% | 4.44 | 0.5446 |
| ParticleGAN | multiplicative odds | 7.11% | 5.48 | 0.5502 |

The closest empirical forecast used **first alone** (error 0.97 percentage points). The closest model forecast used additive (error 4.44). No model rule beat every empirical rule on both primary-risk error and full-distribution log loss. Comparing the lowest-log-loss model and empirical forecasts, the mean paired loss difference was +0.0254 (conditional approximate 95% CI +0.0083 to +0.0425, lower favors the model). The interval covers held-out outcome sampling only, and the pair was selected by its observed score. [All predictions](scores.csv) · [Paired loss differences](loss_differences.csv)

The estimated benefit of adding the second agent was +0.9 events prevented per 100 (95% CI −1.5 to +3.3). The decision analysis shows which rules would choose the combination if it had to prevent more than 0, 1, 2 or 5 events per 100. The thresholds illustrate how the decision changes with the value placed on an extra treatment. [Threshold-specific choices and observed shortfall](thresholds.csv)

In SUMMIT, the closest rule built from its own three source arms was second alone (error 0.10 points). When we used only the local vilanterol risk to transfer TORCH forecasts, the closest model rule (additive) missed by 2.20 points and the closest empirical rule (first alone) missed by 0.51. This is one external four-arm comparison. [External forecasts](summit_scores.csv)

With the same additive rule, observed arm frequencies missed the combination mortality rate by 1.85 percentage points and ParticleGAN missed by 4.44. The model predicted that adding fluticasone to salmeterol would prevent 5.3 deaths per 100. The observed estimate was 0.9 fewer, and the upper limit of the unadjusted 95% interval was 3.3 fewer. The model would have selected the combination for a five-death survival benefit that the randomized comparison did not support. [Model draws](draws.csv) · [Decision thresholds](thresholds.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md) and run from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/combination/forecast.py
python -B research/combination/score.py
python -B research/combination/thresholds.py
python -B research/combination/transport.py freeze
python -B research/combination/transport.py score

# Retrain the neither-treatment arm for one setting and seed in a separate checkout.
python -B research/combination/regimen.py neither primary 22
```
