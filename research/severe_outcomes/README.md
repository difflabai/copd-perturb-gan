# Do fewer COPD exacerbations translate into fewer hospital-level attacks?

In ETHOS, high-dose budesonide triple therapy reduced moderate or severe exacerbations relative to dual bronchodilators. At least one severe attack occurred in 219/2,137 versus 239/2,120 people. The absolute reduction in people with a severe attack remains uncertain.

Both trials followed symptomatic patients with moderate-to-very-severe COPD and an exacerbation history for 52 weeks. IMPACT compared fluticasone furoate/umeclidinium/vilanterol with umeclidinium/vilanterol. The triple arm had fewer people with a severe exacerbation, while 317/4,151 versus 97/2,070 had investigator-reported pneumonia and 199 versus 57 had serious pneumonia. The time-to-first composite of severe exacerbation or serious pneumonia favored triple therapy (HR 0.83, 95% CI 0.72 to 0.96). A patient could have both events. Many participants entered on an inhaled corticosteroid, so randomization could also withdraw prior treatment. [IMPACT randomized trial](https://doi.org/10.1056/NEJMoa1713901) · [Participant counts and composite safety analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/)

ETHOS compared twice-daily budesonide (320 μg)/glycopyrrolate/formoterol against glycopyrrolate/formoterol. The efficacy analysis estimated 1.08 versus 1.42 moderate or severe exacerbations per patient-year (rate ratio 0.76, 95% CI 0.69 to 0.83). For severe exacerbations alone, the rate ratio was 0.84 (0.69 to 1.03). The FDA’s treatment-policy analysis including follow-up after treatment discontinuation counted 247 versus 261 people with severe attacks, with a rate ratio of 0.91 (0.75 to 1.10). Across steroid-containing ETHOS arms, confirmed pneumonia occurred in 3.5–4.5% versus 2.3% on dual bronchodilators. The model uses the efficacy-analysis person counts below. Its scope is patients with an exacerbation history and a smoking history of at least 10 pack-years. [ETHOS randomized trial](https://doi.org/10.1056/NEJMoa1916046) · [Registered results](https://clinicaltrials.gov/study/NCT02465567?tab=results) · [FDA Tables 19–20](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=65)

## What the trials measured

Each row counts people with at least one event. Differences are active minus comparator per 100 participants, with pointwise Newcombe 95% confidence intervals. The within-affected fraction describes each observed group. Randomization does not preserve comparability after selecting people who experienced an event.

| Trial | Outcome | Active | Comparator | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| IMPACT | Moderate or severe attack | 1,959/4,151 | 1,036/2,070 | −2.85 (−5.49 to −0.22) |
| IMPACT | Severe attack | 447/4,151 | 272/2,070 | −2.37 (−4.14 to −0.67) |
| IMPACT | Severe attack among those with moderate or severe attack | 447/1,959 | 272/1,036 | −3.44 (−6.74 to −0.22) |
| ETHOS | Moderate or severe attack | 1,026/2,137 | 1,056/2,120 | −1.80 (−4.80 to +1.20) |
| ETHOS | Severe attack | 219/2,137 | 239/2,120 | −1.03 (−2.89 to +0.84) |
| ETHOS | Severe attack among those with moderate or severe attack | 219/1,026 | 239/1,056 | −1.29 (−4.84 to +2.27) |

## What ensifentrine episode counts establish

ENHANCE-1 and ENHANCE-2 were separate 24-week trials of ensifentrine versus placebo. They enrolled fewer frequent exacerbators and excluded concurrent LABA/LAMA treatment. The FDA published how many people had an exacerbation, and how many moderate and severe episodes occurred. A patient may have several episodes. In ENHANCE-1 the counts permit 4–8 treated and 1–5 placebo patients with at least one severe episode. In ENHANCE-2 they permit 2–8 and 1–5. The resulting active-minus-placebo risk differences range from −0.93 to +1.32 per 100 and −1.32 to +1.26 per 100, respectively, before sampling uncertainty. Both a reduction and an increase in patients hospitalized are compatible with the counts. A count of distinct hospitalized patients in each randomized arm would resolve this ambiguity. [FDA Table 25](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2024/217389Orig1s000IntegratedR.pdf#page=54) · [Bounds by arm](people_bounds.csv) · [Trial differences](difference_bounds.csv)

## External prediction

The direct model learns severe attack among all source participants. The conditional model learns its frequency among those with moderate or severe attack. In the external update every conditional method receives the broader event count and population size in both target arms. It multiplies each broader-event rate by its source estimate of the fraction with the specific outcome. The target’s specific events are withheld until scoring. The trial results were public at selection. This is a retrospective test. [Frozen rules](PROTOCOL.md) · [Source counts](source.csv) · [Model draws by arm and seed](draws.csv)

| Method | Source-only difference per 100 | Updated difference per 100 | Updated absolute error per 100 | Updated log loss among affected |
|---|---:|---:|---:|---:|
| Conditional ParticleGAN, primary | −2.93 | −2.68 | 1.65 | 0.5304 |
| Conditional ParticleGAN, alternative | −2.55 | −2.30 | 1.28 | 0.5295 |
| Direct ParticleGAN, primary | −4.31 | — | — | — |
| Direct ParticleGAN, alternative | −6.74 | — | — | — |
| Smoothed arm fractions | −2.38 | −2.13 | 1.10 | 0.5287 |
| Observed arm fractions | −2.37 | −2.12 | 1.10 | 0.5287 |
| Pooled fraction | −0.69 | −0.43 | 0.59 | 0.5279 |
| Learned shrinkage | −1.95 | −1.70 | 0.68 | 0.5284 |

The primary model missed the prespecified criteria for preferring it over both benchmarks. With the broader event count available, its absolute error in the treatment difference was 1.65 per 100, compared with 1.10 for smoothed arm fractions and 0.68 for learned shrinkage. Its own source-only conditional error was 1.91 per 100. Leave-one-person-out prediction in the source selected a pooled weight of 0.25. [Arm-level predictions and both losses](scores.csv) · [Source cross-validation](pooling.csv)

The two trials used different steroids and bronchodilators. The observed fractions of exacerbating patients who had a severe attack were 22.8% versus 26.3% in IMPACT and 21.3% versus 22.6% in ETHOS. Observing that fewer people had any attack gives only partial information about how many needed hospital care.

Between the two trials, the crude treatment difference for the specific outcome changed by +1.35 per 100. A symmetric arithmetic decomposition assigns +0.24 to changes in broader-event frequency and +1.11 to changes in the fraction with the specific outcome. The components describe the observed counts and can offset each other. [Arm-specific decomposition](decomposition.csv) · [Paired loss comparisons and 95% intervals](comparisons.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md). All 16 fits use ParticleGAN 0.16.2 and the [ALZ Unified v17 formulation](../patient_outcomes/formulation.json), with two seeds per arm, method and transport setting, 3,000 updates per fit and 4,096 draws. Each training row stores observed participant counts. Generated draws add no participants.

```sh
python research/verify_formulation.py --check-pypi
python research/severe_outcomes/train.py prepare
python research/severe_outcomes/analyze.py freeze
python research/severe_outcomes/analyze.py update
python research/severe_outcomes/analyze.py score
python research/severe_outcomes/episodes.py
```

Refit one model with `python research/severe_outcomes/train.py fit conditional active primary 22`. The [archived fits](fits) include receipts and learning curves.
