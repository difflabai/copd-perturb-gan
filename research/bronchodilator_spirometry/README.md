# When a low airflow ratio changes after albuterol

**Keep the post-bronchodilator measurement before calling airflow obstruction persistent.** Of 111 smoking-exposed adults with a low baseline ratio and high-quality paired tests in NHANES 2011–2012, 45 reached 0.70 after albuterol and 66 remained below it. In 12 of the 45 crossings, the post-treatment forced expiratory volume in one second (FEV₁) would still have been too small to cross 0.70 had forced vital capacity (FVC) stayed at its original value. Six of those 12 had no FEV₁ increase. A change of ratio alone is poor evidence that a person's breathing improved. [Paired participant measurements](paired_observations.csv) · [CDC examination protocol](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SPX_G.htm)

## Which measurements change the interpretation?

NHANES examined people before and after two puffs of albuterol, allowing at least ten minutes before repeat testing. We included adults aged 40–79 who reported at least 100 lifetime cigarettes, a pre-treatment FEV₁/FVC below 0.70 and grade A or B for both measurements at both tests. The 111 had 58 current and 53 former smokers. Fifteen reported ever having asthma. Participants were selected by smoking history and spirometry. Established COPD diagnosis, chronic respiratory symptoms and a minimum pack-year exposure were not entry requirements. These are unweighted sample counts. [Sampling and eligibility](PROTOCOL.md) · [Measured outcomes by smoking and asthma history](measured_outcomes.csv)

| Baseline FEV₁/FVC | Paired participants | Reached 0.70 after albuterol | Still below 0.70 despite a large FEV₁ or FVC gain |
| --- | ---: | ---: | ---: |
| Below 0.60 | 22 | 0 | 10 |
| 0.60 to below 0.65 | 21 | 3 | 4 |
| 0.65 to below 0.70 | 68 | 42 | 2 |

A large acute gain here means an increase of at least 200 mL **and** at least 12% in the same measure. Of 45 crossings, 41 had no such gain in either measure. Of 66 people whose ratio remained below 0.70, 14 met the FEV₁ criterion and two others met the FVC criterion alone. Counting grade C post-tests as a sensitivity gave 46 crossings in 115 people. The protocol did not collect a randomized placebo measurement, a corresponding change in breathlessness, or the long-term outcome of prescribing a maintenance inhaler to these individuals. [Thresholds and sensitivity analyses](measured_outcomes.csv)

![Held participants’ pre- and post-albuterol ratios and change in both lung volumes for those who crossed.](paired_volumes.png)

## Why the denominator matters

We checked the individual maneuver records after seeing how often the ratio crossed without a large volume gain. For the 12 crossings that required a smaller FVC, the median FEV₁ change was **+20 mL** and the median FVC change was **−217 mL**. Ten lost at least 150 mL of recorded FVC. The summary forced expiratory time was at least one second shorter for 11, and the median duration across accepted raw traces shortened by at least one second for seven. The median change in volume at six seconds was −103 mL. All 12 had at least one accepted plateau before and after treatment. CDC's summary values can come from different acceptable blows. Neither the order of blows nor treatment was randomized. A shorter recorded test may contribute, while a causal explanation requires more than these paired observations. [Maneuver checks](maneuver_groups.csv) · [CDC raw curve dictionary](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SPXRAW_G.htm)

We then froze this measurement check and repeated it in the two earlier waves. A smaller FVC was necessary for **17 of 49** crossings in 2007–2008 and **8 of 44** in 2009–2010. Across all three waves, that makes **37 of 138** crossings among 422 paired participants. Twelve of the 37 had no increase in FEV₁, and all 37 had an accepted plateau on both tests. These are different people from the reserved wave. They contributed to the original model training, so this comparison specifically replicates the measurement finding. [Replication plan](MANEUVERS.md) · [Counts and duration changes in all three waves](maneuver_replication.csv)

## Did ParticleGAN improve the order of confirmatory testing?

We fitted the joint distribution of starting ratio, FVC, age, smoking status and both volume changes in 311 paired participants from 2007–2010. We froze predictions for all 272 baseline-eligible participants in 2011–2012 before opening their post-test volumes. For each person, the model applied generated changes in FEV₁ and FVC to their own starting volumes. The simple volume-gap rule prioritizes people who need the smallest extra FEV₁ to reach a ratio of 0.70 at their original FVC. [Frozen code, predictions and weights](https://github.com/difflabai/copd-perturb-gan/commit/14b2165) · [Study plan](PROTOCOL.md)

| Rule | Reversals found in the first 37 of 111 verified tests | Brier error (lower is better) |
| --- | ---: | ---: |
| Smallest baseline volume gap | 30 | — |
| Highest baseline ratio | 29 | — |
| Measured development changes applied to each baseline | 29.5 | 0.145 |
| Ridge regression with paired residuals | 28 | 0.151 |
| Logistic regression | 28 | 0.154 |
| ParticleGAN, frozen primary | 26.5 | 0.158 |
| Development event rate | 15 | 0.252 |

Fractional counts share tied places equally. The primary model found 3.5 fewer crossings than the volume-gap rule and missed 18.5 of the 45. Its Brier score was worse than directly using the observed paired development changes by 0.013 (approximate 95% interval for the GAN advantage −0.030 to +0.004). At 750 and 1,500 updates ParticleGAN reached 30, tying the gap rule. The 3,000-update primary was chosen before scoring. The mask-stratified PSU bootstrap conditions on the fitted models. The best simple rule still missed 15 crossings in the first 37 places. These data can inform testing order; a forecast cannot confirm persistent obstruction. [All model scores and budgets](model_scores.csv) · [Grade C sensitivity](quality_sensitivity.csv)

## Who lacked a usable second test?

Of 272 eligible at baseline, 161 had no A/B paired result. This included **78 recorded safety exclusions**, 79 exams not done (49 refusals) and four completed exams below the A/B threshold. The group without A/B verification was older on average (62.3 versus 60.4 years) and had a lower mean baseline ratio (0.619 versus 0.641). A nominal 90-place model list based on spirometry and demographics alone would include 22 known safety exclusions. The CDC used a separate physician screen and consent before albuterol. [Test availability](availability.csv) · [Exam statuses](test_status.csv) · [CDC safety and eligibility](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SPX_G.htm)

After removing all recorded safety exclusions, 194 people remained. Of 64 early places, ParticleGAN reached 31 known crossings, with 22 unverified places. The volume-gap rule also reached 31, with 21 unverified places. Depending on the missing results, the model could find four fewer to five more than the gap rule. This sensitivity neither assumes everyone else was medically eligible nor applies complete-case accuracy to missing participants. [Decisions after recorded exclusions](without_recorded_safety_exclusions.csv) · [Full-candidate diagnostic calculation](all_candidates.csv)

## What does this change about maintenance treatment?

* **A preserved post-test ratio calls for clinical follow-up when symptoms or exposure warrant it.** In SPIROMICS, 175 people whose low baseline ratio normalized had an adjusted hazard of developing post-bronchodilator obstruction 6.2 times that of 603 people with a preserved ratio on both tests (95% CI 4.6–8.3). This is longitudinal risk in a separate cohort. GOLD recommends post-bronchodilator spirometry to confirm obstruction and repeat measurement when results are near the threshold. [SPIROMICS study](https://pubmed.ncbi.nlm.nih.gov/35549640/) · [GOLD Science Committee](https://doi.org/10.1183/13993003.01603-2024)
* **A crossing alone does not establish an indication for dual maintenance bronchodilators.** RETHINC enrolled symptomatic people with at least 10 pack-years, a post-treatment ratio ≥0.70 and FVC ≥70% predicted. After 12 weeks on indacaterol/glycopyrrolate 27.5/15.6 µg twice daily or placebo, 128/227 versus 144/244 improved at least four points on the St George's Respiratory Questionnaire without treatment failure. The difference was −2.6 percentage points (95% CI −11.6 to +6.3). NHANES did not establish that every crosser met those criteria. [RETHINC randomized trial](https://doi.org/10.1056/NEJMoa2204752)
* **A small acute FEV₁ change in established COPD is a poor reason to withhold maintenance therapy.** UPLIFT compared daily tiotropium 18 µg with placebo over four years. Its baseline test used ipratropium and albuterol. Among people below the acute FEV₁ response criterion, exacerbations averaged 0.76 versus 0.87 per patient-year (rate ratio 0.87, 95% CI 0.79–0.95). Among responders the rates were 0.69 versus 0.82 (rate ratio 0.85, 0.78–0.92). A randomized reduction in exacerbations addresses a different decision than a one-visit change in spirometry. [UPLIFT subgroup analysis, Table 5](https://doi.org/10.1186/1465-9921-12-6)

## Reproduce

The training script checks the current PyPI wheel and the ALZ Unified v17 formulation. This study used ParticleGAN 0.16.2, two settings, two seeds and 3,000 updates per fit. Both settings yielded identical arrays at matching seeds. All four archives reproduced after a fresh CDC download and refit, including every checkpoint and weight. Reloading the generators reproduced the original individual forecasts. With new noise, the mean absolute probability shift was 0.016 and one of the 90 early places changed. [Shared formulation](../replication_priorities/inputs/formulation.json) · [Fresh-draw results](fresh_draws.csv) · [CDC source hashes](sources.sha256)

From this directory, with Python 3.11 and the [study dependencies](requirements.txt), run:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
spiro_cache=/tmp/copd-bronchodilator-spirometry
python -B fit_spiro.py "$spiro_cache" --jobs 4
python -B forecast.py "$spiro_cache"
python -B score.py "$spiro_cache"
python -B maneuvers.py "$spiro_cache"
python -B replay.py "$spiro_cache"
python -B figure.py
```
