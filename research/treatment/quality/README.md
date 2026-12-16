# Which COPD results have repeat measurements?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**122 of the 166 medicines still fell short with repeated measurements.** That includes 115 at the original levels and 7 at other measured levels. **44** need more data to repeat the full comparison.

For six of those 44, one level already has a repeated gene result that fell short. Repeating only its partner cannot make that original pair pass. All 44 still need more measurements for a complete comparison.

[Check each medicine](https://difflabai.github.io/copd-perturb-gan/#repeats) · [All repeat counts](quality.csv) · [Original results](../clinical_levels/README.md)

## What do we mean by a repeat?

The original screen used combined gene readings that passed the source’s checks. We went back to 16,161 sample records behind 6,550 profiles in A549 lung cancer cells, including rejected profiles. We asked for a passing sample on **two different lab plates at each drug level**. That tests how much evidence supports a comparison. A quality flag cannot tell us whether individual wells changed in the same direction.

| What happened to the 166 medicines that fell short? | Medicines |
|---|---:|
| Two plates at each original level | 115 |
| Two plates at other measured levels, still fell short | 7 |
| Could no longer check both levels | 44 |

We kept the original cell type, 24-hour time, blood estimates and thresholds. For the second row, we removed concentrations without repeat measurements and applied the same selection rule across every exposure estimate. The measured reference and the ParticleGAN reference gave the same conclusions. See [the selected levels](windows.csv).

**Which gaps would take the least work to check?** Acyclovir, bortezomib, momelotinib, probenecid, topiramate and valsartan each need one level repeated. In each case the other level already missed the target with two plates. Filling just the missing result cannot make that fixed pair pass. The 44 incomplete comparisons lack repeats at 84 distinct medicine and level combinations in total.

Stricter versions give different counts. Requiring two passing plates in **each contributing profile** kept 113 of the 166 original comparisons. Requiring two passing plates at each level **and no failing sample** kept 63. These are sensitivity checks. We have the combined gene measurements and the flags for individual samples. We cannot subtract a failed sample from a combined score.

## Can we recover an incomplete test?

For 53 incomplete comparisons the lab tried two sufficiently separated levels in range. Only 28 had even **one** passing sample at both levels. None had two passing plates at each level. Of 314 profiles for the 53 comparisons, 285 failed the combined check. Of 581 samples in those rejected profiles, 107 passed individually. 467 of the 474 failed samples were flagged for variable bead counts. No failed profile contained two passing plates. The flags cannot supply gene measurements.

Even allowing a factor of 1.25 between readings within each level recovered no pairs. In four cases, allowing levels up to 1.5 times apart would supply two plates in each band. The four were famciclovir, flavoxate, orlistat and penciclovir. We cannot assume a common effect over that range. Two of the four already had a higher reading that fell short.

Cladribine and ketoprofen were the only two of those 28 on the list of 41 proposed comparisons. Neither had a usable well at the missing level. Five planned readings had a nearby passing sample. None had a second one at the same level. Across all 41 [follow-up plans](../common_levels/measurements.csv) there were 82 missing gene readings. A passing sample existed at **none** of those exact levels. Only 5 had one within a factor of 1.25.

Of 51 [higher readings that missed the gene target](../first_result/partial.csv), **41** had at least two passing plates. Among the 28 possible pairs with one passing well each, 3 cover disagreements between the original rankings. No ranking receives credit for missing readings.

## Did the models save work?

Among the 71 repeated pairs with predictions for both levels, testing the lower level first would have avoided 64 second tests. ParticleGAN 0.18.1 would have avoided 66, a linear model 66 and the CellGemma drug model 64. All these medicines fell short in the original test. We cannot estimate how many promising medicines a method would identify from this comparison.

[All methods](order.csv) · [Plan recorded before comparing methods](https://github.com/difflabai/copd-perturb-gan/commit/cf9700e6bbbe12f495db037628e6990eadb0b33d) · [Reproduce the audit](REPLAY.md)

These are technical repeats in one cell line. They add no participants. The comparison cannot establish breathing, activity or preservation of lung function.
