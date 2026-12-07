# Can baseline lung tests identify who benefits from inhaled treprostinil in PH-COPD?

**The available evidence does not support advancing inhaled treprostinil for pulmonary hypertension associated with COPD (PH-COPD), even in the proposed responder subgroup.** The randomized PERFECT trial stopped early over safety concerns. Participants with evaluable crossover walks had similar changes on drug and placebo. More people experienced serious adverse events during drug exposure. A model trained on an earlier COPD pilot overpredicted walking gains, and a safety model trained in interstitial lung disease missed the direction of the COPD drug–placebo difference. [PERFECT trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/) · [Trial registry results](https://clinicaltrials.gov/study/NCT03496623?tab=results) · [Reproduced estimates](results.json)

![Left, mean six-minute walking distance declined about five metres on both drug and placebo. The model forecast a gain of 15 to 27 metres on drug. Right, 17 of 66 drug-exposed and 6 of 58 placebo-exposed participants had a serious adverse event.](decision.png)

## What happened in the randomized COPD trial?

PERFECT enrolled patients with COPD, mean pulmonary artery pressure (mPAP) of at least 30 mmHg and pulmonary vascular resistance of at least 4 Wood units. A baseline CT excluded pulmonary fibrosis. Of 108 people who received low-dose drug during the run-in, nine experienced a serious adverse event and 11 had an adverse event leading to treatment discontinuation. The study randomized 76 people, 64 in a crossover design and 12 in a parallel design. In total, 48 received both treatments, 18 received only active treatment after randomization and 10 received only placebo after randomization. [PERFECT, study design and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/) · [Registry participant flow](https://clinicaltrials.gov/study/NCT03496623?tab=results)

| Outcome | Treprostinil | Placebo |
|---|---:|---:|
| Mean change in six-minute walk at 12 weeks, crossover | −4.47 m (38 evaluable) | −5.14 m (42 evaluable) |
| Median change in six-minute walk, crossover | 0 m | 0 m |
| Mean change in six-minute walk at 12 weeks, parallel | +20.33 m (3 evaluable) | +18.50 m (4 evaluable) |
| Participants with a serious adverse event during randomized exposure | 17/66 (25.8%) | 6/58 (10.3%) |
| Participants with an adverse event leading to drug discontinuation | 8/66 (12.1%) | 3/58 (5.2%) |
| Participants who reached the target of 12 breaths four times daily | 39% | 62% |

The descriptive differences in mean walking change were +0.67 m in the crossover and +1.83 m in the parallel design. Early termination and missing walks precluded the planned efficacy analysis. The registry reports zero analyzed for the St George’s Respiratory Questionnaire. Median time on treatment was 82.5 days on drug and 84 days on placebo. Five deaths occurred in the randomized phase among participants assigned to active drug and one after active drug in the run-in. Investigators attributed none of the six to the study drug. The monitoring committee cited serious events and hospitalizations, with a possible mortality signal. [PERFECT, Tables 2–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/) · [Registry outcome and safety reports](https://clinicaltrials.gov/study/NCT03496623?tab=results)

The +15.4 percentage-point difference in participants with serious events compares partially overlapping exposure groups. The registry provides first-period exposure counts but does not give the corresponding first-period counts of people with a serious event by arm. Even for the 48 people who received both treatments, the published totals allow the drug-minus-placebo difference to range from −12.5 to +35.4 points. These are logical bounds under the reported margins. Estimating a randomized effect accounting for treatment order, period and missing exposure requires more data. [Registry](https://clinicaltrials.gov/study/NCT03496623?tab=results) · [Enumeration](score.py)

## Can the published thresholds identify responders?

The post hoc definition combined a ≥15% increase in six-minute walking distance with a ≥20% decrease in NT-proBNP, a marker of cardiac strain, at week 6 or 12. Seven of 66 met it during active treatment. The original report counts two of 58 on placebo and the later analysis counts five of 58, including one who also responded during active treatment. Those counts give descriptive differences of +7.2 and +2.0 percentage points respectively. Under the later report, the possible within-person difference among the 48 exposed to both ranges from −8.3 to +12.5 points. [Original trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/) · [Post hoc analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446833/)

| Proposed selection criterion | What the published data show |
|---|---|
| FEV₁ above 40% predicted and mPAP above 40 mmHg identify potential responders | Six of seven listed active-treatment responders meet both. The seventh had FEV₁ of 39% predicted and mPAP of 62 mmHg. Including equality at 40 makes no difference to these seven. |
| Gas-transfer capacity (DLCO) above 25% predicted identifies lower risk | The trial text says all six who died had DLCO ≤25%. Table 5 lists 23%, 19%, 26%, 14%, 14% and 27%. Four of six meet the stated threshold. |
| Combining all three criteria identifies a group with tolerable harms | One participant who died had FEV₁ of 44%, mPAP of 46 mmHg and DLCO of 27%. The table alone cannot estimate this group’s absolute mortality risk or attribute the death to treatment. |

The papers do not give the number of **all** treated and placebo participants meeting the joint rule with their outcomes. Using only the 66 active exposures and seven listed responder rows, the fraction of rule-positive people responding could be anywhere from 6/65 (9.2%) to 6/6 (100%). A plotted caption in PERFECT Supplement S5 names FEV₁, while the horizontal axis shows RV/TLC, a lung-volume ratio. The gas-transfer plot in S8 has four separately visible death positions and five potential-responder positions. Without individual identifiers, coincident points, omitted data and differences in measurement cannot be resolved. [Post hoc Table 1 and figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446833/) · [PERFECT original and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/) · [Figure extraction](figure_checks.json)

The later paper separately counted eight deaths 1–91 days after drug withdrawal at closure of the open-label extension. Three of those people were already among the seven responders. Adding the other five raises the number labeled potential responders to 12. A death after an uncontrolled withdrawal cannot establish previous functional benefit. A decision-changing analysis would need linked arm, period, baseline FEV₁, mPAP and DLCO, treatment exposure, walking or symptomatic benefit, serious events, and disposition for all randomized participants. The rule and outcomes would then need independent prospective validation before guiding selection. [Post hoc study, Tables 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446833/)

## Did the earlier studies predict the COPD result?

The uncontrolled COPD pilot followed nine former smokers for 16 weeks. Six walked farther, four gained at least 30 m, and individual changes ranged from −114 to +111 m. The median person gained 19 m. Subtracting the two visit medians (270 minus 204 m) would give 66 m. All nine lost FEV₁ in litres, with a median decline of 0.18 L. Seven stayed in functional class III, one improved to II and one worsened to IV. The authors found no significant change in respiratory quality of life. Reconstructing the nine linked trajectories from the paper’s JPEG and PDF agreed within one metre, including agreement on all four gains of at least 30 m. [Pilot, Figure 1 and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5448530/) · [Reconstructed walking pairs](pilot.csv)

We held out whole people in three baseline-ranked folds of two, three and four. Participants with the same baseline distance stayed in the same fold. Each training fold set its own median baseline walk and scaled its own outcome. Both ParticleGAN settings had greater mean and median absolute error than predicting zero change. A straight-line model gave the lowest squared probability error (Brier score) for gaining at least 30 m. The sample is too small to tune an individual treatment rule. [Protocol](PROTOCOL.md) · [Participant-held-out scores](results.json)

| Held-out method | MAE of predicted mean (m) | MAE of predicted median (m) | Brier score for ≥30 m |
|---|---:|---:|---:|
| Zero change | 56.44 | 56.44 | 0.4444 |
| All training changes | 59.77 | 59.11 | 0.3737 |
| Training changes grouped by baseline walk | 62.65 | 58.94 | 0.3951 |
| Linear regression with training residuals | 58.07 | 59.30 | 0.3706 |
| ParticleGAN primary | 62.33 | 61.98 | 0.4450 |
| ParticleGAN challenger | 62.05 | 61.96 | 0.4491 |

At 750, 1,500 and 3,000 updates, mean absolute error for the primary forecast was 61.68, 60.40 and 62.33 m. The challenger reached 61.12, 60.13 and 62.05 m. None beat zero change at any recorded update. [Checkpoint scores](results.json)

With all nine in training, the primary model predicted mean gains of 39.44 m at or below a 204 m baseline walk and 14.70 m above it. The baseline range and median among the 38 evaluable COPD crossover drug exposures permit 1 to 19 people in the lower group. That gives a forecast of +15.35 to +27.07 m against the observed −4.47 m. The model missed by at least 19.82 m. Zero change missed by 4.47 m. The primary model was closer for the three evaluable parallel drug participants (+22.95 m forecast, +20.33 m observed), whose individual changes ranged from −90 to +143 m. The pilot measured change on treatment over 16 weeks and had no placebo group. [Frozen forecasts](forecasts.json) · [External scores](results.json) · [PERFECT, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154754/)

INCREASE studied pulmonary hypertension associated with **interstitial lung disease**. At 16 weeks, the placebo-adjusted walking gain was 31.12 m (95% CI 16.85–45.39), and clinical worsening occurred in 37/163 versus 54/163. Among participants with combined fibrosis and emphysema, a subsequent exploratory analysis found more than one progression event in 12/42 versus 17/40 (p=0.187). PERFECT excluded this phenotype. The US inhaled-solution label includes pulmonary arterial hypertension and PH-ILD, and identifies bronchospasm risk in COPD. [INCREASE randomized trial](https://doi.org/10.1056/NEJMoa2008470) · [Combined fibrosis and emphysema subgroup](https://pmc.ncbi.nlm.nih.gov/articles/PMC8787243/) · [US prescribing information](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=cbc31ab1-a80f-4b50-a3b1-39910b0fb609)

In INCREASE, 38/163 on drug and 42/163 on placebo experienced a serious event. The primary binary model trained on these counts forecast **22.31% in both arms** in COPD. Its average Brier score across COPD exposures (0.1525) was lower than reusing the ILD arm rates (0.1566) or the pooled ILD rate (0.1547). The model still missed the observed between-treatment difference in COPD. A closer average risk across exposures offers no basis for selecting a treatment. [INCREASE safety registry](https://clinicaltrials.gov/study/NCT02630316?tab=results) · [Frozen safety risks](forecasts.json) · [Scoring](results.json)

## Reproduce the forecasts and table checks

All 20 fits use the PyPI ParticleGAN 0.16.2 wheel (latest when run), the shared ALZ Unified v17 implementation and its primary and challenger settings. Each fit runs 3,000 CPU updates with seed 22 or 251. Archives contain readouts at 750, 1,500 and 3,000 updates and final generator, critic and prior states. The target trial and its overall result were public before this retrospective exercise. We recorded what was already known, then froze the full-source numerical forecasts before extracting the target tables. Correcting the training fold identifiers for tied baselines changed only the four full-fit input hashes. [Pre-analysis plan](PROTOCOL.md) · [Forecast freeze](https://github.com/difflabai/copd-perturb-gan/commit/e126037) · [Training specification](../replication_priorities/inputs/formulation.json) · [Matching ALZ specification](https://github.com/difflabai/alz-perturb-gan/blob/fe40dd31f61dfdcf27aabc14f47067c4d8622959/research/replication_priorities/inputs/formulation.json) · [Release verification](../replication_priorities/risk_readout/train.py)

From the repository root, in a Python 3.11 environment, run the following. Source checks download versioned article assets and the two trial-registry results. Replaying the saved model states checks the individual draws for both conditions in all 20 fits. The optional training loop fully refits every model and compares the weights and readouts to its archive.

```bash
python -m pip install -r research/replication_priorities/risk_readout/requirements.txt
python -m pip install pillow pymupdf scipy matplotlib
study=research/treprostinil_selection
python "$study/pilot.py"
python "$study/plotsource.py"
python "$study/clinical.py"
python "$study/replay.py"
python "$study/forecast.py"
python "$study/score.py"
python "$study/figure.py"

for variant in primary challenger; do
  for seed in 22 251; do
    python "$study/safety_fit.py" "$variant" "$seed"
    for fold in -1 0 1 2; do
      python "$study/walk_fit.py" "$fold" "$variant" "$seed"
    done
  done
done
```

Fold −1 uses all nine pilot participants. Independent seeds and model draws do not add participants. [Fit archives](weights/) · [Clinical outcomes checked against the original tables and registries](clinical.json)
