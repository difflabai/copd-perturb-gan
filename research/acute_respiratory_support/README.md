# When can high-flow nasal oxygen substitute for mask ventilation during a COPD exacerbation?

Two Chinese ICUs randomized 225 people with a COPD exacerbation, respiratory acidosis (pH 7.25–7.35) and elevated carbon dioxide. Starting high-flow nasal oxygen led to intubation or a device switch in 29/113 people (25.7%), compared with 16/112 (14.3%) starting bilevel noninvasive ventilation by mask. The reported excess was 11.38 percentage points (95% CI 0.25 to 21.20) against a prespecified nine-point noninferiority margin. Intubation itself occurred in 16 versus 6 people. High flow improved median comfort scores (7 versus 6) and reduced nasal or facial skin breakdown (3 versus 10 people). There were 11 versus 8 deaths at 28 days. [Tan et al., Tables 2–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11264824/)

The practical decision is whether a service can offer high flow to selected patients while preserving prompt access to mask ventilation. The American Thoracic Society strongly recommends noninvasive ventilation for acute hypercapnic respiratory failure. It conditionally supports high flow for less severe hypercapnia with mild acidemia when close monitoring and rapid escalation to noninvasive ventilation are available. The guideline rates the evidence for that alternative as low certainty. The trials below measured acute support and rescue. Long-term changes in breathlessness, activity and smoking-related lung damage require separate assessment. [2026 ATS guideline](https://pubmed.ncbi.nlm.nih.gov/42371750/)

![Randomized differences in COPD outcomes and sensitivity to borrowing from other respiratory syndromes](support.png)

## What an independent COPD trial added

Three Greek centers randomized 105 people with mild-to-moderate hypercapnic exacerbations. Intubation or switching occurred in 10/51 (19.6%) starting high flow and 8/54 (14.8%) starting mask ventilation. The observed high-flow excess was 4.8 points. A two-sided 95% Newcombe interval from the arm counts spans −9.8 to +19.5 points, including an excess larger than the Chinese nine-point margin. The Greek protocol discussed margins ranging from 5 to 12 points and the registry estimated enrollment of 498. Participants reported less dyspnea and discomfort on high flow at multiple assessments. Both trials were open label, so clinicians and patients could influence the decision to switch. [Greek randomized trial](https://pubmed.ncbi.nlm.nih.gov/39111544/) · [Published protocol](https://doi.org/10.1183/23120541.00114-2020) · [Registration](https://clinicaltrials.gov/study/NCT03466385)

| China-trained forecast for Greece | High-flow failure | Mask failure | Brier loss, 105 people |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 20.0% | 20.0% | 0.14283 |
| ParticleGAN challenger | 19.2% | 19.2% | 0.14246 |
| Observed Chinese arm rates | 25.7% | 14.3% | 0.14326 |
| Jeffreys-smoothed Chinese arm rates | 25.9% | 14.6% | 0.14338 |
| Pooled Chinese rate | 20.0% | 20.0% | 0.14286 |

The primary predicted the same arm risks at 750, 1,500 and 3,000 updates. Its predicted difference was within the five-point tolerance, but it gained only 0.00043 in Brier loss over the raw arm rates and scored worse than the challenger. The protocol required a gain of 0.005 over every comparator. The Greek trial enrolled earlier than the Chinese trial finished. This is a retrospective test in independent participants. [Frozen criteria](PROTOCOL.md) · [Checkpoint scores](scores.json)

## Why early comfort and carbon dioxide clearance can miss rescue needs

In nine Italian centers, 80 patients were randomized and 79 analyzed. The per-protocol two-hour change in PaCO₂ averaged −6.8 mmHg on high flow and −9.5 on mask ventilation. The difference of 2.7 mmHg had a one-sided 95% upper limit of 6.1, within the 10 mmHg physiological margin. By six hours, 13/40 high-flow patients had switched to mask ventilation and one had been intubated. During hospitalization 23/40 used mask ventilation. [Cortegiani et al., Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7734463/)

Of the 14 high-flow patients who switched to mask ventilation or were intubated by hour six, five had recorded poor tolerance and nine did not. Among the other 26, nine recorded poor tolerance. Escalation therefore occurred in 5/14 people reporting poor tolerance and 9/26 without it. These observations cover the same six-hour window, so their timing cannot establish a prospective warning rule. Comfort matters to patients and supplies little separation between these two courses in this trial. [Italian trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7734463/)

## Seven-day intubation or death with rescue available

The Brazilian RENOVATE trial included 77 patients with a COPD exacerbation and respiratory acidosis. Intubation or death by day seven occurred in 10/35 (28.6%) starting high flow and 11/42 (26.2%) starting mask ventilation. The unadjusted difference was +2.4 points (95% Newcombe interval −16.9 to +22.1). Eight of the 35 high-flow patients received mask ventilation. Seven-day intubations were 10 versus 10, seven-day deaths 3 versus 1, and 28-day deaths 8 versus 8. Intubation and death can occur in the same patient. Access to rescue was part of the treatment strategy studied. [RENOVATE, Figure 2 and Tables 2–3](https://jamanetwork.com/journals/jama/fullarticle/2828065)

We withheld all COPD patients from fitting. Each method used the observed local mask-arm risk (11/42) and a treatment odds ratio estimated from four other respiratory syndromes to forecast the COPD high-flow outcome. Only the 35 high-flow participants contributed to this COPD forecast score. This asks whether a treatment effect transfers when the local comparator rate is already known. [Source folds](sources) · [Observed outcomes](observations.json)

| Method | COPD high-flow forecast | COPD Brier loss | Brier loss across five held-out groups |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 23.8% | 0.20639 | 0.21987 |
| ParticleGAN challenger | 24.2% | 0.20596 | 0.21950 |
| Empirical inverse-variance odds ratio | 27.1% | 0.20430 | 0.22167 |
| Mantel–Haenszel odds ratio | 27.0% | 0.20433 | 0.22182 |
| Same risk as the local mask arm | 26.2% | 0.20465 | 0.21923 |

At 750, 1,500 and 3,000 updates the primary COPD high-flow forecasts were 26.1%, 25.2% and 23.8%. Its final treatment-effect estimate pointed in the opposite direction from the small observed COPD difference. The empirical inverse-variance method came closest for COPD. Equal local risks scored best overall. Each of 883 high-flow participants contributed once to that overall score, with a separate fit for each held-out syndrome. Neither advancement criterion passed. [All arm scores and checkpoints](scores.json) · [Scoring code](score.py)

## How much depends on treating the syndromes as similar?

RENOVATE's adjusted hierarchical analysis borrowed information across respiratory syndromes. For COPD it reported an odds ratio of 1.05 (95% credible interval 0.79–1.36) and a 0.992 probability that the odds ratio was below 1.55. The authors classified this as meeting the decision criterion. In their post hoc analysis without borrowing, the odds ratio was 1.48 (0.67–3.09) and the probability fell to 0.549. At the observed local mask risk of 26.2%, an odds ratio of 1.55 corresponds to a high-flow risk of 35.5%, an excess of 9.3 points. [RENOVATE Figure 2](https://jamanetwork.com/journals/jama/fullarticle/2828065) · [Trial statistical analysis plan](https://pmc.ncbi.nlm.nih.gov/articles/PMC10692619/)

We held the COPD data at full weight, assigned a common log odds ratio to all included groups and varied the weight on the four external conditional log likelihoods. This unadjusted model answers how much information-sharing would be required under a specified common-effect assumption. Each external group contributes its conditional log likelihood multiplied by the indicated fraction. The trial enrolled the same number of patients throughout this sensitivity analysis.

| External weight | 0 | 0.05 | 0.10 | 0.25 | 0.50 | 1.00 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Probability COPD odds ratio < 1.55 | 74.20% | 85.79% | 91.49% | 97.85% | 99.74% | 99.995% |

The threshold of 99.2% was crossed at weight 0.366. Omitting acute pulmonary edema moved the crossing to 0.687, omitting immunocompromised hypoxemia to 0.333, omitting other nonimmunocompromised hypoxemia to 0.583, and omitting COVID-19 to 0.426. The observed high-flow risk was lower in pulmonary edema (14/136 versus 29/136) and higher in immunocompromised hypoxemia (16/28 versus 8/22). The source groups therefore contribute different clinical comparisons. Doubling the prior standard deviation on log odds from 2.5 to 5 moved the COPD-only probability from 74.20% to 73.65%. [Conditional likelihood and grid checks](borrowing.py) · [Posterior intervals and sensitivity curves](borrowing.json)

RENOVATE Figure 2 and the main results text give 210/447 in the COVID mask arm. Table 3 gives 210/437. We used the Figure 2 denominator, which reconciles to all 883 mask-arm participants. Substituting 437 moved the crossing from 0.366 to 0.325. The published hierarchy, our count-based sensitivity, and the held-out ParticleGAN forecasts answer different questions. The wide COPD-only interval and the observed need for rescue limit what these data can establish about replacing mask capacity. [Figure 2 and Table 3](https://jamanetwork.com/journals/jama/fullarticle/2828065)

## Reproduction

The inputs were public when the comparison was designed. The [protocol](PROTOCOL.md) records that access. The two ALZ Unified v17 variants used seeds 22 and 251, 64 particles, 3,000 updates and 4,096 draws per condition per seed. The six training sets give 24 fits. Each fit checks the current PyPI release, the downloaded wheel digest, the installed Python source and the ALZ formulation digest. ParticleGAN was 0.16.2 on 7 December 2026. The source input hashes, generator, critic, prior, checkpoint readouts and final draws are archived. Clinical denominators and uncertainty come from randomized participants. [Formulation](../replication_priorities/inputs/formulation.json) · [Conditional trainer](../replication_priorities/risk_readout/alz_harness.py) · [Archived fits](weights) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, install the existing [training requirements](../replication_priorities/risk_readout/requirements.txt), SciPy 1.16.0 and Matplotlib 3.10.9 in a compatible Python environment. Poppler supplies `pdftotext` for the published source check. The following reproduces the archived models and checks the scores and sources.

```bash
cd research/acute_respiratory_support
for source in china copd hypoxemia immunocompromised pulmonary_edema covid; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$source" "$setting" "$seed" || exit 1
    done
  done
done
python -B score.py
python -B borrowing.py
python -B verify.py
python -B figure.py
```
