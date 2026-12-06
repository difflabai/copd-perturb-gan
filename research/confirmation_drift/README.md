# Do beta-blockers prevent attacks when prescribed specifically for COPD?

Randomized trials provide no clear evidence for starting a beta-blocker solely to prevent COPD exacerbations. BLOCK COPD also found more exacerbations requiring hospitalization with metoprolol. Both BLOCK COPD and BICS excluded people with an established guideline indication for a beta-blocker. Their results cannot resolve the separate decision to treat a cardiac condition.

BLOCK COPD randomized 532 high-risk patients to extended-release metoprolol or placebo. Recurrent exacerbations occurred at 1.40 versus 1.33 per person-year (rate ratio 1.05, 95% CI 0.85 to 1.28). The primary time-to-first-exacerbation hazard ratio was 1.05 (0.84 to 1.32). For the first exacerbation requiring hospitalization the hazard ratio was 1.91 (1.29 to 2.83). Recruitment stopped early for futility and safety concerns. [BLOCK COPD](https://doi.org/10.1056/NEJMoa1908142)

BICS randomized 515 people with recurrent treated exacerbations. Participants averaged 45 pack-years and FEV₁ of 50% predicted. Bisoprolol was titrated up to 5 mg daily. Among 514 analyzed, participants experienced 526 versus 513 treated exacerbations, or 2.03 versus 2.01 per year. The adjusted rate ratio was 0.97 (95% CI 0.84 to 1.13). At the trial’s reference rate of 2.01 events per year, this interval corresponds to approximately 32 fewer to 26 more exacerbations per 100 person-years, holding the reference rate fixed. The trial recruited below target and the interval includes its planned 15% reduction. For hospital-treated exacerbations the rate ratio was 1.00 (0.67 to 1.50). Serious adverse events affected 37/255 versus 36/251 treated participants. The drug and baseline disease severity differed between the two trials, including long-term oxygen use of about 40% in BLOCK COPD and 5% in BICS. [BICS trial](https://doi.org/10.1001/jama.2024.8771) · [BICS design target and smoking exposure](https://www.ncbi.nlm.nih.gov/books/NBK614816/) · [Hospital-treated events](https://www.ncbi.nlm.nih.gov/books/NBK614823/)

PACE tested bisoprolol against placebo for two years in 280 people with COPD. A hierarchical endpoint prioritized cardiorespiratory health outcomes. There were 3,041 bisoprolol wins, 3,240 placebo wins and 482 ties in 6,763 comparisons, with a win ratio of 0.95 (95% CI 0.72 to 1.25). These comparisons reuse participants. They add independent evidence on this clinical decision using a different outcome, which we kept outside the exacerbation-rate forecast. [PACE trial](https://pubmed.ncbi.nlm.nih.gov/41579873/)

## Can the effect in a second trial be forecast?

Eight drug programs in the other two diseases supplied the training data. Four programs in this disease and the primary clinical comparison were held out. Each trial pair contributed one observed difference in treatment effect, scaled by the uncertainty of the two estimates. The model learned a single distribution of those differences, with one common condition. It had no patient features, dose or regimen inputs. The reference forecast carries forward the index trial effect and adds independent sampling uncertainty. This benchmark assumes approximate normality and independence of the estimates within a pair. Selective trial reporting, different patient populations and endpoint definitions limit transportability. The target trial’s reported precision is used retrospectively.

The table scores the entire predictive distribution with the continuous ranked probability score (CRPS). Lower scores and lower absolute median errors are better. Both are expressed in units of the combined standard error. No model was chosen using the target disease. The primary ParticleGAN failed the prespecified promotion rule on both the four-program average and the named clinical comparison. Four historical comparisons are too few to establish a general ranking. [Prespecified methods](PROTOCOL.md) · [Scores by trial, 80% intervals and coverage](scores.csv) · [Promotion decision](decision.csv)

| Forecast | Mean CRPS, four programs | CRPS, BICS | Absolute median error, BICS |
| --- | ---: | ---: | ---: |
| Unchanged effect | 0.339 | 0.380 | 0.615 |
| Empirical distribution | 0.431 | 0.598 | 1.046 |
| Predictive Student t | 0.410 | 0.491 | 0.766 |
| ParticleGAN primary | 0.418 | 0.590 | 1.022 |
| ParticleGAN challenger | 0.410 | 0.563 | 0.970 |

For BICS, the primary model predicted an exacerbation rate ratio of 1.11 (central 80% interval 0.86 to 1.23). The observed adjusted ratio was 0.97. Carrying forward the metoprolol trial estimate of 1.05 gave a smaller error.

## Reproduce the comparison

From the repository root, use the treatment study environment. To refit, run `python research/confirmation_drift/train.py fit VARIANT SEED` for each of `primary` and `challenger` and both seeds (22 and 251). Then run the two commands below. The repository-wide replay checks both against the recorded outputs.

```sh
python research/confirmation_drift/train.py freeze
python research/confirmation_drift/score.py
```

The installed ParticleGAN sources, original ALZ Unified v17 formulation and saved weights can be checked with `python research/verify_formulation.py --check-pypi`. Development data and held-out effect estimates are available as trial-level rows. [Development pairs](development.csv) · [Historical panel sources and file hashes](panel_sources.json) · [Clinical trial inputs and citations](clinical_trials.csv)
