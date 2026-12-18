# Which repeat tests can we set aside?

**136 incomplete comparisons already contain a miss at a level we would keep.** Filling those blanks alone costs 287 more readings. The stricter alternative is to set aside only the 75 with a clear miss on repeated plates at a required level. That saves 130 readings.

[Check the 136](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=skip) · [Only the 75](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=strict) · [Plan](REUSE_PLAN.md) · [Counts](reuse_summary.csv)

| Disease | Had an old reading | Miss if kept | Miss supported by repeats | Full records | At most if we keep all misses |
|---|---:|---:|---:|---:|---:|
| COPD | 83 | 82 | 40 | 930 | 755 |
| Osteoporosis | 47 | 47 | 30 | 422 | 324 |
| Alzheimer’s | 7 | 7 | 5 | 598 | 584 |
| **Total** | **137** | **136** | **75** | **1,950** | **1,663** |

The last two columns count new readings across **552 comparisons**. Each needs two plates at each of two levels. The remaining 158 of the original 710 needed blood or identity checks first and stay separate, including [five with updated blood evidence](EXPOSURE.md).

**For planning we would use the 75 backed by repeat misses.** New results can disagree with a first miss. We [hid the repeats](SINGLE.md) to check how often that happened.

## Why did only one stay open?

We went back to individual lab samples. A drug needs to clear the gene threshold twice at each level. If one result misses, a new reading cannot undo it under this rule.

* For 44 comparisons we already had two levels. **All 44** missed. Finishing those records would take 68 readings.
* For 93 we could keep one level and add another. **92 missed** at the level on file. Completing those 92 would take 219 readings.
* **Bupropion in lung cells** is the exception. One sample cleared both gene thresholds at 0.0411523 µM. It needs a repeat and two readings at a second level. [Only one of six smoking checks](../individual_wells/README.md#why-wed-put-bupropion-aside-for-lung-repair) pointed in the desired direction. This gives little reason to study the drug for lung repair.
* For 415 we lack any usable reading in range. We need four readings per comparison for full records.

That leaves 416 places to start if each new miss ends a test. The best case for workload is 416 new readings if every first result misses. If all pass, the maximum is 1,663. These estimates exclude controls, failed plates, growth checks and functional measurements. They use fixed levels where available and allow an unmeasured partner where needed. The number of plates a lab runs depends on how it groups the drugs.

## Could order, dose or method explain the misses?

There were 422 plate readings at 265 levels across 114 medicines. All 240 choices for which plate comes first at the 83 repeated levels gave a miss on at least one part of the test. We recalculated each remaining group from its gene measurements. No level had two separate plates that both cleared the threshold. Both the direct and ParticleGAN patterns gave the same decision. They use the same samples.

We checked all observed levels in range, including 318 existing pairs. Penicillin G and vandetanib each had one positive plate in the Alzheimer’s screen. Neither repeated. The 75 conservative exclusions require every plate and the combined profile at a required level to miss both gene thresholds. For **55** of the 75, this holds at **every measured level** in range. Those 55 alone account for 110 readings.

A new experiment could disagree. Changing levels could produce a different signal. This result applies only when earlier measurements remain part of the decision. A technical repeat is neither another person nor proof of benefit.

## Is 1,950 really the minimum?

It is the count **at the earlier levels**. If we let the levels change to minimize technical workload, **1,947** readings would suffice. Three records could each reuse a different lower level with a repeat. The lung comparisons are chlorthalidone and ketoprofen. The bone comparison is carbamazepine. All three alternative pairs already include misses. We preserved the earlier numbers and show the alternatives in [the download](../../../docs/comparisons/reuse.csv).

## Why keep the 29 model tests?

Eleven of the 29 have old readings at different levels. Ten of those include misses. No result matches either of the proposed model levels for any of the 29. The other 18 had no reading in range. The 32 growth-supported plans also have no matching target readings. The old results cannot settle the new comparisons. Never add the budgets across these overlapping groups.

[All 552 decisions](../../../docs/comparisons/reuse.csv) · [Each measured level](../../../docs/comparisons/reuse-levels.csv) · [How to rerun](REPLAY.md)
