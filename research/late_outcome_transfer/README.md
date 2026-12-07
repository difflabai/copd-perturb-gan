# Can the early azithromycin comparison predict treatment failure after withdrawal?

BACE randomized 301 adults hospitalized with a COPD exacerbation, a smoking history of at least ten pack-years and an exacerbation in the preceding year. Azithromycin or placebo started in hospital and stopped on day 90. Composite failure included treatment intensification, escalation of hospital care, respiratory readmission or death. On treatment, 69/147 versus 86/154 people had a documented first failure. The day-90 Kaplan–Meier estimates were 49.5% versus 60.4%, with HR 0.73 (95% CI 0.53–1.01, P = 0.0526). [BACE randomized trial](https://pubmed.ncbi.nlm.nih.gov/31046405/) · [Registered estimates](https://www.clinicaltrialsregister.eu/ctr-search/trial/2013-004420-11/results)

By day 270, the Kaplan–Meier cumulative failure estimates were 82.2% and 84.8%. Dividing each arm’s remaining event-free fraction by its day-90 event-free fraction gives a **64.8% versus 61.6%** estimated subsequent failure risk among those still event-free at day 90. These are estimates from rounded curves. Earlier treatment can affect who remains at risk, so this later contrast cannot establish rebound harm. Recurrent respiratory readmission counts were 19 versus 41 through day 90 and 69 versus 92 through day 270. Subtracting gives **50 versus 51 readmissions after withdrawal**. Those are counts of events. The publication supplies no phase-specific person-time in that table. [BACE recurrent-event analysis, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6819655/)

A different trial in selected stable patients at elevated exacerbation risk found 1.48 versus 1.83 exacerbations per patient-year during a year of azithromycin versus placebo. Hearing decrements occurred in 25% versus 20%. Among newly colonized participants with susceptibility testing, macrolide resistance was 81% versus 41%. The BACE participants were all scheduled to stop at day 90. Establishing whether continuing after hospitalization provides a favorable balance would require a randomized continuation comparison covering readmissions, hearing and resistance. [Albert et al., efficacy and harms](https://www.nejm.org/doi/full/10.1056/NEJMoa1104623)

In frequent exacerbators, COLUMBUS measured 1.94 versus 3.22 exacerbations per patient-year during azithromycin versus placebo. RELIANCE has completed the active comparison with roflumilast and has no posted results. [Independent trials and decision analysis](clinical_decisions/README.md)

## Forecasting the later intervention groups

Each forecast receives the later control rate. The early intervention contrast determines how far its forecast moves from that rate. The unmodified binary encoding produced identical positive draw counts in all arms within every fit. Giving the two classes continuous ranges restored some separation. The percentages below show how much of the original observed log odds difference the primary spread model reproduced in seeds 22 and 251, respectively.

Azithromycin 68%, 46%.

| Forecast | Azithromycin (%) | Mean absolute error (points) |
| --- | ---: | ---: |
| Observed later | 64.75 | — |
| Within-class spread, primary | 56.68 | 8.07 |
| Within-class spread, challenger | 56.13 | 8.62 |
| Binary ParticleGAN, primary | 61.62 | 3.14 |
| Binary ParticleGAN, challenger | 61.62 | 3.14 |
| Observed source odds ratio | 52.89 | 11.86 |
| Half of observed log odds ratio | 57.31 | 7.44 |
| Later control rate | 61.62 | 3.14 |

The primary spread model missed the source-fidelity rule and was less accurate at follow-up than the best simple comparator (later control rate). The forecast concerns the outcome definition and observation period specified in the protocol. Its error is a descriptive comparison on publicly known results. [Protocol](PROTOCOL.md) · [Earlier counts](early.json) · [Later outcome definitions](followup.json) · [Full results](results.json)

## Reproduce

Use Python 3.11 and the shared [ALZ environment](../replication_priorities/risk_readout/requirements.txt). Each training run checks the latest PyPI wheel, installed ParticleGAN sources and the ALZ formulation digest. Both class encodings contain one scalar for each counted observation. The spread representation changes only values within each outcome class. Generated draws add no participants. The following commands reproduce the public source inputs, all eight fits and the reported errors.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt requests
python -B verify_sources.py
for encoding in binary spread; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B fit_source.py "$encoding" "$variant" "$seed"
    done
  done
done
python -B score_late.py
```
