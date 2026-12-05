# What changes when an inhaled corticosteroid is withdrawn in COPD?

In WISDOM, patients with severe COPD on two long-acting bronchodilators had a small average difference in exacerbations when fluticasone was withdrawn in stages. In COPE, after a fluticasone run-in, withdrawal caused a larger increase in the proportion experiencing an exacerbation. A single class-level initiation forecast fell between them. Background treatment, exacerbation history and blood eosinophil count change how the findings apply. [WISDOM](https://doi.org/10.1056/NEJMoa1407154) · [COPE](https://pubmed.ncbi.nlm.nih.gov/12406823/)

| Withdrawal trial | At least one exacerbation, continued | Withdrew | Observed patients spared an exacerbation per 1,000 | ParticleGAN forecast per 1,000 |
| --- | ---: | ---: | ---: | ---: |
| COPE, six months | 58/123 | 69/121 | 98.7 | 68.3 |
| WISDOM, one year | 44.2% | 46.7% | 25.0 | 55.9 |

COPE reported exacerbations after four months of open fluticasone. WISDOM reported moderate or severe on-treatment exacerbations after a six-week triple-therapy run-in. Its registry gives rounded percentages for 1,243 maintenance and 1,242 withdrawal participants. Use of the observed withdrawal risk makes absolute forecasts conditional on that risk. The pooled initiation median forecast 98.4 and 80.6 patients spared per 1,000, respectively. Across the two study-level log risk ratios the primary, challenger, pooled and shrunken median forecasts tied at 0.068 mean absolute error. With two observations every constant between them ties on this metric. [WISDOM registry, outcome on participants experiencing an exacerbation](https://clinicaltrials.gov/study/NCT00975195?tab=results) · [COPE arm counts](https://pubmed.ncbi.nlm.nih.gov/12406823/) · [Scores by trial and method](scored.csv)

## Which patients and outcomes change the decision?

- **Dual bronchodilation during withdrawal.** WISDOM retained tiotropium and salmeterol in both arms. Its primary time-to-first moderate or severe exacerbation result met the trial’s noninferiority margin of 1.20 (withdrawal HR 1.06, 95% CI 0.94–1.19). Withdrawal reduced trough FEV1 by an additional 43 mL at week 52. Pneumonia was reported in 5.5% after withdrawal and 5.8% with continuation. The hazard ratio, recurrent-event rate and proportion with any event are separate estimates. [WISDOM main report](https://doi.org/10.1056/NEJMoa1407154)
- **Frequent or rapidly recurring exacerbations.** In COPE, 26/121 (21.5%) in the withdrawal arm and 6/123 (4.9%) in maintenance met the rapid-recurrence criterion, prompting unblinding and fluticasone treatment. In the separate pragmatic WISP trial of longer-term ICS users, the intention-to-treat exacerbation rate ratio for withdrawal was 1.11 (0.91–1.36), including people who resumed their usual inhaler. A stopping strategy with the option to resume therapy measures a different decision from remaining off treatment. [COPE](https://pubmed.ncbi.nlm.nih.gov/12406823/) · [WISP trial](https://doi.org/10.1186/1465-9921-8-93)
- **Blood eosinophils.** A post hoc WISDOM analysis found a withdrawal-to-continuation exacerbation rate ratio of 1.63 (1.19–2.24) in people with eosinophils at least 4% of white cells. The investigators also reported a higher-risk subgroup at 300 cells/µL. The thresholds use different units. SUNSET independently randomized people who were infrequent exacerbators on long-term triple therapy. Its overall rate ratio was 1.08 (0.83–1.40), with greater lung-function loss and exacerbation risk after withdrawal in the subgroup at or above 300 cells/µL. SUNSET also changed the bronchodilator products. The subgroup results support recording eosinophils and prior exacerbations when evaluating a withdrawal strategy. A class-only forecast has neither input. [WISDOM subgroup study](https://pubmed.ncbi.nlm.nih.gov/27066739/) · [SUNSET trial](https://doi.org/10.1164/rccm.201803-0405OC)

## Reproduce the withdrawal analysis

The withdrawal trials are independent of the development set. The replay uses the original four checkpoints. Both settings and seeds use ParticleGAN 0.16.2 with the byte-identical ALZ Unified v17 formulation. The prediction stage runs without access to withdrawal outcomes. A separate scorer reads the observed arm summaries. The panel was chosen retrospectively. [Design and exclusions](PROTOCOL.md) · [Measured arm values and study sources](withdrawal.csv) · [Configuration](../patient_outcomes/formulation.json) · [Pinned environment](../patient_outcomes/requirements.txt)

From the repository root, run the following commands in the pinned environment.

```sh
python -B research/treatment_withdrawal/models.py
python -B research/treatment_withdrawal/compare.py freeze
python -B research/treatment_withdrawal/compare.py score
git diff --exit-code -- research/patient_outcomes research/treatment_withdrawal
```
