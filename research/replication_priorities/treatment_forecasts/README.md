# Which COPD treatment effects carried into another trial?

**Exacerbations and pneumonia with triple inhalers.** In ETHOS, the higher-dose budesonide triple regimen had 1.08 moderate or severe exacerbations per person-year versus 1.42 on dual bronchodilation. Confirmed pneumonia affected 90/2,144 versus 48/2,125. TRIBUTE tested a different extrafine beclometasone triple regimen against indacaterol/glycopyrronium in symptomatic COPD with severe airflow limitation and an exacerbation history. Annual exacerbation rates were 0.50 versus 0.59 (rate ratio 0.848, 95% CI 0.723–0.995). Reported pneumonia occurred in 28/764 versus 27/768, a difference of +0.15 percentage points (unadjusted 95% CI −1.76 to +2.07). The regimen, comparator and pneumonia reporting differ across trials. The evidence addresses exacerbations and pneumonia in their respective populations. [ETHOS counts and comparisons](../regimen_decisions/README.md) · [TRIBUTE](https://pubmed.ncbi.nlm.nih.gov/29429593/)

**After hypercapnic respiratory failure.** HOT-HMV enrolled people with persistent hypercapnia two to four weeks after an acute episode who also qualified for oxygen and had at least 20 pack-years of smoking. Adding home ventilation prolonged median time to readmission or death from 1.4 to 4.3 months (adjusted hazard ratio 0.49, 95% CI 0.31–0.77). One-year deaths were 16/57 versus 19/59. The survival advantage in stable outpatients overpredicted survival after admission. [HOT-HMV](https://doi.org/10.1001/jama.2017.4451) · [Selection, RESCUE and mortality](../home_ventilation/README.md)

**Smoking cessation after admission.** In SAVE, 10/42 people offered varenicline with counselling and 10/39 offered placebo with counselling had documented abstinence at one year. The trial enrolled fewer participants than planned and used a different cessation definition from the outpatient development trial. The outpatient effect provides little precision about sustained quitting after admission. [Trial counts, deaths and missing follow-up](../cessation_after_admission/README.md)

## Forecasts tested in COPD

Each entry is an active-minus-comparator risk difference in percentage points. The adjusted ParticleGAN learned one multiplier using only trials from the other two diseases. Observed target intervals are unadjusted 95% intervals for the difference of two proportions. Each row represents a treatment decision with its own endpoint and comparator.

| Target outcome | Earlier trial | Adjusted ParticleGAN | Observed target (95% CI) |
| --- | ---: | ---: | ---: |
| Dupilumab severe exacerbations | −1.67 | −0.64 | −2.41 (−5.49 to +0.59) |
| Triple inhaler confirmed pneumonia | +1.78 | +0.92 | +1.94 (+0.88 to +3.02) |
| Varenicline one-year documented cessation | +12.89 | +7.25 | −1.83 (−20.41 to +16.59) |
| Home ventilation one-year deaths | −21.57 | −13.04 | −4.13 (−20.29 to +12.40) |

In TRIBUTE the adjusted model forecast +0.92 points for pneumonia, compared with +1.78 from the earlier IMPACT confirmed-pneumonia frequencies. Reported pneumonia differed by +0.15 points. Its interval covers both predictions. These additional trial comparisons were exploratory and scored after the primary panel. [Trial-level forecasts and intervals](https://github.com/difflabai/alz-perturb-gan/blob/2d0e734ae5245738336b7489a0fab2489736c4b0/research/replication_priorities/treatment_forecasts/predictions.csv) · [Additional trial results](https://github.com/difflabai/alz-perturb-gan/blob/2d0e734ae5245738336b7489a0fab2489736c4b0/research/replication_priorities/treatment_forecasts/application_scores.csv)

Across all three diseases, the fixed half-source comparator had a mean absolute error of 4.34 points, versus 5.44 for the learned ParticleGAN and 6.94 for raw trial frequencies. Removing the treatment-start outcome changed which simple approach had the smallest error. The three-project comparison includes its data, reproducible code, sensitivity analyses and trial-specific limitations. [Full comparison at its frozen revision](https://github.com/difflabai/alz-perturb-gan/blob/2d0e734ae5245738336b7489a0fab2489736c4b0/research/replication_priorities/treatment_forecasts/README.md#what-carried-across-diseases) · [Protocol](https://github.com/difflabai/alz-perturb-gan/blob/2d0e734ae5245738336b7489a0fab2489736c4b0/research/replication_priorities/treatment_forecasts/PROTOCOL.md) · [Accuracy](https://github.com/difflabai/alz-perturb-gan/blob/2d0e734ae5245738336b7489a0fab2489736c4b0/research/replication_priorities/treatment_forecasts/accuracy.csv)

## Prospective result check on 7 December 2026

MISSION has no posted arm-level result for recurrent moderate or severe exacerbations at 90 days. The registry lists recruitment and estimated primary completion on 30 July 2028. The earlier forecast remains pending. [Registry](https://clinicaltrials.gov/study/NCT07587658) · [Frozen forecast](../prospective/README.md)
