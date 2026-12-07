# Which early quits last in smoking-related COPD?

A structured cessation program preserved lung function and improved long-term survival in the randomized Lung Health Study (LHS). A verified early quit still left room for relapse, and some people who were smoking at an early visit quit later. In an independent nicotine-replacement trial, 27 of 44 people with a verified quit at six months also had one at a year. Of the 47 verified quitters at a year, 20 (43%) had lacked verification at six months. Both groups merit follow-up. The data support offering a cessation program and tracking subsequent abstinence, breathing and symptoms. They give limited guidance on which individual would benefit most from additional visits. [LHS intervention](https://doi.org/10.1001/jama.1994.03520190043033) · [Nicotine-replacement trial](https://pubmed.ncbi.nlm.nih.gov/30646142/)

## What changed for patients?

- **Program assignment.** LHS randomized 5,887 smokers aged 35–60 with mild-to-moderate obstruction, about 40 pack-years on average. In the arm receiving behavioral treatment, nicotine gum, maintenance support and a placebo inhaler, five-year postbronchodilator FEV₁ fell 209 mL versus 267 mL with usual care, a 58 mL advantage. The active-ipratropium arm lost 184 mL. The bronchodilator benefit dissipated after withdrawal. In the placebo-inhaler program arm, 37.4% were abstinent at the fifth annual visit and 22.3% had sustained abstinence across all five visits. Usual-care rates were 21.4% and 5.3%. The program used repeated contact over five years. Its randomized comparison estimates the whole package. Among five-year sustained quitters, 7.6% of men and 19.1% of women gained at least 20% of their baseline weight, a burden worth measuring in a follow-up program. [Investigators’ five-year report and Table 2](https://doi.org/10.1155/1995/694781) · [Original randomized trial](https://doi.org/10.1001/jama.1994.03520190043033) · [Weight follow-up](https://pubmed.ncbi.nlm.nih.gov/9801011/)
- **Smoking and lung function.** In the LHS placebo-inhaler and usual-care arms, participants who quit gained 47 mL on average in year one, while continuing smokers lost 49 mL. From years one to five, the mean annual declines were 31 mL in sustained quitters, 43 mL in intermittent quitters and 62 mL in continuing smokers. Smoking status was observed after randomization. In a separate COPD varenicline trial, postbronchodilator FEV₁ changes in abstainers versus continuous smokers were +121.8 versus +37.9 mL at week 12 and −9.6 versus −46.3 mL at week 52. The week-52 contrast was +36.7 mL (P = 0.465), smaller than the +96 mL first-year LHS contrast. At week 52 the Clinical COPD Questionnaire total improved by 1.13 versus 0.25 points (lower is better). These comparisons describe selected smoking trajectories. Individual spirometric recovery remains uncertain after an early quit. [LHS spirometry](https://pubmed.ncbi.nlm.nih.gov/10673175/) · [Independent trial Tables 1 and 3](https://doi.org/10.1016/j.rmed.2011.04.016)
- **Long follow-up.** Among assessed LHS participants abstinent throughout the five-year trial, 93% were abstinent at year 11. Continuing smokers were less likely to enroll in extended spirometry. Over up to 14.5 years, mortality was 8.83 versus 10.38 deaths per 1,000 person-years in the combined intervention and usual-care groups. The published hazard ratio comparing usual care with intervention was 1.18 (95% CI 1.02–1.37). Survival provides a randomized patient outcome measured beyond the intervention. [Eleven-year spirometry](https://pubmed.ncbi.nlm.nih.gov/12204864/) · [Attendance analysis](https://pubmed.ncbi.nlm.nih.gov/17015043/) · [Randomized mortality follow-up](https://pubmed.ncbi.nlm.nih.gov/15710956/)
- **Extending nicotine replacement.** In Ellerbeck's trial, both arms received cessation support. The extended arm had 12 months of offered nicotine replacement and six counseling sessions. At month 12, 60.9% of respondents in the extended arm and 15.7% in standard care reported ongoing nicotine replacement. Verified one-year quitting was 24/197 versus 23/197, a difference of 0.5 percentage points (95% CI −5.9 to +6.9). There were eight versus nine major cardiac events. The paired FEV₁ change comparison included 175 per arm (P = 0.42). Among continuing smokers, reductions in smoke exposure were similar. The extended offer showed no clear additional functional or cessation benefit. Enrollment required reported physician-diagnosed COPD. [Nicotine-replacement trial, Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6324503/)

## Two visits reveal more than the endpoint alone

The source was the first two annual visits in LHS Figure 1, pooled across cessation-plus-placebo-inhaler and usual care. Among 840 quitters at the first visit, the figure shows 673 still abstinent and 146 smoking at the next visit, leaving 21 outside the plotted branches. Among 2,682 smokers, 208 had quit and 2,335 were still smoking, leaving 139 outside the branches. Counting only documented quits gave annual probabilities of 80.1% and 7.8%. Restricting denominators to the two displayed outcomes gives 82.2% and 8.2%. Whether or when individuals without verification actually quit is unknown. [Source figure](https://allwales.icst.org.uk/wp-content/uploads/2020/07/The-Lung-Health-Study.pdf#page=4)

The independent Ellerbeck trial provides CO-confirmed seven-day abstinence and the overlap at months 6 and 12. It randomized 398 people, included 394 in its primary analysis and counted missing verification as smoking. The two observations permit smoking between visits. The following counts reproduce the published margins. [External outcome definitions and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6324503/)

| Markers at months 6 and 12 | Standard support | Extended nicotine replacement |
| --- | ---: | ---: |
| Verified at both | 15 | 12 |
| Verified only at month 6 | 10 | 7 |
| Verified only at month 12 | 8 | 12 |
| Neither visit verified | 164 | 166 |

![Independent quit forecasts and observed lung function by smoking status](cessation.png)

## Does the prediction improve the decision?

Four LHS-only fits used current ParticleGAN 0.16.2 and the exact ALZ Unified v17 formulation. The primary assigned probabilities of 85.3% and 7.7% to a later verified quit in the two early groups. Independent observed rates were 61.4% (27/44, Wilson 95% CI 46.6–74.3%) and 5.7% (20/350, 3.7–8.7%). Forecasts were committed before calculating comparative scores. The [protocol](PROTOCOL.md) records prior knowledge of published outcomes. Disease severity, intervals and ascertainment differ across the two studies.

| Rule | Predicted later quit after early quit | Predicted later quit otherwise | Independent Brier error |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 85.3% | 7.7% | 0.08108 |
| ParticleGAN challenger | 84.6% | 6.9% | 0.08048 |
| Source transition rates | 80.1% | 7.8% | **0.07864** |
| Source rates scaled to six months | 89.3% | 4.2% | 0.08323 |
| Carry early status forward | 100% | 0% | 0.09391 |
| Source rate for everyone | 25.0% | 25.0% | 0.12218 |

The primary Brier error exceeded the raw comparator by 0.00245 (conditional stratified bootstrap 95% interval +0.00088 to +0.00402). This interval resamples external participants within the two treatment arms and early-status groups, holding the source estimates fixed. Neither arm favored the primary. The half-year rule assumes a stable two-state transition process. Both ParticleGAN settings retained the same thresholded seed-average probabilities at 750, 1,500 and 3,000 updates. The primary missed the advancement rule. [Complete forecasts and scores](results.json)

Among LHS participants still on their original abstinent path, the fractions documented abstinent at the next visit rose from 80.1% to 89.0%, 90.3% and 93.7%. The corresponding newly documented quits among those still on the original smoking path were 7.8%, 6.5%, 6.5% and 6.8%. These increasingly selected groups show why a first quit and several consecutive quits have different prognoses. In the separate LHS ipratropium arm, a descriptive same-year check using the local 34.8% first-year quit fraction predicted 34.7% at year two with ParticleGAN and 32.9% with source rates. The reported year-two proportion was 33.9%. [LHS Figure 1](https://allwales.icst.org.uk/wp-content/uploads/2020/07/The-Lung-Health-Study.pdf#page=4) · [Randomized arm rates](https://doi.org/10.1155/1995/694781)

## Can local calibration help after a COPD hospitalization?

SAVE randomized 42 people to a 12-week course of varenicline and 39 to placebo, with intensive counseling after hospitalization for an exacerbation. In its reported week-12 continuous-abstinence analysis, 19/38 versus 10/37 met the criterion. At week 52, 10/39 in each assessed arm met the primary criterion (published RR 1.00, 95% CI 0.47–2.13). Other nicotine use was reported by 24.4% versus 55.3% at week 52. The trial recruited 81 of a planned 276. The numerators and the visit-specific denominators matter for interpreting apparent durability. [SAVE primary report and Table 2](https://doi.org/10.1080/15412555.2019.1703928)

For an exploratory test in these new participants, we calibrated each source model's overall predicted quit count against the Ellerbeck outcomes with one log-odds intercept. We then forecast the **seven-day point** outcome using the week-26 quit counts in SAVE (15 and 11). At week 52, 14/42 (33.3%) and 10/39 (25.6%) had a documented point quit per randomized participant. Without adjustment the primary predicted 35.4% and 29.6%. With local calibration it predicted 29.2% and 23.9%. Mean absolute error changed from 3.03 to 2.91 percentage points. The raw LHS transitions gave 1.39 points, carrying the week-26 proportions forward gave 2.47, calibrated raw transitions gave 3.98 and direct Ellerbeck transitions gave 5.99. The result uses just two aggregate arm outcomes. Validating individual predictions would require linked observations in further discharge cohorts. [Six forecasts and trial counts](discharge.json) · [SAVE verified point and continuous outcomes](https://pubmed.ncbi.nlm.nih.gov/31854207/)

## Reproduce

From the repository root, with NumPy, PyTorch, ParticleGAN 0.16.2, Pillow, Matplotlib, requests, Poppler and Tesseract available, run the following. The source replay verifies all 18 LHS figure labels and the external trial margins. Each refit checks the live PyPI wheel and compares archived generator, critic and prior parameters, intermediate readouts and final draws.

```bash
python -B research/durable_cessation/sources.py
for setting in primary challenger; do
  for seed in 22 251; do
    python -B research/durable_cessation/fit.py "$setting" "$seed"
  done
done
python -B research/durable_cessation/score.py
python -B research/durable_cessation/discharge.py
python -B research/durable_cessation/figure.py
python -B research/build.py --check
```
