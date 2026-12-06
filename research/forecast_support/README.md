# How well does RSV vaccination prevent hospital admissions relevant to older adults with COPD?

In an English hospital study, the estimated effectiveness of bivalent RSVpreF vaccine against an RSV-related admission for an exacerbation of **chronic lung disease** was **77.4% (95% CI 42.4–92.8%)**. A separate randomized Danish trial in adults aged at least 60 recorded 3 versus 18 RSV-related respiratory admissions. The studies do not isolate a smoking-related COPD effect.

## Which hospital admissions were prevented?

England’s HARISS test-negative study examined 1,006 hospital admissions in vaccine-eligible adults aged 75–79. The adjusted estimate of bivalent RSVpreF vaccine effectiveness against admission with any RSV-associated acute respiratory infection was 82.3% (95% CI 70.6–90.0%). The chronic-lung-disease result concerns admissions for exacerbations associated with RSV. An estimate specific to COPD, smoking exposure, cessation, baseline obstruction or all-cause COPD exacerbations would require those data. [HARISS primary study](https://pubmed.ncbi.nlm.nih.gov/41167207/)

Separate test-negative analyses from the same 2024–25 season produced adjusted effectiveness estimates of **81% (60–91%) in Scotland, 82% (42–94%) in Wales and 77% (30–95%) in Northern Ireland**. The Scottish sample included adults aged 74–79 and the other two enrolled adults aged 75–79. Each analysis adjusts for specimen week. Hospital testing, eligibility and confounding can affect these estimates. The English series and pooled estimate from the four-nation study are excluded from scoring because the English cohorts could overlap. [Four-nation study, Table 1 and Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13147808/)

In the first Danish winter, 3/65,642 adults assigned a single dose of RSVpreF vaccine and 18/65,634 assigned no vaccine were admitted with RSV-related respiratory disease. This corresponds to **2.29 fewer admissions per 10,000 assigned** (crude Newcombe 95% CI 0.94–3.91 fewer) in that low-incidence season. Respiratory admissions from any cause occurred in 284 versus 335 people. Serious adverse event incidence was similar. In a separate US postmarketing analysis of adults aged 65 or older, FDA estimated nine excess cases of Guillain–Barré syndrome per million doses in the 42 days after Abrysvo vaccination. The different populations and observation windows preclude estimating an individual benefit–harm balance from these numbers. [DAN-RSV randomized trial](https://pubmed.ncbi.nlm.nih.gov/40888695/) · [Absolute differences](absolute.csv) · [FDA safety study](https://www.fda.gov/vaccines-blood-biologics/safety-availability-biologics/fda-requires-guillain-barre-syndrome-gbs-warning-prescribing-information-rsv-vaccines-abrysvo-and)

The expanded randomized trial included 513,358 adults in two seasons and reported 70.3% effectiveness (95% CI 49.7–83.2%) against RSV-related respiratory hospitalization. Its estimate against respiratory hospitalization from any cause was 7.1% (−0.3–13.9%). This expansion includes the first season and contributes no independent validation row here. The clinical decision supported by these studies concerns prevention of a specific cause of admission. They did not measure repair of smoking-related lung damage. [Expanded DAN-RSV trial](https://pubmed.ncbi.nlm.nih.gov/42666095/)

## Why the model withheld a forecast

The English signal was 6.29 standard errors from zero. The strongest training anchor was 3.05. The program therefore returned no prediction. Its unrestricted output was an odds ratio of 0.689, equivalent to 31% effectiveness. The three other national estimates were 77–82%. Carrying the English estimate of 82.3% forward as an explicit fallback produced smaller errors. Test-negative odds ratios here describe observational vaccine effectiveness. The randomized Danish incidence estimates remain a separate source of evidence.

## How often did the range check return a forecast?

The check accepted 4 of five historical programs in this repository. The table shows mean absolute error in units of the earlier estimate’s standard error. Every method is scored on the same accepted cases in the middle column. The last column uses the earlier measured estimate wherever the method abstained. Each program contributes once. A blank in the returned-prediction column means abstention. [Coverage and errors](coverage.csv) · [New clinical estimates in original units](clinical.csv)

| Method | All five | Accepted programs only | All five with fallback |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 1.15 | 0.75 | 0.72 |
| ParticleGAN challenger | 1.15 | 0.75 | 0.72 |
| Earlier estimate | 0.62 | 0.62 | 0.62 |
| Half the earlier effect | 1.24 | 0.97 | 0.89 |
| No effect | 2.18 | 1.69 | 1.47 |
| Linear regression | 1.21 | 0.76 | 0.73 |
| Kernel on observed programs | 1.08 | 0.83 | 0.78 |

The four checkpoints use ParticleGAN 0.16.2 and the ALZ Unified v17 training code. Eight drug programs from the other two diseases supplied the original training data. This analysis reuses their weights and evaluates the two seeds per setting on a new program. The primary and challenger gave the same predictions. This check is retrospective, and the range rule was motivated by a known error. Synthetic draws add no clinical observations. [Protocol](PROTOCOL.md) · [Source estimate](anchor.csv) · [Validation estimates](outcomes.csv) · [Original training and checkpoints](../vitamin_d_transfer/README.md)

## Reproduce the analysis

Run these commands from the repository root in the participant-model environment. The first replay verifies the original checkpoint receipts and reads only earlier estimates and development data to produce the forecasts.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B research/forecast_support/forecast.py
python -B research/forecast_support/score.py
python -B research/forecast_support/absolute.py
python -B research/verify_formulation.py --check-pypi
```
