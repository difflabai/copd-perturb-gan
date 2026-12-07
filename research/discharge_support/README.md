# Which COPD discharge programs reduced inpatient readmissions?

In Golnik, Slovenia, about 17 fewer people per 100 had a COPD readmission within 180 days when a coordinator assessed home needs, arranged follow-up, called within 48 hours and visited the home at 7–10 days. A Minnesota coaching program also had fewer six-month readmissions. Applying those results to a different population and program in Texas predicted benefit in the wrong direction. The evidence supports testing the specified Golnik or Minnesota program in a comparable hospital. It gives little basis for promising the same reduction from adding calls to an existing discharge service. [Golnik trial](https://pubmed.ncbi.nlm.nih.gov/23623520/) · [Minnesota trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5027231/) · [Texas trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5927146/)

### People with at least one inpatient readmission by six months

Usual care appears first. Differences are program minus control in percentage points. Intervals for Golnik and Garland are unadjusted 95% Newcombe intervals for the binary risks. They describe sampling uncertainty. They do not account for Garland’s run-in or between-study differences.

| Study | COPD, control → program | COPD difference (95% interval) | Any cause, control → program | Any-cause difference (95% interval) |
| --- | --- | --- | --- | --- |
| Golnik | 42/135 → 17/118 | −16.7 (−26.5 to −6.3) | 60/135 → 37/118 | −13.1 (−24.5 to −1.1) |
| Minnesota | 27.7% → 15.4% | −12.3 from arm percentages | 37.7% → 25.9% | −11.8 from arm percentages |
| Garland, Texas | 13/167 → 22/141 | +7.8 (+0.6 to +15.4) | 61/167 → 69/141 | +12.4 (+1.3 to +23.1) |

**Golnik.** Most participants had severe or very severe obstruction (87% GOLD III/IV) and the investigators described substantial smoking exposure. They entered after admission for an exacerbation. Usual care included inhaler supervision, education and respiratory physiotherapy. The coordinated service included caregiver involvement and contact with community clinicians. At six months, 11/118 in the program and 13/135 in usual care had died. Days alive outside hospital averaged 166 versus 161 (p=0.252). A reduction in first readmissions alone does not establish a survival gain. [Investigators’ Table 1, PDF page 19](https://www.szd.si/wp-content/uploads/2019/04/szd-zps-5th-slovenian-pneumology-and-allergology-congress-56.pdf#page=19) · [Final trial publication](https://pubmed.ncbi.nlm.nih.gov/23623520/)

**Minnesota.** The two hospitals enrolled 215 current or former smokers with more than 10 pack-years after a COPD exacerbation. Mean FEV₁ was about 40% predicted. Both groups received guideline-based care and referral to pulmonary rehabilitation. The added program included motivational interviewing, a written exacerbation treatment plan and exercise advice. Blinded review counted exacerbation or pneumonia as COPD-related. The six-month arm values differ by 12.3 points. Table 2 reports an 11.6-point absolute reduction and p=0.0315. We use the arm values for forecasting and retain the discrepancy. Patients who died before assessment without an admission could be excluded. The primary 12-month COPD hospitalization comparison was inconclusive (p=0.2496). Twelve-month deaths were 10 on the program and 12 on usual care. Measured physical activity did not differ. [Methods and Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5027231/)

**Garland.** Eligibility extended to medical inpatients with a coded COPD diagnosis. The sample included 58 never-smokers. The control group received respiratory therapist education and included patients from a standard-care run-in. The program added shared decisions about self-management and four calls. Only 52/141 program and 48/167 control participants completed phone follow-up, although electronic records supplied readmissions for the full comparison. The flow chart lists 4 and 8 deaths among reasons for noncompletion, respectively. The authors’ comparison across readmission counts and visit types was inconclusive. Our prespecified binary inpatient comparison asks a narrower question. The control composition and population limit causal interpretation of the apparent excess. [Eligibility, flow chart and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5927146/)

### Can the other two studies predict a hospital’s result?

Each fit saw only the other two studies. Both ParticleGAN variants used the same ALZ formulation, ParticleGAN 0.16.2, two seeds, 3,000 updates and 4,096 draws per condition. Training used the four marginal risks for COPD and all-cause admission by program assignment. Equal-weight probability units encode the published frequencies. They add no patients. The comparisons below give equal weight to each held-out study.

| Forecast | Mean Brier loss, lower is better | Mean absolute error in arm risks | Mean absolute error in COPD risk difference |
| --- | ---: | ---: | ---: |
| Other studies' mean per endpoint, same risk for both arms | 0.19586 | 8.0 points | 12.3 points |
| Other studies' mean per endpoint and arm | 0.19895 | 8.4 points | 14.9 points |
| ParticleGAN primary | 0.20285 | 10.6 points | 12.3 points |
| ParticleGAN challenger | 0.20283 | 10.6 points | 12.3 points |

The two positive trials' observed COPD differences were 4.4 points apart. Their average predicted 14.5 fewer people per 100 readmitted in Garland, where the observed comparison was 7.8 more, a 22.3-point error. Each ParticleGAN variant predicted the same risk for program and control in all three held-out studies. The four marginal probabilities describe overlapping patient groups, so their scores cannot be treated as independent observations. None of these forecasts identifies an individual patient who benefits. [Frozen rules](protocol.md) · [Fold scores, risk differences and intervals](results.json) · [Shared ALZ formulation](../replication_priorities/inputs/formulation.json)

### What the corrected Baltimore trial adds

BREATHE compared a three-month nurse-led program with usual care that already included 30 days of transition coaching. Among six-month survivors, there were 1.40 COPD-related hospital or ED encounters per person on BREATHE versus 0.72 on usual care, a difference of 0.68 (95% CI 0.22–1.15). Hospital admissions accounted for 1.13 versus 0.61 encounters per survivor. Eight versus seven participants died. The quality-of-life comparison was inconclusive. Including death, the probability of remaining free of a first COPD acute-care encounter or death was 45% versus 58%. These outcomes include repeated use or a different composite and cannot substitute for the pair of inpatient risks used above. The 2018 report reversed treatment assignments and was retracted. [Corrected study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6784754/) · [Investigators’ PCORI report](https://www.ncbi.nlm.nih.gov/books/NBK610225/) · [Retraction](https://jamanetwork.com/journals/jama/fullarticle/2752474)

An increase in hospital use could reflect earlier help-seeking, worse health or both. The local decision needs evidence about the added service on top of what patients already receive. A replication of Golnik could randomize the full coordinated service in another hospital serving patients recently admitted for a COPD exacerbation, and measure unplanned admissions, mortality, breathlessness and days alive at home. None of these studies isolated the effect of the home visit or identified who needs oral rescue medication.

### Reproduce the analysis

From the repository root, use the study Python environment with the pinned ParticleGAN and run the commands below. Each fit checks PyPI’s current wheel against the ALZ reference and compares saved model states and draws. A later release will require a fresh formulation review.

```bash
for held in golnik minnesota garland; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B research/discharge_support/fit.py "$held" "$variant" "$seed" || exit 1
    done
  done
done
python -B research/discharge_support/evaluate.py
python -B research/build.py --check
```

The individual source records preserve denominators or published percentages and their order. To repeat the extraction check for the counts, run `python -B research/discharge_support/check_sources.py GOLNIK.pdf GARLAND.xml` using the congress PDF and the PMC JATS file. Minnesota's four arm percentages were checked against the published six-month rows in Table 2. [Golnik PDF](https://www.szd.si/wp-content/uploads/2019/04/szd-zps-5th-slovenian-pneumology-and-allergology-congress-56.pdf) · [Garland XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC5927146.1/PMC5927146.1.xml) · [Minnesota Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5027231/#tbl2)
