# Scheduling outpatient pulmonary rehabilitation after a COPD admission

Offering the same programme sooner helped more people start and finish it in two hospitals. Gentofte also found faster recovery of walking capacity over the first two months. For a service with early outpatient places, these results support making a prompt offer and tracking who actually attends. They give little reason to expect a reduction in one-year admissions simply from moving the appointment forward. The American Thoracic Society recommends pulmonary rehabilitation after hospitalisation for a COPD exacerbation. Its supporting comparison is largely with usual care. The trials below address the narrower decision of early versus delayed access to rehabilitation. [ATS guideline](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449064/) · [Analysis protocol](protocol.md)

## Where did earlier scheduling make a difference?

| Trial and offer | Started | Completed by the study definition | Completion among starters |
|---|---:|---:|---:|
| Gentofte, within 2 weeks | 58/70 (83%) | 39/70 (56%) | 39/58 (67%) |
| Gentofte, referred at 2 months | 32/61 (52%) | 21/61 (34%) | 21/32 (66%) |
| Leicester, within 4 weeks | 22/24 (92%) | 14/24 (58%) | 14/22 (64%) |
| Leicester, after a 7-week wait | 6/12 (50%) | 3/12 (25%) | 3/6 (50%) |

In Gentofte, the earlier offer yielded **21.3 additional adherent participants per 100 analysed** (95% CI 4.2 to 36.6). The difference in starting was 30.4 points (14.5 to 44.6). We used the reported counts throughout. The paper labels 32/61 as 53%, while the fraction is 52.46%. Once people started, 67% and 66% attended more than 75% of sessions. In Leicester, the earlier offer yielded **33.3 additional completers per 100 assigned** (95% CI −1.0 to 56.9). The difference in starting was 41.7 points (11.5 to 67.0). Both estimates of additional completions clear the operational target of ten per 100, but neither confidence interval establishes a gain that large. The Leicester flowchart identifies completers at discharge without specifying a minimum attendance fraction. Conditioning on starting selects different people under the two schedules. [Gentofte results and flow diagram](https://pmc.ncbi.nlm.nih.gov/articles/PMC7024764/) · [Leicester flow and programme timing](https://pmc.ncbi.nlm.nih.gov/articles/PMC6100167/)

The Danish programme offered seven weeks of supervised exercise twice weekly plus education. Early starters first attended a median of nine days after discharge. Transport was arranged without charge. Participants had to be able to walk 10 m independently, with an aid if needed, and return to their own residence. Of the 131 analysed, 125 were current or former smokers, with mean exposure of 41 and 44 pack-years and mean FEV1 of 40% and 44% predicted in the early and delayed groups. Leicester ran the same six-week exercise and education course in both groups. Patients had already attended an outpatient assessment. Only 36 of 57 referred people enrolled, against a recruitment target of 120. Mean FEV1 was 51% and 52% predicted. The report gives no arm-level smoking history. Neither study establishes how cessation modifies the timing effect. [Gentofte methods and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7024764/) · [Leicester methods and Tables 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6100167/)

### Who was left out of the Danish denominator?

Of 697 people screened, 150 allocation records were randomised (76 early, 74 delayed). Six early and 13 delayed records were excluded. Figure 2 attributes these to asthma or normal spirometry (4 and 6), entering another rehabilitation programme (1 and 7), and one duplicate allocation in the early arm. Even assigning all 13 missing delayed records a completion and none of the six early records gives a difference of +5.4 per 100 allocation records. The opposite extreme gives +30.8. Removing the recorded duplicate first gives +6.1 to +30.3. These ranges show what missing statuses could change in this sample. Sampling uncertainty is additional. Attending another service is relevant to what a health system accomplished, but its completion status was unreported. [Gentofte Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7024764/#F2) · [Counts](sources/gentofte.json) · [Computed contrasts](results.json)

## What changed for patients?

| Gentofte early minus delayed | At 2 months (95% CI) | At 6 months (95% CI) |
|---|---:|---:|
| Incremental shuttle walk distance, metres | +33.9 (+4.2 to +63.7) | +17.7 (−13.3 to +48.7) |
| COPD Assessment Test, lower is better | −1.4 (−3.4 to +0.6) | −1.4 (−3.5 to +0.6) |

The mean two-month walking gains were 72.4 and 38.5 m. The between-group difference was below the 47.5 m threshold used by the investigators, and their difference in responder proportions was inconclusive (p=0.07). Six-month estimates were compatible with either schedule doing better. Mixed models assumed missing functional assessments were missing at random. By one year, 41/70 versus 36/61 people had at least one readmission and 9/70 versus 6/61 died. The adjusted readmission hazard ratio accounting for competing death was 0.79 (95% CI 0.47 to 1.23). Leicester’s paired walking data included only three delayed completers. The studies provide no reliable estimate of the effect on everyday activity or exercise-related adverse events. [Gentofte Tables 1–2 and primary outcome](https://pmc.ncbi.nlm.nih.gov/articles/PMC7024764/) · [Leicester Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6100167/)

The Swiss trial compared starting within two weeks of an exacerbation with starting at six months. It included exacerbations initially treated inside or outside hospital and allowed inpatient rehabilitation followed by outpatient exercise. Of 19 and 17 assigned, 15 and 13 began some rehabilitation, including three delayed-arm participants who started early. The paper describes interruptions and programme changes without an unambiguous outpatient completion count. Mean prior smoking exposure was 59 and 58 pack-years. Over 18 months, exacerbations requiring systemic steroids or antibiotics averaged 2.61 and 2.77 per participant (adjusted rate ratio 0.83, 95% CI 0.43 to 1.63). Two people died in each group. In a separate trial of chronic respiratory disease, the Greening programme began during the acute admission and was associated with higher one-year mortality. That intervention differed in setting, population and supervision from an outpatient offer after discharge. [Swiss trial, pp. 502–503](https://doi.org/10.1159/000329884) · [Greening trial](https://www.bmj.com/content/349/bmj.g4315)

## Can one hospital predict completions at the other?

| Held-out hospital | Observed extra completions per 100 early offers | ParticleGAN at offer | Source arm rates at offer | ParticleGAN after local starts were known | Pooled source completion among starters, applied to local starts |
|---|---:|---:|---:|---:|---:|
| Gentofte | +21.3 | +20.9 | +33.3 | +17.5 | +18.5 |
| Leicester | +33.3 | +0.01 | +21.3 | +27.4 | +27.8 |

The model trained in Leicester came within half a percentage point of Gentofte’s observed difference. In reverse, it assigned almost the same chance of completion to both schedules. Across the two tests, transferring the other hospital’s arm-specific rates gave lower probability error at offer (mean Brier loss 0.2347) than primary ParticleGAN (0.2438), the challenger (0.2436) or the pooled rate (0.2489). The primary model’s mean absolute error in the timing difference was 16.9 percentage points versus 12.0 for arm-specific rates. One accurate transfer did not establish a portable advantage. [Frozen fits](fits/) · [All study scores](results.json)

Knowing how many people showed up changes what a service can predict. The later analysis multiplied each arm’s observed number of starters by an independently estimated completion rate among starters. Even using a single source completion rate for both arms brought mean absolute error in the final timing difference to 4.2 points. Primary ParticleGAN’s error was 4.9 points. The respective mean Brier losses among starters were 0.2339 and 0.2356. These forecasts become available after intake. They describe group totals, and the two settings provide little evidence about performance in a third hospital. No individual treatment selection or claim about the effects of attending a session follows from them. [Forecasts by stage](results.json)

## Reproduction

The [protocol](protocol.md) identifies what was already visible at screening and when the secondary analysis was specified. Both ALZ Unified v17 variants used ParticleGAN 0.16.2, 3,000 updates, seeds 22 and 251, and 4,096 binary draws per arm and seed. Training uses actual source counts in each arm. For each stage the other hospital supplies all training rows. The synthetic draws do not add patients. Each saved fit identifies the hash of its source and the ALZ formulation. The [weights](weights/) contain the final generator, critic and prior states. Programme adoption and smoking-specific response cannot be forecast from two arm totals.

The six [source records](sources/files.json) link to the original publications, figures and schedules. Gentofte’s Figure 2 and results paragraph supply the exclusions and attendance counts. Leicester’s Figure 1 separately counts allocated, received and completed treatment. Figure 2 distinguishes the delayed group’s week-11 entry from its week-18 discharge. Table 2 confirms the number assessed after completing each programme. The Swiss article’s Figure 1 and results section give different counts of early inpatient starters who missed outpatient follow-up (four versus three). Neither provides a count of outpatient completers in each randomised arm. The Zurich repository regenerates the PDF wrapper, so source verification compares the full publisher article text after the repository cover. [Gentofte trial](https://doi.org/10.1183/23120541.00173-2019) · [Leicester trial](https://doi.org/10.1177/1479972318757469) · [Swiss repository copy](https://doi.org/10.5167/uzh-61158)

From the repository root, use the [pinned CPU environment](../replication_priorities/risk_readout/requirements.txt) and Poppler’s pdftotext. The following commands verify the source downloads, refit all 16 models against their saved outputs, and recompute the study contrasts and scores.

```sh
study=research/rehabilitation_timing
python -B "$study/check_sources.py" || exit 1
for hospital in gentofte leicester; do
  for stage in offer start; do
    for setting in primary challenger; do
      for seed in 22 251; do
        python -B "$study/fit.py" "$hospital" "$stage" "$setting" "$seed" || exit 1
      done
    done
  done
done
python -B "$study/evaluate.py" && python -B research/build.py --check
```
