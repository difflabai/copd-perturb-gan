# Surgery or valves for severe emphysema?

**For people eligible for either procedure, surgery showed a larger improvement in reported COPD symptoms at one year and required a longer initial admission.** In CELEB, 17/25 assessed surgery recipients and 14/34 assessed valve recipients improved by at least two points on the COPD Assessment Test (CAT). The median first stay was nine days after surgery and three after valves. The primary measure combining weight, airflow, breathlessness and walking showed little difference. Both procedures reduced gas trapping. Incomplete follow-up leaves uncertainty about which offer is better across all eligible patients. [Head-to-head randomized trial](https://doi.org/10.1183/13993003.02063-2022) · [Trial supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC10133584.1/ERJ-02063-2022.Supplement.pdf)

## Who faces this decision?

UK guidance calls for review after pulmonary rehabilitation when severe breathlessness continues to affect quality of life despite optimal care, FEV1 is below 50% predicted, the person does not smoke, and walking capacity meets the review criterion. A specialist multidisciplinary team assesses suitability in people with hyperinflation, emphysema on CT and optimized comorbidities. CELEB enrolled people with predominantly heterogeneous emphysema who qualified for both procedures and had a negative collateral ventilation assessment. Of 149 thought negative on CT, 38 tested positive on Chartis and nine had low-flow or indeterminate findings. Participants averaged 48 pack-years, had mean FEV1 of 31% predicted, and people who had smoked in the preceding three months were excluded. [NICE recommendations 1.2.90–91](https://www.nice.org.uk/guidance/ng115/chapter/recommendations#lung-surgery-and-lung-volume-reduction-procedures) · [CELEB eligibility](https://doi.org/10.1183/13993003.02063-2022)

| Outcome in CELEB | Unilateral surgery | Bronchoscopic valves |
| --- | ---: | ---: |
| Assigned → underwent assigned procedure | 41 → 34 | 47 → 46 |
| One-year CAT improvement of at least two points | 17/25 assessed (68%) | 14/34 assessed (41%) |
| Median change in CAT, lower is better | −7 points | −1 point |
| Mean change in primary i-BODE score, lower is better | −1.10 (21 assessed) | −0.82 (28 assessed) |
| At least one grade less breathlessness on the plotted MRC scale | 12/26 | 15/35 plotted |
| Median initial hospital stay | 9 days | 3 days |
| Further procedures named in the main text | 2 patients | 7 patients |
| Crossover to the other intervention | 1 patient | 4 patients |

The estimated difference in CAT response among assessed participants was 26.8 additional responders per 100 after surgery (unadjusted Newcombe 95% CI 1.1–47.8). The trial’s imputation analysis also favored surgery, by 3.56 mean CAT points (95% CI 0.18–6.93) among the treated cohort. The i-BODE difference favoring surgery was 0.27 points (−0.62 to 1.17). The between-group interval for the c-PPAC total activity score spanned a 15.8-point advantage for surgery to an 11.4-point advantage for valves. Device-recorded steps also gave little evidence of a difference. A substantial comparative gain in everyday activity remains unproven. [Results, Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10133584/) · [Supplement, Table S5](https://pmc-oa-opendata.s3.amazonaws.com/PMC10133584.1/ERJ-02063-2022.Supplement.pdf)

## Withdrawals, harms and what the plots can establish

Six people assigned surgery and one assigned valves decided against their procedure. One more person died before surgery. A further death occurred in each treated arm. COVID-19 disrupted follow-up. Documented CAT responders per person randomized were 17/41 and 14/47, a difference of 11.7 per 100 (95% CI −8.1 to 30.5). Counting known deaths as unsuccessful, and allowing every other missing CAT response to go either way, the difference in being alive and improved can range from 13.9 fewer to 45.8 more per 100 assigned surgery. These are missing-outcome bounds. Neither a responder count nor an imputed mean recovers individual outcomes that were never measured. [Trial flow](https://doi.org/10.1183/13993003.02063-2022) · [Denominator calculations](results.json)

Within 30 days, 14/46 valve recipients had a pneumothorax. Among the 34 surgical recipients, 12 had subcutaneous emphysema and four had a postoperative air leak. The supplement describes one of the four valve-to-surgery crossovers as also having repeat valve treatment. The two counts therefore cannot be added as independent events. In the CAT plots, two valve recipients with crossover or removal were identifiable, one who improved and one who worsened. Allowing the other repeat procedures to overlap the measured responses in any compatible way gives **15–17 documented symptom responders without a further procedure after surgery, and 5–13 after valves**. These are counts with documented improvement, including the uncertainty about linkage. The source does not give a matched outcome-and-procedure history for every participant. [CELEB safety table](https://pmc.ncbi.nlm.nih.gov/articles/PMC10133584/) · [Repeat procedures, Appendix 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC10133584.1/ERJ-02063-2022.Supplement.pdf)

The journal and supplementary bar charts independently yield the same 59 integer CAT changes, including the intervening zero-height bars. Their arm medians differ by six points. The median of all between-arm pair differences is five points, whereas the paper reports a six-point treatment estimate and describes the Hodges–Lehmann method. Both numerical summaries favor surgery. The one-year valve MRC panel has 35 positions, whereas Table 2 lists 36 scores. If the extra outcome was observed, 15 or 16 of 36 improved. We keep that uncertainty when scoring forecasts. Separately ranked panels cannot identify which individual had both a CAT and a breathlessness response. [Reconstructed scores](celeb_bars.json) · [Extraction from both PDFs](figures.py)

## What earlier trials predict

All 12 fits used ParticleGAN 0.16.2, the ALZ Unified v17 formulation, 3,000 updates and seeds 22 and 251. Forecasts were committed before recovery of the head-to-head bars. The six-month IMPACT study supplied actual counts for homogeneous emphysema after valve placement or usual care. Its one-year valve estimates used last observation carried forward. CELEB provides a transfer test in heterogeneous emphysema and has incomplete follow-up. The lower Brier score indicates better probability forecasts. [IMPACT, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8743904/) · [Protocol](protocol.md) · [Frozen forecasts](forecasts.json)

| Forecast of one-year valve response | CAT probability | CAT Brier score | Breathlessness probability | Breathlessness Brier score |
| --- | ---: | ---: | ---: | ---: |
| Six-month valve rate | 52.4% | 0.2548 | 34.1% | 0.2525 |
| One-year valve rate from IMPACT | 39.5% | 0.2425 | 28.6% | 0.2653 |
| ParticleGAN primary | 43.7% | 0.2428 | 19.8% | 0.2981 |
| 50% reference | 50.0% | 0.2500 | 50.0% | 0.2500 |
| CELEB observed | 41.2% | | 42.9% | |

On CAT the primary model improved on the six-month rate and nearly tied the directly observed one-year rate. The primary-minus-one-year difference in Brier score was compatible with either ranking (approximate 95% interval −0.0134 to +0.0127, treating forecasts as fixed). Both model variants underestimated the breathlessness response. Earlier trials trained only on valves and usual care supply no individual prediction about choosing surgery. [Both variants, missing-score and denominator sensitivities](results.json)

BeLieVeR-HIFi supplied linked three-month measurements. Among 19 measured valve recipients after excluding positive collateral ventilation tests, 5/9 with a ≥15% FEV1 improvement and 7/10 below that airflow threshold reported a four-point respiratory health improvement. Nine of 19 achieved both the health threshold and ≥25 m more walking distance. Two indeterminate tests are included here. Restriction to 17 confirmed negative tests gives 8/17 meeting both thresholds. Two deaths among the original 25 valve recipients precluded follow-up scores. The published individual SGRQ-C changes yield 12/19 improving by four points, whereas Table 6 prints 11/19. All 23 measured rows give 13 responders versus 11 in the table. An airflow cutoff alone would miss people who felt better. [NIHR trial report, Tables 6–8](https://doi.org/10.3310/eme02050) · [Linked measurements](valve_patients.csv)

In the one-year LIBERATE trial, 56.2% of valve recipients improved by four SGRQ points and 41.8% walked at least 25 m farther. Its usual-care rates were 30.2% and 19.6%. The model fitted to the 19 earlier measured patients predicted 67.2% and 55.3%. Its mean marginal Brier score was 0.2598, close to 0.2601 for the original sample proportions. The model predicted 50.4% meeting both thresholds. Applied to a common one-year population, the two published response rates allow at most 41.8% to meet both. The early trial used the COPD-specific SGRQ, and LIBERATE reports SGRQ and imputed endpoint data. No matched one-year joint count was available here. [LIBERATE outcomes and missing-data methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328183/)

For the separate choice between surgery and medical care in non-high-risk patients with upper-lobe-predominant emphysema and low exercise capacity, NETT found a five-year mortality risk ratio of 0.67 for surgery (p=0.003) with symptom benefit through five years. CELEB was too small to resolve survival after surgery versus valves. For patients eligible for both procedures, discuss the larger observed CAT improvement and longer admission with surgery, together with the chance of pneumothorax, repeat bronchoscopy or later surgery after valves. A larger head-to-head follow-up that records survival, symptom relief, daily activity and repeat procedures for everyone offered treatment would narrow this choice. [NETT long-term follow-up](https://pubmed.ncbi.nlm.nih.gov/16888872/) · [CELEB](https://doi.org/10.1183/13993003.02063-2022)

## Reproduce

The primary sources are public. The NIHR numerical extraction credits Zoumot and colleagues, BeLieVeR-HIFi, 2015, DOI 10.3310/eme02050. Run from this directory using the [ALZ training environment](../replication_priorities/risk_readout/requirements.txt), SciPy, PyMuPDF and Poppler's pdftotext. Verification refits each model and checks its weights and draws. The PDF checks require the linked versions.

```sh
python sources.py
for endpoint in cat dyspnoea paired; do
  for variant in primary challenger; do
    for seed in 22 251; do python fit.py "$endpoint" "$variant" "$seed"; done
  done
done
python forecast.py
python figures.py
python trial_tables.py
python evaluate.py
python verify.py
```
