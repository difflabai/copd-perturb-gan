# Does the AZD1981 signal support another COPD study?

**Deprioritize a repeat of the same four-week treatment in similar patients.** The [original trial](https://doi.org/10.1016/j.rmed.2013.06.006) reported a difference of −2.7 metres on the six-minute walk test with a 95% interval from −20 to +15 m. The lung-function and overall health-status estimates were close to zero. This is a clinical check on a drug that also affected cell counts in a [different research program](https://github.com/difflabai/alz-perturb-gan/blob/98b6efd/research/treatment/glia/azd1981/PROTOCOL.md). Those experiments address separate indications.

## What did the trial resolve?

[NCT00690482](https://clinicaltrials.gov/study/NCT00690482?tab=results) compared AZD1981 with placebo in moderate to severe COPD. The publication describes 1,000 mg twice daily, for four weeks. Participants were current or former smokers with at least ten pack-years, post-bronchodilator FEV1 30–80% predicted and FEV1/FVC below 70%. Of the 117 analyzed, the report lists 54 previous, four occasional and 59 habitual smokers. Mean smoking histories were 35 and 36 pack-years. Time since quitting and separate effects by smoking status are unavailable here. The enrolled population, short window and treatment burden matter.

| Endpoint | AZD1981 vs placebo as reported | 95% interval | Favorable benchmark |
| --- | ---: | ---: | ---: |
| Pre-bronchodilator FEV1 | −15 mL | −100 to +70 | +100 mL |
| Clinical COPD Questionnaire | +0.042 | −0.21 to +0.30 | −0.4 |
| Six-minute walk | −2.7 m | −20 to +15 | +25 m |
| Daily breathing symptom score | −0.082 | −0.239 to +0.075 | Lower is better |

The intervals exclude these particular favorable benchmarks for the average contrast. Smaller benefits remain possible. Benchmarks for [FEV1](https://pubmed.ncbi.nlm.nih.gov/17136971/), [CCQ](https://pubmed.ncbi.nlm.nih.gov/16603063/) and [walking](https://pubmed.ncbi.nlm.nih.gov/20159125/) are scales for interpretation. A group effect below one of them cannot identify a patient who would or would not respond. The trial cannot determine long-term loss of function or structural repair.

## Reconcile the denominators and measurements

- **118 allocated, 117 analyzed, 111 completed.** Of 61 vs 57 allocated, 57 vs 54 completed. A placebo participant withdrew consent at randomization. There are 60 vs 55 FEV1 observations and 59 vs 55 CCQ observations. The register permits the last post-dose measurement when the scheduled one was missing.
- **Registry means and paper estimates differ slightly.** Subtracting group mean changes gives −4 mL and +0.041 CCQ points. The publication includes baseline adjustment. We did not try to replicate the adjusted estimates from aggregate data. The register reports full ranges, which cannot be used as standard errors. The walk result comes from the published Table 2. It is absent from the posted registry outcomes.
- **Missing values.** Filling all missing changes in opposite directions at the pooled observed extremes yields registry-mean differences from −43 to +37 mL for FEV1 and −0.079 to +0.159 for CCQ. Even allowing each missing CCQ change the full possible −6 to +6 range gives −0.368 to +0.446. These ranges address absent rows only. They omit sampling error, measurement time differences and bias in the reported measurements. [Contrasts and all four diary symptoms](contrasts.csv)
- **Tolerability.** At least one adverse event was recorded for 20/61 vs 18/56 people. The difference was +0.6 percentage points (95% Newcombe interval −16.1 to +17.1). Two vs one discontinued for adverse events and zero vs one had a serious event. This small study cannot establish safety. A [separate interaction study](https://doi.org/10.1111/bcp.13102) found higher S-warfarin exposure on AZD1981. Avoid projecting its magnitude onto this trial. [Rates and uncertainty](harms.csv)

## Replay

Use the [pinned Python environment](../requirements.txt). Keep the public registry file outside the checkout. The code validates the study and file hash and uses study-arm identifiers. Publication estimates are transcribed from the main text and Table 2. The [cross-project plan](https://github.com/difflabai/alz-perturb-gan/blob/506bd51/research/treatment/glia/azd1981/PROTOCOL.md) records that the co-primary results were known. Missing-row checks are exploratory.

```sh
cd research/treatment/crth2
mkdir -p "$AZ"
curl -fsSL https://clinicaltrials.gov/api/v2/studies/NCT00690482 -o "$AZ/NCT00690482.json"
python -B registry_trial.py "$AZ"
python -B -m unittest test_trial
```

Add `--write` to replace the generated summaries. The clinical data have no matched airway RNA or prespecified subgroup forecasts. These results test the treatment question directly.
