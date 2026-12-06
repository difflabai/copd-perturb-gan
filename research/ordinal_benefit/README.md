# How many people might feel better with add-on dupilumab?

In the NOTUS week-52 analysis, 128 of 362 dupilumab recipients and 93 of 359 placebo recipients had a documented improvement of at least 12 points in respiratory quality of life. The difference was 9.5 per 100 patients. Patient selection, incomplete follow-up and the response threshold matter when interpreting this result.

BOREAS and NOTUS studied dupilumab 300 mg subcutaneously every two weeks as an add-on to inhaled maintenance therapy in symptomatic patients with recurrent exacerbations, at least 10 pack-years of smoking and blood eosinophils of at least 300/µL. St George’s Respiratory Questionnaire (SGRQ) measures respiratory symptoms, activity limitations and impacts. Lower scores are better. We ranked week-52 improvement from baseline into four categories, below 4, 4–<8, 8–<12 and at least 12 points. In BOREAS the counts meeting each successive threshold were 241, 196 and 158 of 468 on dupilumab versus 203, 160 and 125 of 471 on placebo. In NOTUS they were 186, 155 and 128 of 362 versus 167, 124 and 93 of 359. These thresholds describe the same people. The favorable differences at the larger exploratory thresholds do not establish replication of the prespecified 4-point or mean-score outcome. [BOREAS sponsor tables, pp. 978, 1001 and 1024](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=978) · [NOTUS tables, pp. 1168, 1191 and 1214](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1168)

Moderate or severe exacerbation rate ratios were 0.70 (95% CI 0.58–0.86) and 0.66 (0.54–0.82) in BOREAS and NOTUS. The NOTUS mean week-52 SGRQ comparison was inconclusive. Serious adverse events occurred in 65/469 versus 74/470 in BOREAS and 65/469 versus 79/464 in NOTUS safety populations. The most consistent practical benefit is fewer exacerbations in this selected population. Structural repair and a return of lost lung function would require different measurements. [BOREAS](https://doi.org/10.1056/NEJMoa2303951) · [NOTUS](https://doi.org/10.1056/NEJMoa2401304) · [BOREAS registry](https://clinicaltrials.gov/study/NCT03930732?tab=results) · [NOTUS registry](https://clinicaltrials.gov/study/NCT04456673?tab=results)

## What can the two groups tell us about personal benefit?

Each participant experiences only one assigned treatment. For each trial we considered every pairing of potential outcomes that reproduces its two observed distributions. The first range below gives the smallest and largest fraction who could have a strictly better category if assigned active treatment. That can include avoiding deterioration. The range for worse outcomes is optimized separately. The final column answers a different, observable comparison between two independently drawn people, one from each arm. Ties count as neither better nor worse. [Method](https://doi.org/10.3102/1076998618776435) · [Arm counts and thresholds](clinical.csv)

| Comparison | Better category | Sampling envelope for better | Worse category | Better than a separate control patient |
|---|---:|---:|---:|---:|
| BOREAS | 8.4–51.5% | 0.0–57.7% | 0.0–43.1% | 35.6% |
| NOTUS | 9.5–51.4% | 0.0–58.4% | 0.0–46.5% | 35.7% |

The ranges for better and worse plug in the observed frequencies. Sampling uncertainty is additional. The 95% envelope projects simultaneous exact binomial intervals across both arms and all cumulative thresholds in a trial. It treats participants as independent within arms. Applying the causal interpretation requires comparable randomized populations and comparable outcome ascertainment. Selection into a rated subset can undermine that interpretation. Each range concerns one endpoint, and different pairings can attain different extremes. The filing counted missing questionnaires as nonresponse, including 53 treated and 71 control participants in BOREAS and 45 and 49 within the NOTUS week-52 cohort. Only 362/470 and 359/465 randomized NOTUS participants had the opportunity to reach week 52 at the analysis cutoff. Keeping the prespecified coding within the analysis cohort and allowing those outside it any outcome gives 0–62.6% for a better category in all randomized participants. Also allowing actual questionnaire outcomes to vary for imputed nonresponses gives 0–72.1%, before sampling uncertainty. A two-category gain on this thresholded scale does not represent a fixed number of SGRQ points. [Missing-outcome bounds](bounds.csv) · [Sponsor rules](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1168)

Conditioning on the reported baseline post-bronchodilator FEV₁ ≥50% predicted subgroup and its complement changed the standardized lower bound in NOTUS from 9.8% to 10.1%. In a separate exploratory analysis, conditioning on current versus former smoking changed it from 9.5% to 10.5%. Both upper bounds stayed near 51%. Within each comparison the same pooled stratum weights were used in both randomized arms. These small changes leave considerable uncertainty about personal response. The two stratifications overlap and were analyzed separately. [Standardized bounds](stratified_bounds.csv) · [Response thresholds by stratum](stratified_thresholds.csv) · [FEV₁ subgroup, Tables 4-60–62](https://www.g-ba.de/downloads/92-975-7825/2024_07_25_Modul4J_Dupilumab.pdf#page=211) · [Smoking subgroups, sponsor tables 3.11, 4.11, 5.11](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=992)

## Can the first trial forecast the distribution in the next?

Eight new fits use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. Each source arm has two transport settings and two seeds, with 3,000 updates and 4,096 draws per fit. Each training row represents one recorded person’s category. Both arms use the same rank scale and latent draw seeds. Equal spacing of category labels is a modeling choice. We retained the soft and nearest-rank forecasts, distinct trained weights, optimizer settings, source hashes and learning curves. [Formulation](../patient_outcomes/formulation.json) · [Fit receipts](fits) · [Forecasts before scoring](forecasts.csv)

| Validation | Forecast | Ranked probability score | Log loss |
|---|---|---:|---:|
| NOTUS | ParticleGAN | 0.23257 | 1.15060 |
| NOTUS | Earlier trial, separate arms | 0.23192 | 1.13984 |
| NOTUS | Earlier trial, arms pooled | 0.23330 | 1.14289 |

Smaller scores mean more accurate arm distributions. The rule required both scores to improve against both baselines, with all paired 95% intervals excluding zero. The primary validation missed this rule. The intervals condition on the fitted forecasts and on the validation cohort. The trials and their outcomes were public before selection. In NOTUS the earlier trial’s separate arm frequencies beat the primary model on both measures. When the predicted arm frequencies were held fixed and generated patients were paired in different ways, the apparent proportion benefiting varied substantially. The randomized results do not validate any of those pairings. [Prespecified rules](PROTOCOL.md) · [All forecasts scored](scores.csv) · [Paired comparisons](comparisons.csv)

From the same two generated sets of ranks, the fraction with better outcomes under active treatment was 29.9% with shared draw indices, 24.3% with ranks aligned, 53.1% with ranks reversed. All three pairings have identical arm frequencies and identical external validation scores. A shared random seed adds no observations about an individual patient. The forecasted endpoints of the possible benefit range can be checked against the validation arm distributions. [Alternative pairings](couplings.csv) · [Bound endpoint errors](forecast_bounds.csv)

To reproduce the tables, install the [treatment research requirements](../patient_outcomes/requirements.txt) and run the following from the repository root.

```sh
python research/ordinal_benefit/forecast.py
python research/ordinal_benefit/analyze.py
python research/ordinal_benefit/secondary.py
python research/ordinal_benefit/test_ordinal.py
python research/verify_formulation.py --check-pypi
```
