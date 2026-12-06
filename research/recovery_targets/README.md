# Does home high-flow oxygen help patients avoid both admission and death?

The Danish trial randomized 100 people per arm with COPD and chronic hypoxemic respiratory failure already receiving long-term oxygen. Fifteen people assigned home high-flow oxygen and 12 assigned usual care died. Death and COPD admission can occur in the same person. Mortality is reported by arm, and the released participant workbook identifies admissions without identifying who died. We calculated every possible overlap, without assigning deaths to individual people. [Parent trial, mortality and Figure 2](https://doi.org/10.2147/COPD.S159666) · [Participant workbook](https://doi.org/10.5278/ebe30ad7-292e-4217-9182-9cc4509723e2)

| Source of admissions in the same trial | High-flow with an admission | Usual care with an admission | Possible people with admission or death, high-flow vs usual care | Possible reduction per 100 |
| --- | ---: | ---: | ---: | ---: |
| COPD-related admissions during participation, released workbook | 49 | 68 | 49–64 vs 68–80 | 4 to 31 fewer |
| Respiratory admissions during device use or control observation, Milne Table 3 | 38 | 44 | 38–53 vs 44–56 | 9 more to 18 fewer |

The baseline admissions agree across both sources (108 in 55 high-flow participants and 89 in 44 controls). The study-period totals are 87 versus 169 in the workbook and 67 versus 80 in Milne’s analysis. Milne derived hospital admissions from respiratory ward records and used actual device-use time for the high-flow arm, averaging 249 days versus 307 days of control observation. The investigators noted that mean overall study observation was nearly equal because people could remain after stopping high-flow. These two counts from the same cohort cannot serve as independent confirmation. Applying the full trial deaths to the Milne counts describes either a recorded on-use admission or a trial death. Neither construction recovers complete person-level one-year admission-or-death follow-up. This second comparison was added after locating Table 3. [Source reconciliation](source_comparison.csv) · [Workbook definitions](https://doi.org/10.1371/journal.pone.0227221) · [Milne methods and Table 3](https://doi.org/10.2147/COPD.S350267)

The ranges in the table describe the 200 observed people. Accounting also for sampling uncertainty gives a conservative 95% range from 18.0 more to 50.7 fewer per 100 for the workbook, and 31.6 more to 40.0 fewer for the on-use count. At the least favorable workbook overlap, four additional high-flow patients with unrecorded admissions and none in usual care would erase the apparent advantage. This is a sensitivity calculation. The parent trial’s annual admission rates were 1.08 versus 1.22 per patient-year (p=0.373). [All overlaps and uncertainty](cohort_bounds.csv) · [Parent randomized analysis](https://pubmed.ncbi.nlm.nih.gov/29713153/)

## Which outcome supports a treatment decision?

Moderate or severe exacerbations have stronger randomized evidence. In the independent Japanese trial of stable **hypercapnic** COPD on long-term oxygen, patients averaged 1.0 versus 2.5 moderate or severe exacerbations over 52 weeks. The adjusted control-to-high-flow count ratio was 2.85 (95% CI 1.48–5.47). For severe exacerbations alone it was 1.54 (0.74–3.22). An economic analysis of the **same Danish trial** estimated 0.059 additional quality-adjusted life-years (95% CI 0.017–0.101) using utilities mapped from respiratory quality-of-life scores. Current evidence better supports studying exacerbation burden and quality of life in oxygen-dependent patients than promising admission-free survival or extrapolating to all COPD. [Japanese randomized trial, Table 2](https://doi.org/10.1164/rccm.202201-0199OC) · [Danish quality-of-life analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8219115/)

## Could a risk score direct the available devices?

ParticleGAN and logistic regression selected exactly the same 34 of 100 validation patients. All 16 selected controls had a documented admission. With deaths and admissions unlinked, and with deaths allowed among both development and validation patients, targeting could produce between 12.0 more and 18.9 fewer people with either event per 100 than random allocation at the same capacity. The conservative 95% range was 24.0 more to 32.4 fewer. Thirteen feasible control count combinations and 121 active combinations determine the point range. No individual death labels or admission rankings from the Milne cohort release were inferred. [Feasible priority outcomes](priority.csv) · [Allocation bounds](allocation.csv) · [Observed admission overlap](priority_overlap.csv)

## Reproduction

The analysis uses the previously frozen baseline scores without refitting. Those fits use the ALZ Unified v17 trainer and ParticleGAN 0.16.2. The analysis checks the original score file’s SHA-256, validation membership, and one-third capacity. Comparisons cover ParticleGAN, logistic regression, an empirical kernel and a prevalence-only ranking. The prior protocol concerned a different outcome, so this extension tests selection and does not interpret those probabilities as estimates of the new endpoint. [Endpoint extension](PROTOCOL.md) · [Original forecasts and fits](../activity_outcomes/README.md) · [ALZ formulation](../patient_outcomes/formulation.json)

From the repository root in the pinned study environment, run the following commands.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
python -B research/recovery_targets/evaluate.py
python -B research/recovery_targets/test_bounds.py
python -B research/replay_treatment.py
```
