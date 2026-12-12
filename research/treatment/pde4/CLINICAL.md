# Did the local drug effect translate into fewer COPD attacks?

**No clear reduction with inhaled tanimilast.** The primary analysis in 3,024 people found 1.066 and 1.033 times the rate on placebo. A secondary result raises a question about **more severe attacks**. The adjusted severe event rates were higher, while crude intervals for the number of people affected included no difference. Neither the main health-status analysis nor the lung-function analysis showed a clear advantage.

[Main results, pp. 21–23](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=21) · [Counts](event_counts.csv) · [Ratios and intervals](effects.csv) · [Absolute differences](risks.csv) · [Reproduce](REPLAY.md) · [Questions for the study team](COUNTS.md)

![Forest plots for both doses, one showing adjusted event rates and one showing extra participants per thousand with any event. Only the two secondary adjusted severe rate estimates have lower limits above 1.](attacks.png)

## Why this drug is useful to test models

Blocking PDE4 can change local inflammatory signaling. An inhaled treatment might reach sputum with limited exposure elsewhere. That is measurable. The clinically important question is whether people get through the year with fewer attacks and tolerable harms.

In the [earlier crossover study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6688371/), the geometric mean total concentrations measured two hours after inhalation were 4.9 and 10.2 million pg/mL in sputum. Using [parent mass 687.5 g/mol](https://pubchem.ncbi.nlm.nih.gov/compound/70662473), these correspond to **7.13 and 14.84 µM**, versus plasma peaks of 0.00355 and 0.00655 µM. The [sputum estimates](kinetics.csv) average collections over three days and have CVs above 120%. The 10 µM model input falls between the two total sputum values. Active concentration in cells, binding in mucus, deposition and time course remain uncertain. Neither exposure nor the [reported sputum RNA changes](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085203/) implies improved airway function.

## What happened over 52 weeks

[PILASTER](https://clinicaltrials.gov/study/NCT04636801) enrolled people with chronic bronchitis, symptomatic COPD, at least 10 pack-years, post-bronchodilator FEV₁ below 60% predicted and at least one prior moderate or severe exacerbation. The [sponsor’s report, pp. 8–12](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=8) describes current or former smokers and continued inhaled triple therapy. In the main cohort 3,026 were randomized. Two did not start treatment. We use the 3,024 in the sponsor's main analysis. Dose labels below are total daily micrograms. The earlier crossover study reported 800 and 1,600 µg **twice daily**.

| Main cohort | 1,600 µg | 3,200 µg | Placebo |
|---|---:|---:|---:|
| Participants | 1,008 | 1,009 | 1,007 |
| Years observed | 948.58 | 964.16 | 968.33 |
| People with at least one moderate or severe attack | 369 | 366 | 374 |
| Episodes after the first | 189 | 190 | 172 |
| All moderate or severe episodes | 558 | 556 | 546 |
| Adjusted annual rate | 0.554 | 0.537 | 0.520 |
| Adjusted rate ratio vs placebo, 95% CI | 1.066 (0.930–1.222) | 1.033 (0.901–1.184) | Reference |
| People with at least one severe attack | 74 | 70 | 54 |
| Severe episodes after the first severe episode | 11 | 14 | 5 |
| All severe episodes | 85 | 84 | 59 |
| Adjusted severe rate ratio, 95% CI | 1.492 (1.036–2.148) | 1.456 (1.012–2.094) | Reference |

The [primary rate comparison](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=23) adjusts for country, prior attacks, airflow limitation and time observed. Neither 95% interval includes a reduction of 15% (ratio 0.85). This is a descriptive reference. The trial did not test equivalence. The same conclusion about absence of clear benefit held on treatment (1.083 and 1.025) and for the combined cohort including China (1.074 and 1.056).

The **first-event count hides the repeats**. There were 5 and 8 fewer people with attacks but 17 and 18 additional episodes after the first compared with placebo. The net gaps were +12 and +10 attacks, or +2.44 and +1.28 per 100 observed years. Rates from the participant totals and [crude decomposition](rates.csv) cannot recover the adjusted model. A shared denominator for the first and later components describes the burden. It cannot estimate conditional risk after an attack.

## How seriously should the severe signal be taken?

The registry classifies an attack requiring admission or resulting in death as severe. Most of the raw severe count gap involved more people having an attack. The 26 and 25 extra severe episodes include 20 and 16 extra first severe episodes. On a person scale the excess was 19.8 per 1,000 (95% CI −1.6 to 41.4) and 15.8 (−5.3 to 37.0). These [unadjusted intervals](risks.csv) ignore differences in observation time. They address the probability of at least one event.

* The [severe event rate analysis, pp. 39–43](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=39) gave nominal P = 0.032 and 0.043. Neither passes even a simple 0.025 check for two comparisons. In the alternative on-treatment analysis the estimates remained above one, 1.527 (1.046–2.228) and 1.384 (0.944–2.029). The [time to first severe attack, p. 56](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=56) gave adjusted hazard ratios 1.468 (1.033–2.085) and 1.389 (0.973–1.981).
* The separate China cohort had 75, 87 and 65 severe events over 130.35, 132.51 and 134.58 years. Its absolute rates differ markedly, it stopped early, and pooling would obscure that difference. Its direction is descriptive. The global figures include both populations and cannot serve as an independent replication.
* Both doses share the same control, many outcomes were analyzed, and treatment discontinuations differed (146, 127, 109). These observations do not establish drug-induced harm. [The sponsor reported no new safety signal](https://www.chiesi.com/en/media-hub/news/tanimilast-phase-3-pilaster-study-copd-results.html). An independently adjudicated severe-outcome analysis accounting for dropouts and the planned comparisons is worth requesting.

## Other outcomes matter

At week 52 the adjusted differences in St George's Respiratory Questionnaire total score were −0.63 points (−2.03 to +0.76) and −1.27 (−2.66 to +0.11) for the lower and higher dose. The key secondary comparison missed. On treatment, the higher dose gave −1.45 (−2.84 to −0.06). In a separate analysis at least a four-point improvement occurred in 484/1,009 at the higher dose versus 434/1,007 on placebo, a crude +4.9 percentage points. The lower dose had 445/1,008 responders. The favorable findings are nominal. The adjusted FEV₁ differences were +16 mL (−7 to 39) and +11 mL (−12 to 33), respectively in lower and higher dose order. [Health-status and lung-function results](other_outcomes.csv) · [Sponsor report, pp. 29–34 and 57–59](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=29)

[Serious treatment-emergent events](safety.csv) affected 130/1,008, 120/1,009 and 114/1,007 in the main cohort. The combined safety table gives 198/1,164, 197/1,165 and 173/1,161. Use the arm denominators. [Page 71](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw#page=71) gives a conflicting narrative total. The safety window and the 52-week efficacy analysis differ. Do not add severe attacks to serious adverse events.

## Does this rule out oral roflumilast?

No. Population, previous therapy, drug and route matter. In [two trials of symptomatic severe disease](https://pubmed.ncbi.nlm.nih.gov/19716960/), oral roflumilast lowered moderate or severe attacks from 1.37 to 1.14 per person-year. With more background treatment, the [REACT primary comparison](https://pubmed.ncbi.nlm.nih.gov/25684586/) gave 0.868 (0.753–1.002), with a favorable sensitivity analysis. [RE2SPOND](https://pubmed.ncbi.nlm.nih.gov/27585384/) gave 0.92 (0.81–1.04). Adverse events led to stopping treatment in 11.7% versus 5.4%. This is the [same comparison](../trial_effects/adjudicated.csv) used in our previous model test. A [short former-smoker trial](https://pubmed.ncbi.nlm.nih.gov/30964381/) found no improvement in mucus clearance.

Use the existing clinical comparisons to specify who might benefit. A result from an inhaled experimental inhibitor cannot settle that decision. The [other phase 3 trial](https://clinicaltrials.gov/study/NCT04636814) included oral roflumilast. I could not verify outcome results in its [European record](https://ctis.eu/trial/2023-510174-13-00) as of this review. Leave the direct comparison open.
