# Can prior admissions identify who benefits most from home high-flow oxygen?

Storgaard and colleagues randomized 200 adults in Denmark with COPD and chronic hypoxemic respiratory failure who were already using long-term oxygen. The intervention added heated, humidified high-flow nasal oxygen at home, recommended at 20 L/min for about eight hours daily. The released workbook includes 100 participants per group. Individual smoking history, death and complete person-time are unavailable in the workbook. The post-hoc report says 67 of the 100 assigned high-flow used the device throughout the study. [Parent randomized trial](https://doi.org/10.2147/COPD.S159666) · [Participant workbook](https://doi.org/10.5278/ebe30ad7-292e-4217-9182-9cc4509723e2) · [Post-hoc report](https://doi.org/10.1371/journal.pone.0227221)

| Recorded during study follow-up | High-flow plus usual care | Usual care |
| --- | ---: | ---: |
| People with at least one COPD-related admission | 49/100 | 68/100 |
| Total COPD-related admissions | 87 | 169 |
| Hospital days | 614 | 1,133 |
| Exacerbations | 289 | 444 |

The difference in people with any recorded admission was −19.0 percentage points (95% CI −31.7 to −5.3). The published randomized analysis used fitted annual rates and found 1.08 versus 1.22 admissions per patient-year (p=0.373). A count during observed follow-up depends on how long people were observed and alive. The workbook cannot reproduce that fitted rate from person-time. The primary trial outcome favored high-flow for exacerbations. An independent Japanese randomized trial also found fewer moderate or severe exacerbations in patients with stable hypercapnic COPD on long-term oxygen. Neither comparison establishes which particular patient should receive the device. [Workbook estimates](clinical.csv) · [Danish trial](https://pubmed.ncbi.nlm.nih.gov/29713153/) · [Japanese trial](https://pubmed.ncbi.nlm.nih.gov/35771533/)

The post-hoc report proposed an advantage in patients with two or more exacerbations in the prior year. Baseline exacerbation counts were absent in 45 of 100 controls. Of the eight controls documented as frequent exacerbators, all eight had an admission, compared with 32/68 assigned high-flow. Among participants with zero or one prior exacerbation, the counts were 26/47 and 17/32. Across all 420 possible allocations of the missing control counts by subsequent admission status, the extra absolute reduction in the frequent-exacerbator group ranges from −25.9 to +61.2 percentage points, before sampling uncertainty. This workbook cannot support restricting high-flow to that subgroup. [Missing subgroup analysis](missing_strata.csv) · [Published subgroup comparison](https://doi.org/10.1371/journal.pone.0227221)

## Can baseline risk guide device allocation?

We used only hospital admissions and hospital days in the prior year, with 50 development controls and 100 held-out people across both arms. ParticleGAN and logistic regression selected the same 34 people, including 16 controls. All 16 had a recorded admission. Among all 50 held-out controls the admission proportion was 72%. Mean predicted risk was 97.6% with ParticleGAN and 65.0% with logistic regression. Assigning devices to the priority group yielded an exploratory estimate of 8.4 fewer people with any admission per 100 than random allocation at the same capacity (conservative 95% interval from 13.6 more to 24.8 fewer people with an admission). That interval allows harm. [Allocation analysis](allocation.csv) · [Counts by risk group and arm](priority_groups.csv)

| Probability model | Brier score | Log loss | Shortfalls among prioritized reference patients |
| --- | ---: | ---: | ---: |
| Training prevalence | 0.208 | 0.608 | 8/15 |
| Training-patient kernel | 0.156 | 0.458 | 16/16 |
| Logistic regression | 0.143 | 0.426 | 16/16 |
| ParticleGAN (primary) | 0.265 | 1.018 | 16/16 |


Lower Brier score and log loss indicate better probability estimates. The frozen rule required lower losses than all three comparators with paired 95% intervals excluding zero and at least as many captured shortfalls as logistic regression. ParticleGAN did not meet the rule. The clinical score and capacity have only been evaluated retrospectively. [Full scores](scores.csv) · [Paired intervals](paired_errors.csv) · [Selection result](selection.csv)

## Reproduction

All fits use the ALZ Unified v17 participant trainer, ParticleGAN 0.16.2, 64 particles, 3,000 updates, two seeds and 4,096 draws per fit. Development data determine standardization and fitting. The model reads development features and outcomes plus a separate validation table containing only keys, partition and baseline inputs. The validation outcomes and assigned arms enter scoring after the forecast is frozen. At each seed the two specified transport settings produced identical generator, critic and prior states and identical forecasts in this study. Thus they contribute two seed runs’ worth of variation. [ALZ formulation](../patient_outcomes/formulation.json) · [Fit receipts](fits) · [Variant comparison](variants.csv) · [Protocol](PROTOCOL.md)

Run from the repository root in the pinned Python environment. The source download is verified by SHA-256. The combined replay checks the registered studies and their saved outputs. To refit separately, run `python research/activity_outcomes/train.py fit primary 22` after preparing the inputs in a new checkout. Repeat for both seeds and variants.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
python -B research/activity_outcomes/train.py prepare
python -B research/activity_outcomes/train.py freeze
python -B research/activity_outcomes/analyze.py
python -B research/activity_outcomes/clinical.py
python -B research/activity_outcomes/variants.py
python -B research/activity_outcomes/test_study.py
python -B research/replay_treatment.py
```
