# How often did respiratory quality of life improve alongside a negative week-eight adverse-event checklist?

At eight weeks, **9/24 people assigned chlorhexidine and 5/20 assigned placebo** improved at least four points on the St George’s Respiratory Questionnaire (SGRQ) and answered no to all five adverse-event checklist items. The documented difference was +12.5 percentage points (95% CI −14.8 to +36.6). These data leave a clinically useful benefit uncertain. [CLIMB randomized trial](https://doi.org/10.1136/bmjopen-2021-050271) · [Participant records and codebook](https://doi.org/10.5061/dryad.m0cfxpp37)

The trial compared twice-daily 0.12% chlorhexidine oral rinse with matched placebo in symptomatic people with COPD. Median smoking exposure was 50 pack-years in each arm. Six active and seven placebo participants were current smokers. We linked each person’s SGRQ response to the week-eight reports of oral irritation, allergy, taste change, tooth discoloration and other adjudicated events.

| At eight weeks | Chlorhexidine (24) | Placebo (20) |
| --- | ---: | ---: |
| SGRQ improvement of at least four points | 10 | 5 |
| All five adverse-event responses negative | 16 | 17 |
| Met both criteria | 9 | 5 |
| Joint status unresolved | 5 | 0 |

Nine of the ten active SGRQ responders had a negative checklist and the tenth had no complete checklist. Among the 18 active and 19 placebo recipients who answered the checklist, two in each group reported at least one event. The active reports were in the adjudicated “other” category. A negative checklist at that visit gives no information about harms at other times. Five active participants had an unresolved joint outcome. Resolving them in either direction puts the sample difference between +12.5 and +33.3 points. The four withdrawals were all assigned to chlorhexidine. In the earlier linked analysis, only 3/24 active and 1/20 placebo recipients improved on both SGRQ and the breathlessness, cough and sputum diary. Those endpoints give different views of the same trial. [Checklist counts and missingness](clinical.json) · [Paired symptom analysis](../paired_response/README.md)

### Another treatment with evidence on the same questionnaire

Finnerty and colleagues randomized 65 people with COPD (mean FEV₁ 41% predicted) to six weeks of outpatient education and exercise or routine outpatient care. Mean SGRQ differences favored rehabilitation by 10.4 points at 12 weeks (95% CI 3.6 to 17.3) and 8.1 at 24 weeks (1.4 to 14.9). Of 36 assigned rehabilitation, 32 had a 12-week score and 24 had a 24-week score. Structured pulmonary rehabilitation provides a directly tested option for improving respiratory quality of life. Its trial measured a mean score difference and did not compare rehabilitation with a rinse. Evidence to adopt chlorhexidine for routine COPD symptom relief would require independent clinical replication. [Outpatient pulmonary rehabilitation trial](https://pubmed.ncbi.nlm.nih.gov/11399694/)

## Can separate arm models forecast a treatment difference?

We tested the previously reported endpoint of both a four-point SGRQ improvement and a one-point improvement on the breathlessness, cough and sputum diary at eight weeks. The shared model had produced the same probability of joint response for both arms. Here each arm received its own 3,000-update fit using only that arm’s training participants. We predicted the other half of the trial and then exchanged halves. This doubles total training per comparison. The same trial supplied both halves. [Earlier shared-model result](../paired_response/README.md) · [Design and decision rule](PROTOCOL.md)

The documented active-minus-comparator differences in the two evaluation halves were **+8.3 and +6.7 percentage points**. Lower Brier scores indicate more accurate participant-level probability forecasts. Contrast error is the average absolute difference between predicted and observed treatment differences across the two halves, in percentage points.

| Method | Overall Brier score | Forecast difference, half 0 (pp) | Forecast difference, half 1 (pp) | Mean contrast error (pp) |
| --- | ---: | ---: | ---: | ---: |
| Shared ALZ primary | 0.0881 | +0.0 | +0.0 | 7.5 |
| Shared ALZ challenger | 0.0881 | +0.0 | +0.0 | 7.5 |
| Separate ALZ primary | 0.0875 | +7.6 | +8.7 | 1.4 |
| Separate ALZ challenger | 0.0875 | +7.6 | +8.7 | 1.4 |
| Training joint rate by arm | 0.0880 | +5.6 | +7.0 | 1.5 |
| Pooled training joint rate | 0.0888 | +0.0 | +0.0 | 7.5 |
| Product of component rates by arm | 0.0842 | −1.0 | +8.3 | 5.5 |

The primary separate-arm fit reduced mean contrast error from 7.5 to 1.4 percentage points. The smoothed joint rate by arm reached 1.5 points. The product of marginal response rates had the lowest overall Brier score, although it predicted the wrong direction for one half. Neither separate-arm variant beat all required references on both measures in both halves. The forecasts estimate arm-level rates. The observed outcomes above come from participants. [Held-out scores and contrasts](heldout.csv) · [Overall scores](comparison.csv) · [Decision](decision.json)

## Reproduce

Run the following commands from the repository root in Python 3.11. The online verifier checks the current ParticleGAN release and hashes the published wheel before comparing installed Python sources. The two forecast runs reload all 16 separate-arm checkpoints.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/verify_formulation.py --check-pypi
python -B research/arm_specific_response/forecast.py prepare
python -B research/arm_specific_response/forecast.py freeze 0
python -B research/arm_specific_response/forecast.py freeze 1
python -B research/arm_specific_response/score.py
python -B research/arm_specific_response/clinical_outcomes.py
```

To repeat a fit in a fresh checkout, run `python -B research/arm_specific_response/forecast.py fit 0 comparator primary 22`. Both variants used the shared ALZ Unified v17 formulation on ParticleGAN 0.16.2 with seeds 22 and 251. Each fit records its arm-specific training table hash, optimizer rates and learning curve. [Reference formulation](../patient_outcomes/formulation.json) · [Weights and training receipts](fits)
