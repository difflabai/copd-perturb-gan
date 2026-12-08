# Can a maintenance-treatment forecast predict benefit after discharge?

In COPD-HELP, 238 patients hospitalized for a COPD exacerbation were randomized to mepolizumab or placebo at discharge. Participants had a blood eosinophil count of at least 300/µL in the preceding year. Over 48 weeks, the adjusted mean numbers of moderate or severe exacerbations were **2.80 on mepolizumab and 3.45 on placebo**, a difference of 0.65 per participant. The adjusted rate ratio was 0.81 (95% CI 0.66–1.00). The primary outcome, time to all-cause readmission or death, had a hazard ratio of 0.96 (0.70–1.32). [COPD-HELP randomized trial](https://doi.org/10.1056/EVIDoa2500012) · [Registered outcomes](https://clinicaltrials.gov/study/NCT04075331?tab=results)

| Forecast from maintenance trials | Predicted exacerbation ratio | Predicted events averted per participant over 48 weeks |
| --- | ---: | ---: |
| Earlier same-drug METREX estimate | 0.820 | 0.284 |
| Empirical model | 0.799 | 0.317 |
| Primary ParticleGAN | 0.799 | 0.317 |
| Equal rates | 1.000 | 0.000 |

We scored the previously frozen **mepolizumab** estimates against a separately randomized patient population. Converting the METREX placebo rate to a 48-week mean assumes constant event intensity. It gives 1.58 events per participant, well below the observed adjusted placebo mean of 3.45 after hospitalization. This accounts for much of the missed absolute benefit. Substituting the observed placebo mean afterwards gives a predicted 0.694 events averted with ParticleGAN. The corresponding earlier-trial estimate is 0.621. That diagnostic uses information unavailable at prediction time. The treatment-ratio errors of the neural and empirical models differ by less than 0.00002. [Frozen effect inputs](../inputs/forecasts.csv) · [Historical comparison rates](../background_risk/historical.csv) · [Calculated errors](replication.csv)

A similar risk ratio can correspond to very different numbers of attacks after discharge. The all-cause readmission count ratio was 0.89 (0.64–1.25), and the severe-exacerbation rate ratio was 0.78 (0.51–1.20). The investigators reported similar adverse-event numbers. For people entering a new post-discharge study, the control-arm burden and readmissions must be measured directly. MISSION tests a different antibody, dupilumab, over 90 days and measures eosinophils during the index exacerbation. Its outcome is still pending. [Clinical estimates and endpoint definitions](outcomes.csv) · [Public MISSION forecast](../prospective/README.md)

Run `python3 research/replication_priorities/setting_evidence/evaluate.py` from the repository root to verify the calculations offline.
