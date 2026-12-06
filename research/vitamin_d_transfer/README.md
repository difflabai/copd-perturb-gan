# Does vitamin D prevent COPD exacerbations in people with low vitamin D?

In PRECOVID, vitamin D increased the measured blood level to **112 versus 42 nmol/L**, while the adjusted exacerbation rate ratio was **0.90 (95% CI 0.67–1.21)**. The 31 participants starting at 15–25 nmol/L had an estimated ratio of 0.91 (0.43–1.93). That subgroup leaves room for both substantial benefit and harm.

## Where the deficiency signal came from

An individual-participant analysis of three randomized trials (469 participants) reported an adjusted moderate/severe exacerbation rate ratio of 0.94 (0.78–1.13) overall. For baseline 25-hydroxyvitamin D below 25 nmol/L, it was 0.55 (0.36–0.84), versus 1.04 (0.85–1.27) at higher levels, interaction P=0.015. We treat that analysis as one earlier estimate, without counting its constituent trials again. [Jolliffe et al.](https://doi.org/10.1136/thoraxjnl-2018-212092)

PRECOVID tested 16,800 IU weekly for one year against placebo in Dutch COPD patients with a recent exacerbation and low vitamin D at screening. The 74 active participants had 90 exacerbations and 81 controls had 97, or 1.29 versus 1.36 per person-year. All were current or former smokers, with median smoking exposure around 40 pack-years in both arms. The trial used baseline smoking status as an adjustment variable and cannot identify a cessation-specific response. The rise in 25-hydroxyvitamin D after treatment established biological exposure. Recruitment fell short of the planned 240 participants, and the report provides limited information about treatment-related harms. Time to first hospitalization, lung function and physical performance did not establish a functional treatment benefit. [PRECOVID, Tables 1–5](https://pubmed.ncbi.nlm.nih.gov/35383823/)

For the 31 participants in the prespecified low-baseline subgroup, the raw rates were 1.60 versus 1.29 per person-year (23 versus 18 episodes). The adjusted comparison was 0.91 (0.43–1.93), with the opposite point-estimate direction to the raw rates. Comparison against the earlier 0.55 gives a ratio of rate ratios of 1.65 (approximate 95% CI 0.70–3.92). The later trial neither confirmed the large reduction nor excluded it, and its screening threshold excluded concentrations below 15 nmol/L. The studies cannot answer whether withholding clinically indicated deficiency treatment is appropriate. [Observed and adjusted rate differences](absolute_rates.csv) · [Cross-study uncertainty](compatibility.csv)

## Does PRECOVID’s unadjusted subgroup pattern reproduce the earlier signal?

Subtracting the 31-person subgroup from the parent totals leaves **67 versus 79 attacks** among the other 124 people. Subtracting subgroup person-time, inferred from the reported counts and two-decimal incidence rates, gives approximately 1.21 versus 1.38 attacks per person-year, crude IRR 0.88. The corresponding crude IRR within the low-baseline subgroup was 1.24. Allowing for rounding places the complementary estimate between 0.869 and 0.888. That interval reflects rounding only. The published adjusted low-subgroup estimate of 0.91 has substantial sampling uncertainty. An adjusted interaction test for these two disjoint groups would require participant-level recurrence and covariate data. [Exploratory reconstruction](clinical_contrast.csv) · [PRECOVID, Table 2](https://pubmed.ncbi.nlm.nih.gov/35383823/)

## Where a clinical decision is better supported

Lung VITAL compared 2,000 IU daily with placebo for five years. Among 1,977 people with COPD by diagnosis or symptoms, yearly questionnaire ascertainment yielded 0.27 versus 0.25 exacerbations per year (rate ratio 1.10, 95% CI 0.93–1.29). Its lower event rate and broader eligibility limit its relevance to patients with very low vitamin D and frequent attacks. The interval excludes a 10% reduction in that community cohort. [Lung VITAL](https://pubmed.ncbi.nlm.nih.gov/39922497/)

For a separate decision in symptomatic patients with recurrent exacerbations on inhaled therapy and eosinophils of at least 300/µL, the BOREAS and NOTUS trials reported roughly 32 and 44 fewer moderate or severe exacerbations per 100 patient-years with add-on dupilumab. These trials identify an actionable population for exacerbation prevention. Neither tested vitamin D or compared the treatments head-to-head. [BOREAS](https://doi.org/10.1056/NEJMoa2303951) · [NOTUS](https://doi.org/10.1056/NEJMoa2401304)

## Could the model predict the independent trial?

The model forecast 0.88 overall and 0.75 in the low-baseline subgroup. A linear model was closer on the overall independent trial, and carrying forward the earlier estimate performed better across the four held-out respiratory drug programs. Neither ParticleGAN setting passed the comparison against all five simple forecasts. A ratio below one favors vitamin D. The last column is mean absolute error in units of each earlier trial’s standard error. [Forecasts](https://github.com/difflabai/copd-perturb-gan/commit/85528c503e95463c3d8eb7f6f6dc3fd087755bbb) · [Holdout outcomes](holdout.csv) · [Protocol](PROTOCOL.md)

| Forecast | Predicted supplement ratio | Error in log ratio | Error across four held-out drug programs |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 0.880 | 0.023 | 1.383 |
| ParticleGAN challenger | 0.880 | 0.023 | 1.383 |
| No effect | 1.000 | 0.105 | 2.444 |
| Earlier estimate | 0.940 | 0.043 | 0.656 |
| Half the earlier log effect | 0.970 | 0.074 | 1.359 |
| Linear regression | 0.889 | 0.012 | 1.474 |
| Kernel on measured programs | 0.927 | 0.029 | 1.272 |

Each model trained on eight drug programs from the other two diseases. A drug with multiple confirmation trials contributed one precision-weighted summary. No program from this disease entered training. Both settings used ParticleGAN 0.16.2 with the ALZ Unified v17 training implementation, two seeds, 3,000 updates and 4,096 generated draws per fit. Those draws add no clinical observations. The receipt field `training_patients` counts **eight drug programs** here. Earlier and later labels identify the anchor and validation studies, including some sister trials that ran concurrently. The source trials cover selected drug programs with different clinical endpoints. [Source trial rows](development_trials.csv) · [Independent estimates](vitamin_d_outcomes.csv)

As an illustration of precision, a study resembling the PRECOVID low baseline subgroup analysis would require approximately 23.1 times its information to detect a 20% relative reduction with 80% power at two-sided 0.05. At the same event rate, follow-up and dispersion this corresponds to roughly 720 participants. This scales the published uncertainty and does not account for changes in recruitment or care. [Assumptions and sensitivity to effect size](precision.csv)

## Reproduction

Use the participant-model environment and run the following from the repository root. The first command verifies the development tables against their published commits and the primary clinical estimate against the source article. Forecasting uses only the stored earlier estimates, the eight development programs, and four saved checkpoints.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/vitamin_d_transfer/snapshots.py
python -B research/vitamin_d_transfer/forecast.py
python -B research/vitamin_d_transfer/score.py
python -B research/vitamin_d_transfer/rates.py
python -B research/vitamin_d_transfer/clinical_contrast.py
python -B research/verify_formulation.py --check-pypi
```

For a fresh fit, use `research/vitamin_d_transfer/train.py fit SETTING SEED` with each of `primary` and `challenger` and seeds 22 and 251 in a separate checkout. The repository-wide replay reproduces forecasts and scores with `python -B research/replay_treatment.py`.
