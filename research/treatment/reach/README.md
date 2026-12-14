# Do any of the measured hits have plausible human exposure?

**No combination of response, known concentration and supporting cell measurements qualified.** Most of the functional hits lack a comparable plasma measurement. That is a coverage problem. Many are still open questions. One apparent RNA hit warranted a [closer look at ciliary transport](diazoxide/README.md). It failed the follow-up checks.

We started from the biological readouts. Prior human use anywhere can clarify exposure. We required no listed indication, country or regulatory approval. This is a descriptive follow-up, including many compounds seen during model development. Only three of the 225 entries in the [family-separated test](../feedback/README.md) had a usable human peak in the reference. We brought back the 194 others so we would not accidentally screen out familiar drugs. These data cannot validate the prediction models.

## What was actually measured in the three cell studies?

| Cell study | Parents | Passed at some level | Comparable plasma record | Known test level ≤ unbound peak | Passed within peak |
|---|---:|---:|---:|---:|---:|
| [Four-day airway growth](https://pubmed.ncbi.nlm.nih.gov/40065746/) | 115 | 11 | 1 | 0 | 0 |
| [Bone formation marker and metabolism](https://www.nature.com/articles/s41598-018-34511-7) | 79 | 35 | 2 | Unknown | Unknown |
| [Rat neurons and supporting cells](https://doi.org/10.1016/j.isci.2024.109454) | 225 | 8 | 34 | 4 | 0 |

* The 11 airway parents include three meeting the growth criterion at both nominal concentrations. [Earlier functional work](../airway/README.md) addresses what that readout misses. We need airway function and tolerable exposure.
* **Exposure correction.** Our first calculation treated the bone model's 3 µM prompt as a reported assay concentration. The methods say that the treatments used manufacturer-recommended concentrations. Individual levels are not provided. We removed that assumption before publication, retained the model input as `prompt_um` and added a regression test. The two drug matches were valproic acid and gemcitabine. Neither passed the combined marker and metabolic criterion at the level tested. A zero count in the [data](cell_counts.csv) for this study means zero *documented* comparisons. All 79 nominal concentrations are unknown.
* Four of 225 neuronal entries had the 1 µM challenge within the compiled unbound peak (olaparib, acetaminophen, norepinephrine and miglustat). None met the joint cell criteria. The same was true of the ten within total peak. Systemic concentrations do not demonstrate active levels in brain. See the [separate review of the eight measured hits](https://github.com/difflabai/alz-perturb-gan/blob/8b497ec/research/treatment/glia/README.md).

## What if we start from measured RNA?

We recovered 15,981 signatures, yielding 12,612 nominal levels for 2,291 drug–cell pairs, and recovered the 443 held measurements at 10 µM. The [reference](https://www.nature.com/articles/s41467-023-40064-9) supplied a usable unbound estimate for 715 pairs. At least one dose was within that estimate for 321 pairs and the second level was available for 231. We counted each drug once per cell system. A hit required both levels to clear the fixed study-specific RNA cutoff. The higher level is the largest at or below the reference, the other the largest no more than half that level.

| System | Pairs | One or more levels within peak | Two levels within peak | Two-level hits | Both growth checks clear |
|---|---:|---:|---:|---:|---:|
| A549, airway proxy | 1,310 | 190 | 137 | 1 | 0 |
| THP1, osteoclast precursor proxy | 519 | 114 | 89 | 1 | 0 |
| Neural progenitors | 462 | 17 | 5 | 0 | 0 |

* **Diazoxide** crossed the A549 threshold at 1.11 and 3.33 µM. Both came from the same project series. No secondary growth pair was available. The [full case](diazoxide/README.md) covers a conflicting series, a primary growth concern and limited human tissue evidence.
* **Gemcitabine** crossed the THP1 RNA threshold at 3.33 and 10 µM. The median growth readout across 466 independent-screen lines was about 8% and 5% of control at the nearest 2.5 and 10 µM anchors. In the separate human stromal study ALP per DNA was 356% of control, while day-14 MTS was 75%. The authors also reported a marker effect in a 46-year-old donor. Different assays, concentrations and exposures preclude a matched comparison. These findings illustrate the risk of interpreting a strong marker alone. [Myelosuppression](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=73ae04d8-38f9-4d3d-b0c2-71d22af1fc86) is an important clinical hazard.
* Relaxing the limit to three times the estimated unbound peak or even to total peak still yielded no two-level RNA hit with adequate growth support. Ignoring exposure altogether gave 62 two-level hits, including four with both growth checks clear. For example gefitinib crossed at 3.33 and 10 µM, above the compiled 0.188 µM free estimate. Unknown exposure, cancer-cell sensitivity and sustained tissue activity remain distinct issues.

All plasma comparisons concern parent compounds with full structure matches. Nominal medium, free plasma peak and sustained active tissue concentration can be very different. A free peak is a feasibility reference. There is no basis for a patient dose or efficacy claim. Continue to prioritize independent functional evidence on [repeat COPD attacks](../acetylcysteine/README.md), fractures and daily function.

[Plan](PROTOCOL.md) · [Replay](REPLAY.md) · [Coverage](matches.csv) · [Cell hits](cell_hits.csv) · [RNA results by limit](rna_counts.csv) · [RNA hits](rna_hits.csv) · [Primary sources and caveats](../mechanisms/DOSE.md)
