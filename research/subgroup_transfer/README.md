# Eosinophil-guided oral steroid use during COPD exacerbations

Two randomized UK studies asked whether measuring blood eosinophils at an exacerbation could spare oral steroids. In STARR2 primary care, **14 of 73 exacerbations failed treatment by day 30 under the guided strategy, compared with 23 of 71 under routine prednisolone**. Both groups received antibiotics. The guided strategy reduced initial prednisolone prescribing by 33%. The trial reported a risk ratio of 0.60 (95% CI 0.33–1.04), meeting its noninferiority margin of 1.105. The interval includes 1. [STARR2 randomized trial](https://doi.org/10.1016/S2213-2600(23)00298-9)

| Eosinophils at exacerbation | Earlier guided | Earlier routine | STARR2 guided | STARR2 routine | STARR2 difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low | 1/42 | 6/39 | 4/24 | 11/26 | −25.6 points |
| High | 3/44 | 4/41 | Both strategies gave prednisolone | 22/94 pooled | Unavailable |

The numerator is an exacerbation followed by retreatment, hospital admission or death within 30 days. In the low group, guided treatment used placebo and routine treatment used prednisolone. The STARR2 low-group estimate was imprecise (reported RR 0.47, 95% CI 0.18–0.99). Both high groups received prednisolone. STARR2 reports 22 failures in the 94 high episodes. The trial reports 48 guided episodes received prednisolone, while subtracting 24 low-placebo episodes from 73 guided episodes gives 49. We retained the published pooled high-group count and used the full randomized strategy totals for the secondary comparison. The earlier study treated exactly 2% as low and STARR2 treated it as high. [Earlier trial, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3400995/) · [STARR2, Figure 2B and subgroup results](https://doi.org/10.1016/S2213-2600(23)00298-9)

The earlier trial recorded 166 exacerbations in 109 people. STARR2 analyzed 144 exacerbations in 93 people with a smoking history of at least 10 pack-years. After a randomization-code error, STARR2 excluded 59 exacerbations and changed its design from superiority to noninferiority before data lock. Small subgroups, recurrent episodes and higher failure rates in the later population limit individual risk estimates. These trials used 14-day courses. For hospitalized patients, CORTICO-COP tested a different rule after an initial systemic steroid dose. [STARR2 methods and flow diagram](https://doi.org/10.1016/S2213-2600(23)00298-9) · [Hospitalized trial](https://pubmed.ncbi.nlm.nih.gov/31122894/)

## Transfer to the later trial

For low-count exacerbations, the earlier trial’s observed rates predicted a 13.0-point reduction in failures versus 25.6 points observed. The primary model predicted a 0.01-point reduction. Its error was also higher than the empirical strategy average in the whole randomized population. Different rates of retreatment across trials limited absolute calibration. [Individual arm forecasts and observed effects](predictions.csv)

| Forecast | Low group contrast error | Low group arm-risk error | Whole strategy contrast error | Whole strategy arm-risk error |
| --- | ---: | ---: | ---: | ---: |
| Source arm rates, pooled over subgroups | 17.79 | 20.91 | 5.37 | 17.21 |
| Source arm rates within subgroup | 12.64 | 20.60 | 5.37 | 17.21 |
| ParticleGAN primary | 25.63 | 26.25 | 13.21 | 22.54 |
| ParticleGAN challenger | 25.64 | 28.02 | 13.22 | 24.32 |
| Zero treatment effect (diagnostic) | 25.64 | 20.85 | 13.22 | 17.35 |

Errors are absolute and expressed in percentage points. Each arm contributes equally to the arm-risk error. The low group is contained in the whole study. Each column was scored separately. The zero-effect diagnostic was added after inspecting the forecasts. This retrospective comparison contains one development trial and one evaluation trial. Model draws and seeds add no patients. [Study design and amendments](PROTOCOL.md) · [Development counts](development.csv) · [External observations](evaluation.csv) · [Calculated errors](errors.csv)

## Reproduction

The four saved models use ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, two fixed seeds per variant and 3,000 updates per fit. From the repository root, install the research dependencies and replay the comparisons.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

For this study alone, run `python -B research/subgroup_transfer/score.py`. To refit a checkpoint, run `python -B research/subgroup_transfer/model.py fit primary 22`, using `primary` or `challenger` and seed `22` or `251`. Each saved model records the training counts’ checksum, the formulation checksum and the training error after 300, 1,000 and 3,000 updates. [Formulation](../patient_outcomes/formulation.json) · [Saved checkpoints](fits) · [Scoring implementation](score.py)
