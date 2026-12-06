# MISSION forecast for dupilumab after hospitalization for a COPD exacerbation

The frozen ParticleGAN forecast is a **0.7155 ratio of recurrent moderate or severe exacerbations** on dupilumab versus placebo through day 90. The pooled BOREAS and NOTUS estimate gives **0.6870**. MISSION enrolls people hospitalized for an exacerbation with elevated blood eosinophils during the episode. It tests dupilumab added to usual care over the high-risk period after a serious flare. The source trials followed maintenance-treatment patients for 52 weeks. The duration and timing of the new treatment course could change the relative benefit. [Trial registration](https://clinicaltrials.gov/study/NCT07587658) · [Investigators’ trial design](https://www.ispor.org/heor-resources/presentations-database/presentation-cti/ispor-europe-2026/poster-session-4-4/efficacy-of-dupilumab-in-patients-hospitalized-due-to-chronic-obstructive-pulmonary-disease-exacerbation-phase-4-mission-trial-design)

The number of moderate or severe COPD exacerbations through day 90 is one of two primary outcomes. The other is time to the first all-cause acute-care event or death. The forecasts concern recurrent exacerbations only. Exponentiate the negative frozen treatment estimate to recover the ratio. Carrying a one-year rate ratio across to the ratio of expected 90-day counts assumes comparable observation time in both arms and a similar average relative effect during the first 90 days. The BOREAS-only benchmark is 0.7000, the empirical estimate is 0.7154, and the equal-rates benchmark is 1. [Pooled randomized trial results](https://pubmed.ncbi.nlm.nih.gov/39900091/) · [Frozen model inputs](../manifest.json)

Score the reported randomized active-to-placebo ratio of mean **cumulative** moderate or severe exacerbation counts through day 90. If absent, use the ratio of published arm-level mean cumulative counts per randomized participant for that window, provided the report accounts for incomplete observation. A person-time rate ratio with unequal follow-up, a first-event hazard ratio, a proportion experiencing an attack, or raw totals without denominators cannot score this forecast. Report deaths, time observed in each arm and the all-cause endpoint alongside the estimate. They affect the interpretation of recurrent counts after discharge.

The primary model is closer than every simple comparator only for an observed ratio strictly between approximately **0.71544 and 0.71676**. A published estimate rounded to two decimal places cannot distinguish the neural and empirical models here.

## Scoring after publication

The dated registry extract records recruitment status, outcome, arms, planned enrollment and estimated completion when the predictions were frozen. We checked the registry, public trial materials and publications indexed under the registration. We found no numerical results for this target. The public Git commit records the predictions before scoring. [Registry extract](trial.json) · [All locked forecasts](forecasts.csv)

Use the prespecified outcome, time point, population and effect direction above. Report the estimate, its published interval and level, source date, analysis denominators, missing follow-up, and any material protocol changes. A different estimand or an undefined ratio leaves the forecast unscored. Compare absolute errors in the stated units. The primary prediction must be strictly closer than each simple reference for a point-estimate win. The challenger is exploratory. Check whether that conclusion holds across the published interval and rounding precision. A single prospective comparison is insufficient to establish a clinical treatment rule.

From the repository root, verify the committed forecasts offline. When a matching result appears, use the same command with `--estimate VALUE` and, when available, `--interval LOW HIGH` and `--resolution INCREMENT` (for example, 0.01 for a two-decimal report). Numerical scoring writes to standard output.

```sh
python3 research/replication_priorities/prospective/evaluate.py
```
