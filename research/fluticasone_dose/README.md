# What replicated when fluticasone was added to vilanterol?

Across two randomized studies of 3,255 people with COPD and a recent flare-up, the US COPD strength of fluticasone furoate/vilanterol (100/25 µg) produced **7.0 fewer people with an on-treatment moderate or severe flare-up per 100** than vilanterol alone (pooled 95% interval 2.2 to 11.8 fewer). It also produced **1.7 more people per 100 with serious pneumonia** under the registry's exact event term (0.4 to 2.9 more). Doubling the steroid dose yielded opposite effects on flare-ups in the two trials. ParticleGAN failed the external prediction test for dose selection. [Randomized trials](https://pubmed.ncbi.nlm.nih.gov/24429127/) · [Pooled differences](pooled_differences.csv) · [US prescribing information](https://gskpro.com/content/dam/global/hcpportal/en_US/Prescribing_Information/Breo_Ellipta/pdf/BREO-ELLIPTA-PI-PIL-IFU.PDF)

## What does the randomized comparison establish?

Participants had at least ten pack-years of smoking, post-bronchodilator FEV₁ at most 70% predicted and at least one moderate or severe exacerbation in the preceding year. All received fluticasone propionate/salmeterol during a four-week run-in. Randomization therefore included steroid withdrawal in those assigned to vilanterol alone. Each trial followed participants for up to 52 weeks. The event counts describe what was recorded on treatment. At 100/25 versus vilanterol alone, 91/403 versus 115/409 in trial 1 and 112/403 versus 125/409 in trial 2 did not complete the study. [First trial](https://clinicaltrials.gov/study/NCT01009463?tab=results) · [Second trial](https://clinicaltrials.gov/study/NCT01017952?tab=results)

| Recorded outcome | Trial 1, VI / FF 100 / FF 200 | Trial 2, VI / FF 100 / FF 200 |
| --- | --- | --- |
| At least one moderate or severe flare-up | 202/409 · 160/403 · 178/402 | 197/409 · 177/403 · 160/409 |
| Adjusted flare-ups per patient-year | 1.05 · 0.70 · 0.90 | 1.14 · 0.90 · 0.79 |
| Serious pneumonia, exact event term | 2/409 · 9/403 · 12/402 | 6/409 · 12/403 · 9/409 |
| Any serious adverse event | 60/409 · 56/403 · 63/402 | 66/409 · 67/403 · 61/409 |

All groups received VI 25 µg. The trials also tested FF 50 µg. At 100 µg, recurrent-event rate ratios versus VI were 0.66 (0.54–0.81) and 0.79 (0.64–0.97). Trial 1's prespecified testing hierarchy stopped when its highest dose comparison missed significance. The 100 µg result there is nominal. Week-52 trough FEV₁ differences at 100 µg were +58 mL (27 to 90) and +24 mL (−8 to 56). An earlier four-week study found +183 mL (87 to 279) for FF/VI 400/25 versus **placebo** on day 29. Its different dose and comparator limit what it says about adding the steroid. [All four doses](clinical_arms.csv) · [Registered rate, time-to-first-event and lung-function contrasts](registered_comparisons.csv) · [Earlier trial, Table 1.2](https://doi.org/10.5061/dryad.7p1r30q5)

![Differences per 100 people in flare-ups and serious pneumonia with 100 versus zero and 200 versus 100 micrograms of fluticasone. The frozen model forecast is shown alongside the two trials and their pooled estimates.](doses.png)

**The higher dose did not give a reproducible additional benefit.** For FF 200 versus 100, trial 1 had 4.6 more people with a flare-up per 100 and trial 2 had 4.8 fewer. The pooled difference was −0.1 per 100 (95% interval −4.9 to +4.7). Individual-trial intervals use the Newcombe method, and pooled intervals assume a common risk difference and use inverse-variance weighting. The US label lists 100/25 for COPD. Across the two trials it reports pneumonia of any severity in 27/818 on VI, 51/806 on 100/25 and 55/811 on 200/25. Fatal pneumonia occurred in zero, one and seven respectively. Those small fatal-event counts leave considerable uncertainty. [Trial differences](trial_differences.csv) · [US label, sections 2.1 and 5.5](https://gskpro.com/content/dam/global/hcpportal/en_US/Prescribing_Information/Breo_Ellipta/pdf/BREO-ELLIPTA-PI-PIL-IFU.PDF)

The registry omits the individual overlap between flare-ups and serious pneumonia. Allowing every possible overlap, **100/25 increased the recorded proportion free of both events** by 7.5–10.2 points in trial 1 and 1.3–5.7 points in trial 2 versus VI. The corresponding bounds for 200 versus 100 were −7.6 to −2.3 and +2.6 to +7.8. These are bounds for the observed samples. Sampling uncertainty, events after withdrawal, other harms and how patients value the two outcomes require separate consideration. [Bounds from the randomized arm counts](event_free_bounds.csv)

## Did the model anticipate the second trial?

We trained separate ParticleGAN 0.16.2 models of dose and each binary endpoint on the 1,622-person trial. The registry supplies an exact two-way frequency table for each endpoint. Expanding each table preserves its counts without pairing the two outcomes in an invented person. We froze all eight dose–endpoint probabilities before opening the numerical results for the 1,633-person replicate. The published direction of its recurrent-event findings was known. [Frozen protocol](https://github.com/difflabai/copd-perturb-gan/commit/25ed2bbc504b5910c31813b20020232347f04f18) · [Forecasts and weights before scoring](https://github.com/difflabai/copd-perturb-gan/commit/5f8c32ea331602c4ef5b36a8cfa3bc26d1eb0aa7)

| Mean absolute risk error across four held doses, percentage points | Flare-up | Serious pneumonia |
| --- | ---: | ---: |
| ParticleGAN plus trial counts | 14.00 | 1.18 |
| Logistic regression on trial counts | 2.06 | 0.48 |
| Same dose in trial 1 | 3.02 | 0.76 |
| Pool the three steroid doses | 2.64 | 0.51 |
| Constant trial 1 risk | 3.30 | 0.46 |

For 100/25 versus VI alone, ParticleGAN predicted 4.6 **more** people per 100 with a flare-up. The replicate had 4.2 **fewer**. Real-only regression predicted 5.9 fewer. Participant-weighted Brier error for flare-ups was 0.2784 versus 0.2465 for regression, and 0.02226 versus 0.02215 for serious pneumonia. The model missed both advancement thresholds. [Held scores](held_scores.csv) · [Frozen and observed risk differences](held_contrasts.csv)

The generated draws explain part of the error. Across both primary seeds at 3,000 updates, all 8,192 flare-up draws landed in the two middle-dose categories and all 5,834 draws at 50 µg carried an event. For serious pneumonia none of the 8,192 generated draws carried an event. The original observed counts still contributed half the weight in each logistic fit. At 750, 1,500 and 3,000 updates, mean absolute flare-up risk error was 17.0, 9.5 and 14.0 points. Fresh draws gave 14.0. These data support the observed randomized comparisons for treatment decisions. They supply no patient-level prediction of who benefits. [Generated counts by dose, seed, setting and checkpoint](generated_counts.csv) · [All arm probabilities](held_risks.csv)

## Which patients do these results describe?

A post hoc analysis of the same two trials found 0.91 versus 1.28 exacerbations per year with any FF dose plus VI versus VI alone among patients with baseline blood eosinophils ≥2%, and 0.79 versus 0.89 below 2%. That comparison pooled doses. It does not establish which individual needs a higher dose. In the separate SUMMIT population with moderate airflow limitation and increased cardiovascular risk, reported pneumonia rates on 100/25 and VI were 3.95 and 2.77 events per 100 treatment-years. The replicate trials' pneumonia audit linked current smoking, prior pneumonia, BMI below 25 and severe airflow limitation to increased risk. These observations support studying the standard strength in people with substantial exacerbation risk while evaluating pneumonia explicitly. [Eosinophil subgroup analysis](https://pubmed.ncbi.nlm.nih.gov/25878028/) · [Pneumonia ascertainment](https://pubmed.ncbi.nlm.nih.gov/25490706/) · [SUMMIT pneumonia analysis](https://pubmed.ncbi.nlm.nih.gov/28947039/)

## Reproduce

From the repository root, install the [pinned dependencies](../home_high_flow/requirements.txt). The fitter verifies the published wheel and the byte-identical [ALZ Unified v17 settings](../replication_priorities/inputs/formulation.json). The commands verify the archived arrays, forecasts and scores by default. Registry JSON is checked by a canonical digest, so transport whitespace does not affect verification.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/fluticasone_dose/fit.py /tmp/ff-dose --jobs 8
python -B research/fluticasone_dose/predict.py /tmp/ff-dose
python -B research/fluticasone_dose/score.py /tmp/ff-dose
python -B research/fluticasone_dose/diagnose.py
python -B research/fluticasone_dose/figure.py /tmp/ff-dose/doses.png
```
