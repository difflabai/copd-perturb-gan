# What can trials tell us about the gaps in our COPD search?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**The small losartan result did not hold up.** The larger trial found no slowing of emphysema. Simvastatin did not reduce flare-ups in the large trial we found. These findings apply to the questions and populations below.

## Two checks that change the next decision

| Drug and question | What we found | What to do with the lead |
| --- | --- | --- |
| **Losartan** for emphysema progression | The [pilot](https://clinicaltrials.gov/study/NCT00720226?tab=results) reported a smaller increase in damaged lung on scans. The [larger study](https://clinicaltrials.gov/study/NCT02696564?tab=results) did not. | Set aside the claim that it slows emphysema in this population. |
| **Simvastatin** to prevent flare-ups | In [STATCOPE](https://clinicaltrials.gov/study/NCT01061671?tab=results), rates were 1.36 and 1.39 flare-ups per person per year with simvastatin and placebo. The [paper](https://pubmed.ncbi.nlm.nih.gov/24836125/) found no clear reduction. | Set aside this proposed use in similar patients. The trial excluded people with a separate reason to take a statin. |

Both trials enrolled people with a smoking history. Neither result answers whether these drugs are useful for their other indications.

### Why the second scan study matters

Both studies measured the share of lung with very low density on a CT scan. A larger increase means **more** emphysema. The first study reported results for just 43 of 106 participants, restricted to people with 5–35% emphysema on the starting scan. The second used that range for entry.

| Study | Losartan | Placebo | Difference in percentage points |
| --- | ---: | ---: | ---: |
| Pilot, 12 months | −0.32, 23 people | +2.18, 20 people | −2.50, simple difference. Reported p = 0.06 |
| LEEP, 48 weeks | +1.35, 94 people | +0.66, 99 people | +0.69, adjusted 95% interval −0.21 to +1.58 |

The larger study’s interval covers no effect and excludes a benefit as large as the pilot estimate. The [LEEP paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9799269/) gives the adjusted difference. Its upper limit for the losartan group alone differs by 0.01 from the registry. We did not pool the studies or infer repair from a scan. See [serious events by group](harms.csv). In LEEP 18 of 108 people on losartan and 25 of 112 on placebo reported at least one. In STATCOPE the counts were 178 of 433 and 190 of 452. These counts do not establish causation or comparable safety.

### What else did the new names buy us?

* [Sertraline](https://clinicaltrials.gov/study/NCT02813447?tab=results) was compared with placebo during rehabilitation. Entry allowed COPD or interstitial lung disease. Walking data came from only one treated participant and five controls, and breathlessness data from three and four. There is no reliable answer here.
* [Iloprost](https://clinicaltrials.gov/study/NCT01437878?tab=results) enrolled just two people. Neither group had an endurance result.
* [Moxifloxacin](https://clinicaltrials.gov/study/NCT01658020?tab=results) was compared with another antibiotic during a flare. [Tobramycin](https://clinicaltrials.gov/study/NCT00097773?tab=results) was tested on different schedules in children with cystic fibrosis. Neither comparison answers the long-term question for smoking-related COPD.

### How a combination inhaler gives us two comparisons

In [one study](https://clinicaltrials.gov/study/NCT02465567?tab=results), all three groups of interest received formoterol. Compare the three-drug inhaler with the same inhaler minus **budesonide** to study that addition. Compare it with the same inhaler minus **glycopyrronium** to study the other addition. Both comparisons share a group. This is one trial, and combination results apply to that treatment background. The [earlier review](../clinical_overlap/README.md) covers ivacaftor, glycopyrronium and other medicines in detail.

None of the 41 [lab follow-ups](../common_levels/measurements.csv) appeared in this trial search. That says nothing about other studies or clinical usefulness.

## How many can we compare?

**14 of the 363 medicines with incomplete lab data** have at least one trial here with comparable groups. For **3** of those medicines, the earlier search had no such trial record. A trial may measure a different condition, a side effect or a marker. These counts describe available comparisons, regardless of what happened. They do not change the lab results.

| What we checked | Number |
| --- | ---: |
| Records returned by the condition search | 493 |
| Earlier medicine–trial links plus new links | 129 + 60 |
| Distinct trials after matching | 148 |
| Medicines mentioned, including combinations | 19 |
| Comparisons with a measured result for both groups | 65, including 23 additions to a common treatment |
| Distinct trials with such a comparison | 62 |
| Distinct medicines with such a comparison, across the whole list | 15 of 529 |

**Can these trials tell us which model picked better drugs?** Too few picks have comparable evidence. Of 97 different medicines in any of the original top tens, 6 had a comparison. ParticleGAN’s original ten had 0, its repeat had 1, the CellGemma drug representation had 1 and chemical fingerprints had 1. These models predicted a change in gene activity. A trial of a different outcome cannot validate that prediction. [All 33 lists](coverage.csv)

[Find a medicine and its studies](GUIDE.md) · [All comparisons and exclusions](comparisons.csv) · [How to reproduce the search](REPLAY.md) · [Earlier patient evidence](../clinical_overlap/README.md)

Data from [ClinicalTrials.gov](https://clinicaltrials.gov/), processed 15 December 2026. We selected and summarized records. See [data changes and limitations](REPLAY.md) and follow trial links for updates. This research does not guide individual treatment.
