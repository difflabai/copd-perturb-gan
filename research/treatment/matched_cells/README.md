# Can other cells fill in missing lung tests?

**Other cells helped us rank the COPD drugs. None of 221 passed the gene test.** The new data helped both ParticleGAN runs. A simple model worked about as well.

[Back to the search](https://difflabai.github.io/copd-perturb-gan/#matched-cells) · [Every medicine](gaps.csv) · [What we hid](outcomes.csv) · [All 52 rankings](results.csv)

![Of 221 medicines, 0 passed the gene test, 33 had distinct growth readings with no warning, and none met both conditions.](../../../docs/matched-cells.svg)

Each row shows a separate question about the same 221 medicines. For 33, we found two distinct growth readings without a nearby warning. Only seven of those pairs also fit the blood estimate.

## Which medicines are worth another test?

For baricitinib and nevirapine we could get close to both planned levels in other cells. We still need readings at those levels in the lung cells. Even a clear result would leave breathing and daily activity untested. Lung function, breathlessness and activity after smoking damage remain unmeasured. Check a result in independent donors at credible airway exposure before moving beyond a lab comparison.

## Could we borrow a missing result?

We found the same medicine at **two exact levels** in at least three other cell lines for **59 of 359 missing comparisons**, using the earlier blood limits. Across 298 medicine and cell line pairs, no line cleared the gene threshold on every reading. This does not settle any missing result in A549 lung cancer cells. The controls below show why.

There were **no exact matches** for our 11 plans. We found approximate pairs for baricitinib in seven lines and nevirapine in four. None cleared the gene threshold across repeats. None of the 59 matches within blood estimates could resolve a difference between the earlier lists.

## What happened when we hid known results?

We picked two lower levels by the availability of repeats. They could be above the blood estimate. 45 of 221 pairs fit that estimate. Each method picked ten drugs from the same 221 in 196 chemical families. **Right direction** means all four readings moved the way we hoped. **Gene hits** also had to exceed the size fixed in advance. The last column measures how well the full ranking matched the hidden results, from −1 for opposite order to +1 for the same order.

| How we picked ten | Right direction | Gene hits | Hits within blood estimate | Rank correlation |
|---|---:|---:|---:|---:|
| Middle reading across lines | 8 | 0 | 0 | 0.26 |
| Fit to saved scores | 3 | 0 | 0 | 0.01 |
| Fit to new readings | 8 | 0 | 0 | 0.34 |
| Fit to both | 6 | 0 | 0 | 0.31 |
| ParticleGAN, run 1 | 8 | 0 | 0 | 0.33 |
| ParticleGAN, run 2 | 7 | 0 | 0 | 0.26 |
| CellGemma drug description | 1 | 0 | 0 | 0.12 |
| Linked networks with generated cells | 4 | 0 | 0 | 0.05 |

The two ParticleGAN runs ranked the hidden results better with the new readings. Their rank correlations rose from 0.05 to 0.33 and from 0.03 to 0.26. Paired gains were +0.28 (95% interval +0.11 to +0.46) and +0.23 (+0.12 to +0.35) when we kept the same weights and turned the new inputs back on. A simple fit to the new readings alone reached 0.34. The top ten from the median shared nine and eight places with the two ParticleGAN lists. We have no positive examples here to show whether any of them can find a hit.

Trametinib had the highest minimum at 0.077. It still fell short of 0.112. An all-negative rule would correctly call every threshold result. No method can earn credit for finding a positive here.

We also tried using the middle result from other cell lines to call each drug directly. It predicted zero hits and there were no hits to find. After removing source projects that also tested the target cells, only **17** comparable drugs remained, and the correlation for the middle reading went from 0.26 to 0.01. The smaller set also contains different drugs. We can’t attribute the change to shared experiments alone.

## How did we recover growth comparisons?

One nearby test can be the closest to **both** gene concentrations. We caught this while reviewing the results. We checked all drugs again with the [same two-reading rule used for planning](../growth_panels/REPLAY.md). We kept the gene results, choices and original screen unchanged.

| Counting drugs with growth readings at two levels | Drugs |
|---|---:|
| Looked clear with the nearest readings | 72 |
| Remove uses of a single reading twice | −62 |
| Remove drugs with a nearby warning | −3 |
| Recover with two distinct readings and no warning | +26 |
| **Usable growth comparisons** | **33** |
| Of these, supported by at least two screens | 4 |
| Of the 33, within the earlier blood estimate | 7 |

These are growth comparisons in laboratory cell lines. The readings can be close to the tested levels without matching them exactly. They cannot establish tolerable exposure or safety in people.

[Growth matches](growth.csv.gz) · [Nearby warnings](warnings.csv.gz) · [Paired differences](paired.csv) · [Overlap across projects](support.csv) · [Frozen rules](PLAN.md) · [Reproduce this check](REPLAY.md)
