# Does the eosinophil signal persist when inhaled steroids are withdrawn?

SUNSET studied people with moderate-to-severe COPD already on long-term triple therapy and at most one exacerbation in the previous year. Over 26 weeks, switching to dual bronchodilators produced **1.86 times the rate of moderate or severe exacerbations** seen with continued triple therapy in participants with baseline blood eosinophils ≥300 cells/µL (95% CI 1.06 to 3.29). Below 300 the ratio was 0.97 (0.72 to 1.32). This supports the direction of the ETHOS high-count finding in a different treatment decision and population. Both bronchodilator molecules also changed at withdrawal. [SUNSET, figure 4C](https://discovery.ucl.ac.uk/id/eprint/10049977/) · [ETHOS subgroup analysis](../pretreatment/README.md)

Two counts were available for 1,051 people. **169 (16.1%, 95% CI 14.0% to 18.4%)** crossed the 300 threshold from screening to baseline. Of the 257 with a high screening result, 166 (64.6%) were still high at baseline. These trial measurements were made around a four-week triple-therapy run-in. Withdrawal reduced mean trough FEV1 by 26 mL versus continuation (95% CI −53 to +1), and the trial did not establish its prespecified 50 mL noninferiority margin. [SUNSET table 1 and primary endpoint](https://pubmed.ncbi.nlm.nih.gov/29779416/) · [Paired classifications](paired_measurements.csv) · [Repeatability intervals](repeatability.csv)

| Two measurements | Withdrawal / continuation participants | Hazard ratio for first moderate or severe exacerbation after withdrawal (95% CI) |
|---|---:|---:|
| Both below 300 | 359 / 357 | 0.96 (0.70 to 1.33) |
| Crossed 300 | 86 / 83 | 1.09 (0.50 to 2.36) |
| Both at least 300 | 81 / 85 | 1.90 (0.92 to 3.89) |

The post hoc repeated-count comparison is imprecise. It leaves open whether requiring two high counts improves selection. The table uses time to first event from figure E2. Its measure differs from the recurrent-event rate ratio in figure 4C. Supplementary figure E1 labels its endpoint as a rate and its effect as a hazard ratio, so it cannot resolve that distinction. [SUNSET supplementary figures E1 and E2](https://discovery.ucl.ac.uk/id/eprint/10049977/1/rccm.201803-0405oc.pdf#page=64) · [Transcribed treatment effects](exacerbations.csv)

Pneumonia was reported in 9/526 (1.71%) continuing triple therapy and 6/527 (1.14%) withdrawing, a difference of +0.57 per 100 (95% CI −0.98 to +2.20). The frozen one-year IMPACT model predicted 3.49% and 1.88%. Converting to 26 weeks under a constant-hazard assumption gave 1.76% and 0.94%. The same conversion of raw source counts gave 1.87% and 0.97%. Follow-up duration accounted for most of the improvement. SUNSET used adverse-event reporting, whereas the IMPACT source required imaging confirmation. With only 15 pneumonia cases and no published split by eosinophils, individual or subgroup pneumonia calibration remains unresolved. [SUNSET table 2](https://doi.org/10.1164/rccm.201803-0405OC) · [IMPACT source counts and ascertainment](../regimen_decisions/README.md)

## Reproduction

The source models use ParticleGAN 0.16.2, both ALZ Unified v17 settings, two seeds and eightfold event enrichment. The runs retain both positive-draw and continuous readouts. Target counts played no part in fitting them. Direct forecasts and forecasts conditional on the observed target comparator risk have separate scores. Mean errors use equal weight for each stratum and each arm. A sensitivity analysis weights errors by the number of observed people in each arm. Confidence intervals use the observed participants. The duration conversion assumes a constant event hazard and ignores competing risks and censoring. [Analysis design](PROTOCOL.md) · [Observed counts](targets.csv) · [Direct risks](risks.csv) · [Conditional risks](conditional.csv) · [Prediction errors](scores.csv)

Run from the repository root.

```sh
root=research/replication_priorities
python3 -B "$root/marker_replication/evaluate.py"
python3 -B "$root/marker_replication/repeat_counts.py"
```
