# Influenza vaccination and hospital admission in older adults with COPD

**Influenza vaccination reduced influenza-related respiratory illness in a randomized COPD trial.** In 125 people with spirometrically classified COPD, the vaccine group had 6.8 episodes per 100 person-years and the placebo group had 28.1. The difference was 21.3 fewer per 100 person-years (rate ratio 0.24, p=0.005). The trial found similar overall acute respiratory illness across groups. Local reactions affected 27% versus 6%. The same participants had spirometry, breathlessness and six-minute walking assessed at one and four weeks, with no significant change detected. [COPD efficacy trial](https://pubmed.ncbi.nlm.nih.gov/15189916/) · [Companion safety report](https://pubmed.ncbi.nlm.nih.gov/15612969/)

**High dose provided a smaller additional benefit over standard dose.** Two randomized trials compared inactivated vaccines in adults aged 65 or older. Across 466,320 seasonal assignments in 330,045 people, there was one fewer first influenza or pneumonia admission per 1,839 high-dose vaccinations (published 95% CI 1,049 to 9,756). In the chronic lung disease subgroup the estimated reduction was 1.11 admissions per 1,000 substitutions. The confidence interval includes harm, and we found no separate admission counts for the COPD-only subgroup. The 2026–27 US CDC guidance prefers high-dose inactivated, recombinant or adjuvanted vaccine at age 65 or older. It supports giving an available age-appropriate product when none of the preferred products is available. These trials directly compared high-dose with standard-dose inactivated vaccine. [FLUNITY-HD, Figure 2 and Table 2](https://doi.org/10.1016/S0140-6736(25)01742-8) · [CDC guidance](https://www.cdc.gov/flu/hcp/acip/)

![Published relative effects with confidence intervals and first admissions averted per 1,000 vaccinations](admissions.png)

## What happened in each trial

The Danish feasibility study reported 10 admissions among 6,245 high-dose recipients and 28 among 6,232 standard-dose recipients. That implied 2.89 fewer admissions per 1,000. Among 850 participants with chronic lung disease, ten had the endpoint. Of those 850, 404 had COPD (220 high dose, 184 standard dose). The hazard ratio for admission was 0.95 (95% CI 0.28 to 3.30) in chronic lung disease and 0.22 (0.08 to 0.57) in participants without it. The interaction p value was 0.064. These event totals and hazard ratios cannot identify the absolute effect in COPD. [DANFLU-1](https://doi.org/10.1056/EVIDoa2200206) · [Pilot subgroup report, Table 2 and Figure 2](https://pubmed.ncbi.nlm.nih.gov/41177098/)

| First influenza or pneumonia admission | High dose | Standard dose | Fewer per 1,000 |
| --- | ---: | ---: | ---: |
| Denmark, three later seasons | 1,138/166,218 | 1,210/166,220 | 0.43 |
| Galicia, two later seasons | 174/67,093 | 227/66,789 | 0.81 |
| Both trials | 1,312/233,311 | 1,437/233,009 | 0.54 |
| With chronic lung disease in those trials | 390/16,022 | 406/15,954 | 1.11 |
| Without chronic lung disease | 922/217,287 | 1,031/217,048 | 0.51 |
| Finland, separate 2019–20 season | 62/16,549 | 62/16,544 | <0.01 |

**Most of the pooled absolute benefit came from influenza-coded admissions.** Of the 0.54 fewer composite admissions per 1,000, 0.46 came from participants with an influenza code and 0.08 from the rest. Thirteen high-dose and 21 standard-dose recipients met both the influenza and pneumonia endpoints. Lab-confirmed influenza admissions were 249 versus 365 (31.9% relative reduction, 95% CI 19.7–42.2). The relative reduction in pneumonia-coded admissions was 2.3% (−6.0 to 10.0). Serious events identified by registry screening over about three months numbered 16,032 in 232,995 high-dose assignments and 15,857 in 232,405 standard-dose assignments. These are counts of hospitalizations and deaths in the Danish as-treated and Galician per-protocol populations. [Primary paper](https://doi.org/10.1016/S0140-6736(25)01742-8) · [Appendix Tables S7–S9](https://ars.els-cdn.com/content/image/1-s2.0-S0140673625017428-mmc1.pdf)

The higher-risk subgroup included 16,352 seasonal assignments with COPD out of 31,976 with chronic lung disease. The full paper's crude relative reduction for chronic lung disease was 4.3% (95% CI −10.2 to 17.0). At the observed standard-dose risk of 25.45 per 1,000, applying those relative limits gives a range from 2.60 more to 4.33 fewer admissions per 1,000. This calculation holds the baseline fixed. Evidence for a difference in relative effect by lung disease status was weak (interaction p=0.41). Nine Danish assignments lacked baseline registry data. Smoking history, spirometric severity, prior exacerbations and inhaler use were unavailable for scoring individuals. [Primary paper, Table 1 and Figure 2](https://doi.org/10.1016/S0140-6736(25)01742-8)

The independent Finnish study stopped after one pandemic-shortened influenza season. Its registry reports the same 62 cases per arm for the J09–J18 composite and J12–J18 pneumonia, and reports six versus eight for J09–J11 influenza. We retain the registered composite directly. Its primary outcome was broader, with cardiovascular or respiratory admission in 257 versus 272. The Finnish results are an additional check outside the two-country score. [Registry results](https://clinicaltrials.gov/study/NCT04137887?tab=results) · [FinFluHD paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10990679/)

## How well did the pilot predict the dose decision?

We froze the [protocol](PROTOCOL.md), then all [eight fits and forecasts](https://github.com/difflabai/copd-perturb-gan/commit/7a26845568171c1f62f32e30aecf07fbbf8373fe). This is a retrospective test. The later trials' primary counts and the chronic lung disease abstract were already public and seen during study design. We extracted the component, seasonal, Finnish and subgroup arm counts after freezing the forecasts. The Danish studies may share participants. Trial, season and subgroup rows above overlap.

The original ParticleGAN models predicted zero events in both arms. Giving training events 128 times their ordinary weight and correcting the predicted odds recovered admission risks of 2.79 per 1,000 with the primary model and 2.65 with the challenger. Each model again assigned the same risk to both doses, including in each individual fit. The source-only estimate shrinking the pilot log risk ratio toward no effect performed best on both prespecified scores. Average errors below give Denmark and Galicia equal weight. Each country's Brier loss weights individual seasonal assignments equally.

| Pilot-only forecast | Fewer per 1,000 forecast | Mean Brier loss | Mean absolute error in benefit per 1,000 |
| --- | ---: | ---: | ---: |
| Pilot arm risks | 2.89 | 0.00500890 | 2.27 |
| Pooled risk, equal across doses | 0 | 0.00500772 | 0.62 |
| Shrunken pilot risk ratio | 0.71 | 0.00500762 | 0.19 |
| Original ParticleGAN, both variants | 0 | 0.00502907 | 0.62 |
| Event-weighted ParticleGAN, primary | 0 | 0.00500879 | 0.62 |
| Event-weighted ParticleGAN, challenger | 0 | 0.00500943 | 0.62 |

Our illustrative procurement cutoff was one fewer first admission per 1,000 extra high-dose vaccinations. The pilot arm risks crossed it. Neither later country's overall point estimate did. The chronic lung disease point estimate narrowly crossed the cutoff with considerable uncertainty. That threshold is a study assumption. Decisions about vaccine supply also depend on price, other outcomes and local seasonal risk.

A second estimate used the proportion of composite cases with an influenza code in each target standard-dose group (14.8% in Denmark and 40.5% in Galicia). Applying the earlier trial's 24.2% relative benefit against symptomatic confirmed influenza to the expected influenza-coded admissions predicted 0.26 and 0.33 fewer composite admissions per 1,000, respectively. The effects observed were 0.43 and 0.81. The estimate uses target control outcomes, assumes no change in pneumonia without a flu code and transfers an efficacy estimate between different endpoints. [Earlier dose trial](https://pubmed.ncbi.nlm.nih.gov/25119609/) · [Forecasts by reference risk](forecasts.json) · [Results](scores.json)

## Source reconciliation and reproduction

- Figure 2 gives 1,953/434,335 composite events without chronic lung disease (0.450%) and 796/31,976 with chronic lung disease (2.489%). The later congress abstract reports 0.50% and 2.49%, respectively. We used the full paper's arm counts, which reproduce all 2,749 admissions, and its published confidence intervals. [Figure 2](https://doi.org/10.1016/S0140-6736(25)01742-8) · [Congress abstract](https://doi.org/10.1183/13993003.congress-2026.OA6706)
- Appendix Table S9 prints 42/9,848 high-dose coded influenza admissions in 2022–23 alongside 0.02% and 77.8% relative effectiveness against nine standard-dose admissions. Two cases reproduce both figures and the total of 164 across seasons (2 + 76 + 86). The [count file](outcomes.csv) preserves the printed numerator alongside the reconciled one. Primary and subgroup admission totals are independent of this correction. [Appendix Table S9](https://ars.els-cdn.com/content/image/1-s2.0-S0140673625017428-mmc1.pdf)

From the repository root, run the following commands. Source verification requires Poppler and Python Requests. Scoring requires NumPy, and the figure requires Matplotlib. Refitting additionally uses the [shared environment](../replication_priorities/risk_readout/requirements.txt). The fit checks the current PyPI wheel and installed package contents. The frozen ALZ Unified v17 formulation uses ParticleGAN 0.16.2. Each archive includes model parameters, learning-curve readouts and final draws.

```sh
python -B research/influenza_dose/sources.py /tmp/influenza-dose-sources
python -B research/influenza_dose/forecast.py
python -B research/influenza_dose/score.py
python -B research/influenza_dose/plot.py
for sampling in original enriched; do
  for model in primary challenger; do
    for seed in 22 251; do
      python -B research/influenza_dose/fit.py "$sampling" "$model" "$seed"
    done
  done
done
```
