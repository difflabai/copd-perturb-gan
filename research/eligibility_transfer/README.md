# Does the survival benefit of home oxygen carry to moderate desaturation?

In the MRC trial, 19/42 oxygen recipients and 30/45 controls died during five years of follow-up. Participants had severe arterial hypoxaemia, carbon dioxide retention, and a history of congestive heart failure with chronic bronchitis or emphysema. The crude difference was 214 fewer deaths per 1,000. That source population differs substantially from a stable COPD population whose resting saturation is 89–93% or whose desaturation occurs only during exercise. [MRC trial](https://pubmed.ncbi.nlm.nih.gov/6110912/) · [LOTT eligibility](https://pmc.ncbi.nlm.nih.gov/articles/PMC5216457/)

In LOTT, 66/368 participants allocated to oxygen and 73/370 controls died over one to six years of follow-up. The crude difference was 17.9 fewer deaths per 1,000 (95% interval 74.4 fewer to 38.6 more). Follow-up lengths differ across the two trials. The benchmark uses observed event proportions and cannot estimate a common five-year risk. In LOTT’s time-to-event analyses, the death hazard ratio was 0.90 (0.64–1.25) and the primary death-or-first-hospitalization hazard ratio was 0.94 (0.79–1.12). Exercise-only desaturation also led to a different oxygen schedule. The trials do not isolate disease severity as the cause of the difference. [LOTT primary trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5216457/)

LOTT found no consistent improvement in six-minute walk distance or quality of life. It recorded 23 trips over equipment and six fires or burns in five patients. Those burdens matter when considering expansion to the moderate group. The separate REDOX trial enrolled people starting oxygen for severe resting hypoxemia and found no lower one-year hospitalization-or-death risk with 24 versus 15 hours per day. Both REDOX groups received oxygen. The three trials answer distinct decisions about initiation, extension to another population and duration. [LOTT patient outcomes and adverse events](https://pmc.ncbi.nlm.nih.gov/articles/PMC5216457/) · [REDOX trial](https://www.nejm.org/doi/10.1056/NEJMoa2402638)

## External forecast

Anchoring the MRC empirical risk ratio to LOTT’s control rate predicted 134 deaths per 1,000 oxygen recipients. LOTT observed 179. The model predicted 197 and the half-strength source effect predicted 163. None of these crude proportions accounts for individual time at risk. Both ALZ settings generated identical counts across arms within each seed. Neither improved on the no-effect baseline. The point errors compare methods on one selected trial and carry no evidence of a general advantage for shrinkage. [Source counts](source.csv) · [External counts](external.csv) · [Scored forecasts](scores.csv)

| Method | Predicted events per 1,000 | Observed events per 1,000 | Absolute error per 1,000 |
| --- | ---: | ---: | ---: |
| ALZ primary | 197.3 | 179.3 | 17.9 |
| ALZ challenger | 197.3 | 179.3 | 17.9 |
| No effect | 197.3 | 179.3 | 17.9 |
| Source counts | 133.9 | 179.3 | 45.5 |
| Half log ratio | 162.5 | 179.3 | 16.8 |

Every method uses the observed external control risk. Source counts use the empirical intervention-to-control risk ratio. Half log ratio takes its square root. The published outcomes were known when choosing the comparison. The recorded training inputs and source draws precede external scoring in Git. The model has only two source arms and no patient-level covariates. [Protocol](PROTOCOL.md)

A randomized trial confined to moderate resting hypoxaemia recorded 38/68 versus 32/67 deaths and found no survival advantage from home oxygen. The source model recovered less than half the severe-hypoxaemia arm difference. [Grouped event rates and an additional randomized trial](grouped/README.md)

## Reproduce the result

From the repository root, install the pinned CPU-compatible environment with Python 3.11. Each fit checks the ALZ formulation digest and verifies the imported ParticleGAN 0.16.2 sources against the latest wheel listed on PyPI. Use the same two seeds, two settings and 3,000 updates in each project. Running without write flags verifies the archived outputs. [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Training requirements](../replication_priorities/risk_readout/requirements.txt)

```sh
python3.11 -m venv .venv-eligibility
.venv-eligibility/bin/python -m pip install -r research/replication_priorities/risk_readout/requirements.txt
for setting in primary challenger; do
  for seed in 22 251; do
    .venv-eligibility/bin/python research/eligibility_transfer/fit.py "$setting" "$seed"
  done
done
python3 research/eligibility_transfer/evaluate.py
```
