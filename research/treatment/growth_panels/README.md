# Which COPD experiments can we compare now?

**We found two lab levels to test for 14 more medicines.** We still need gene measurements. All 360 previously open comparisons remain open.

| What we found | Medicines |
| --- | ---: |
| Earlier plans with growth data in a second screen at both levels and no nearby warning | 3 |
| Earlier plans missing one or both levels elsewhere, with no nearby warning | 36 |
| Earlier plans we would put on hold | 3 |
| New pairs of levels with growth data | 14 |

**Hold ibrutinib, everolimus and sunitinib.** At least one test near a proposed level gave less than 80% of the untreated signal. Slower growth makes a change in gene activity harder to interpret. This does not tell us whether a drug harms patients.

We matched 194 of 529 medicines to three other screens using their chemical structures. The 53 possible follow-ups left after this check need 106 new gene measurements before repeats. For 8 of the 14 new pairs, the higher level still fits if we halve the original estimate of the free drug peak. None of these comparisons can establish that a medicine helps patients.

[New pairs](proposed.csv) · [Their measurements](proposed_readings.csv) · [Warnings on old pairs](warnings.csv) · [Every medicine](coverage.csv)

### What changes for COPD?

**Tofacitinib has the clearest comparison.** Both NCI assays cover 0.01 and 0.1 µM. A [different lung cell study](../levels/README.md) already tested those levels. Only two of the four gene readings moved in the desired direction. We still lack the original gene test at those levels. The evidence so far is mixed.

**Simvastatin** made the second ParticleGAN top ten. Its two levels are measurable, but our [review of the clinical trial](../direct_trials/README.md) found no reduction in flare-ups. Trifluoperazine appeared on the list generated with ParticleGAN profiles and CellGemma. Neither selection measures a benefit. For cromolyn and prednisone we already have a missed gene target between the two proposed levels.

**Nitazoxanide is on hold.** The [original table](../extended/enrolled.csv) gave a free peak of 1.69 µM. [Human oral data](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e90f98d9-3c9b-4e75-ba18-5517283eadf0) found the breakdown product tizoxanide in plasma, with no detectable parent drug. We kept the historical field for audit only. The parent and the metabolite need separate evidence.

**Earlier results.** All three outside screens raise a warning for belinostat. Midostaurin has only partial coverage at the favorable levels from the [binding review](../media_limits/README.md). Melphalan has growth data at both planned levels, but the choice of levels changes across blood studies. Riluzole needs lower levels in one study.

### Can we trust one study to fill another study’s gaps?

**Only as a way to plan the next measurement.** Across the three diseases, 205 of 593 distinct medicines had data in another growth study. We counted a shared drug and level just once per comparison. The tests used different timings and readouts. The NCI studies also used a second measure that accounts for the number of cells at the start.

| Compared with preferred PRISM | Matched levels | Warning in PRISM only | Warning in other test only | Agreement | Always predict no warning for PRISM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older NCI | 485 | 16 | 53 | 85.7% | 77.6% |
| Newer NCI | 305 | 10 | 39 | 83.9% | 77.7% |
| CTRP | 395 | 18 | 18 | 90.9% | 85.2% |
| Earlier PRISM run | 398 | 2 | 69 | 82.1% | 89.8% |

These columns compare the signal relative to untreated cells at the nearest measured level within a factor of two. Agreement gives each medicine equal weight. Only 398 of 401 repeated levels had data in both PRISM runs. Assuming no warning beat the earlier run at predicting the preferred run. The exact-dose NCI comparisons involved a different mix of levels and gave just 66% agreement for each panel. That is why we keep the source visible and do not substitute a predicted result.

We found 26 additional test pairs across the projects and flagged 10 of the original 99. The remaining 115 plans concern 78 medicines and need 229 cell-specific readings before repeats. Three older plans change with the blood study used. [Project comparisons](benchmark.csv) · [Original plan](PLAN.md) · [Additional checks](AMENDMENT.md) · [Sources and reproduction](REPLAY.md)
