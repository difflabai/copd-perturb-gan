# What did the missing blood studies change for COPD?

**We could check benzydamine. It fell short.** A small study gave us a blood level to compare with the lab tests. Both gene readings missed the target. Each needs a repeat.

We can now assess **170 of 529** medicines. All 170 fell short. We still need data for **359**. We can also check five of those 359 under some study conditions.

The question is whether two tests in cells used levels people could reach. Only some of the drug in blood is free. The rest is bound to proteins. If every lab level is above even the total in blood, a better measurement of the free share won’t rescue those tests.

## Where did we fill in a blank?

We found measured peaks for **8 of 63** medicines without a usable blood estimate. 55 still lack one. The three levels in range gave us a comparison for benzydamine. Neither of the two selected readings moved gene activity far enough in either analysis. The original samples came from one plate at each level. Repeats would help check the result.

[Five volunteers](https://doi.org/10.1002/bdd.2510120702) had a mean peak of 35 ng/mL after rinsing with benzydamine. One person was excluded from this summary. With [less than 20% binding](https://www.medicines.org.uk/emc/product/102777/smpc), that gives roughly 0.090 to 0.113 µM free in blood. We used 0.0285 and 0.0855 µM. The individual samples also missed. This tells us nothing about local exposure in damaged airways or how people breathe.

For danazol, dicyclomine, megestrol acetate, phenylephrine and tazarotene, **every reading was too high**. Metaxalone had only one reading. Procarbazine would need at least 3.95% free at the reported peak for a pair to fit. Even then, no available pair met both checks.

**Dicyclomine was a ParticleGAN pick.** Its measured blood level tells us to look for lower lab tests. It gives us no new evidence of benefit.

[See the studies and product matches](bounds.csv) · [What changed for each medicine](updates.csv) · [All results](current.csv)

## When does a different study make a comparison possible?

We checked 91 group summaries for 11 medicines where we already had a blood estimate. Two readings fit for 5 medicines under some conditions. The gene change fell short in both the direct comparison and ParticleGAN whenever a pair fit. **No medicine had a pair across the full range of studies.** These stay in the incomplete count.

| Medicine | Pair fits across all binding estimates in at least one group? | Two plates at each level in at least one pair? | Gene result |
| --- | --- | --- | --- |
| Melatonin | Yes | Yes | Fell short |
| Rizatriptan | Yes | Yes | Fell short |
| Ruxolitinib | Yes | No | Fell short |
| Terbinafine | Only for some binding estimates | Yes | Fell short |
| Vandetanib | Yes | Yes | Fell short |

Columns can refer to different groups. Repeated plates can check a measurement error. They do not add more people. The blood studies used different forms, schedules and populations. The highest measurement is no guarantee of safe or typical exposure, or of the amount that reaches the affected tissue.

[Every study group and result](alternatives.csv) · [How we checked sources](REPLAY.md) · [What we could measure next](../missing_levels/README.md) · [Back to the project](../../../README.md)
