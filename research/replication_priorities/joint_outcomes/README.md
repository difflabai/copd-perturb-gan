# How many people on a triple inhaler avoided both an exacerbation and pneumonia?

In IMPACT, **2,146/4,151 (51.7%)** assigned single-inhaler fluticasone furoate/umeclidinium/vilanterol and **1,026/2,070 (49.6%)** assigned umeclidinium/vilanterol had neither a recorded moderate/severe exacerbation nor radiographically confirmed pneumonia through 52 weeks. The observed difference was +2.13 people per 100. The investigators’ time-to-first analysis of that same composite favored triple therapy (HR 0.86, 95% CI 0.80–0.92). Confirmed pneumonia alone was more common on triple therapy (HR 1.79, 95% CI 1.26–2.53). IMPACT enrolled symptomatic people with COPD and an exacerbation history. [IMPACT benefit and risk analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/) · [Figure 4A, counts and hazard ratios](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/bb41/8086537/11e1c07dfd9b/AnnalsATS.202002-096OCf4.jpg)

| People with a recorded outcome through week 52 | Triple inhaler (4,151) | Dual bronchodilator (2,070) |
| --- | ---: | ---: |
| At least one moderate/severe exacerbation | 1,959 | 1,036 |
| At least one confirmed pneumonia | 154 | 40 |
| Either event | 2,005 | 1,044 |
| Both events | 108 | 32 |
| Neither event | 2,146 | 1,026 |

Of the people with confirmed pneumonia, 108/154 and 32/40 respectively also experienced an exacerbation. The two events could have occurred at different times. With the marginal counts alone, the data would permit −0.86 to +4.79 more people per 100 avoiding both events on triple therapy. The published union fixes the observed difference at +2.13. A conservative 95% sampling interval for the crude difference was −2.10 to +6.37. The hazard ratio uses event timing and accounts for censoring. Both estimates concern recorded attacks and pneumonia over follow-up. They do not measure recovery of lung structure or individual breathing capacity. [Arm counts](counts.csv) · [Recorded overlaps](arm_bounds.csv) · [Trial population and follow-up](https://clinicaltrials.gov/study/NCT02164513?tab=results)

The broader investigator-reported pneumonia definition gave 2,098/4,151 versus 1,013/2,070 with neither event, a +1.60-point difference in the same people. Its time-to-first composite HR was 0.87 (0.81–0.94). Pneumonia case definition and severity matter when discussing the trade-off. [Figure 4A](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/bb41/8086537/11e1c07dfd9b/AnnalsATS.202002-096OCf4.jpg)

**Forecast check on IMPACT.** We trained the two safety arms on ETHOS, which compared higher-dose budesonide/glycopyrrolate/formoterol with glycopyrrolate/formoterol and recorded confirmed pneumonia in 90/2,144 versus 48/2,125. We then supplied each forecast with the IMPACT exacerbation proportion. Assuming independent events, raw ETHOS rates predicted a +1.77-point difference with neither event and ParticleGAN predicted +1.57. Their errors against the observed +2.13 were 0.37 and 0.56 points. Individual Brier scores were 0.249935 for raw rates and 0.249945 for ParticleGAN. Even substituting the actual IMPACT pneumonia proportions in the independence calculation gave +1.86. Here we can measure what was lost by ignoring overlap. This is one between-trial check with different inhaler ingredients and pneumonia ascertainment. [ETHOS pneumonia adjudication, PDF page 99](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=99) · [ETHOS trial](https://doi.org/10.1056/NEJMoa1916046) · [All forecasts and Brier scores](forecasts.csv)

## Reproduction

The offline scorer reads this study’s linked counts and the historical primary arm fits. ParticleGAN used the released 0.16.2 wheel and the identical ALZ Unified v17 formulation across projects, enriched sampling with correction back to the source prevalence, seeds 22 and 251 and 3,000 updates. Both forecasts receive the observed efficacy margin in the evaluation trial. The quoted sampling intervals use simultaneous exact binomial intervals across arms and allow the feasible event allocations. They address a single comparison at a time. [Analysis protocol](https://github.com/difflabai/alz-perturb-gan/blob/6e13fe9ce16c2c8cf6453fa0d591b62952168d8d/research/replication_priorities/joint_outcomes/PROTOCOL.md) · [Sources and populations](studies.csv) · [ParticleGAN formulation and environment](../risk_readout/README.md)

From the repository root, check the stored results with the first command block. The second reproduces each source fit in the treatment environment and checks the installed release against PyPI.

```sh
root=research/replication_priorities
python3 -B "$root/joint_outcomes/evaluate.py" --fit-dir "$root/joint_outcomes"
```

```sh
root=research/replication_priorities
for seed in 22 251; do
  python3 -B "$root/clinical_events/train_arms.py" enriched primary "$seed" --data-dir "$root/joint_outcomes" --check-pypi || exit 1
done
```
