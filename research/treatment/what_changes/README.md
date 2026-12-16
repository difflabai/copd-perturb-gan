# What data would change the COPD search?

**The two most useful questions require different measurements.** For 209 of 359 incomplete medicines, a more precise blood estimate alone cannot uncover a pass in the tests we have. No new drug passed. No test here measures breathing, lung function or daily activity.

![359 incomplete medicines. Every eligible pair missed a check for 209. One usable level for 144. A gene result above the blood estimate for 3. Check identity for 3.](../../../docs/missing-tests.svg)

[Find the 209 medicines](https://difflabai.github.io/copd-perturb-gan/#need-new) · [One usable level](https://difflabai.github.io/copd-perturb-gan/#one-level) · [Model comparisons](MODELS.md) · [All 359 gaps](gaps.csv)

## Which experiment would help?

**Riluzole would inform 90 comparisons.** Three lists chose riluzole and 30 didn’t. That gives 3 × 30 = 90 comparisons. Two labs have already checked cell health near both levels. ParticleGAN picked it in one final run. The version using measured cells made the same choice. We still need both gene readings.

**Calcipotriene could settle 4 comparisons.** The only difference between the second ParticleGAN list and the same model using measured cells is calcipotriene versus rabeprazole. Rabeprazole already fell short. All five calcipotriene levels were too high. A valid result at lower levels could settle the count, including a possible tie. Verify the blood estimate and relevant exposure in the airway first.

The first question counts how many lists disagree about including one drug. The second asks where it is the last unknown difference. We held the earlier misses fixed. These are ways to prioritize measurements, not evidence a medicine works.

We compared each of the 33 top-ten lists with each other list once. Of 528 comparisons, 523 have at least one unknown difference. 4 medicines on the lists have [a growth test we could use](options.csv) at two proposed levels. Testing all 4 would inform **199 comparisons and settle none**. Every one still has other unknowns. The lists, including repeat runs, often overlap. They are not independent votes.

## Could a different blood study be enough?

We let the estimated amount of free drug in blood vary from zero to beyond every lab level. Each time, we took the highest measured level that fit and the nearest one at half that level or below. Both needed a large enough gene change and adequate cell growth. We kept the same cells, time and rules. This deliberately includes unrealistic limits.

| Why the original comparison is incomplete | Medicines |
|---|---:|
| Every possible pair missed the gene target at least once | 208 |
| A pair met the gene target but raised a growth warning, with no better pair | 1 |
| Only one usable level | 144 |
| A pair met the gene target only above the blood estimate | 3 |
| The drug identity needs checking | 3 |
| Total | **359** |

The first two rows give **209**. They stay incomplete. Another lab level can change the answer. Only **midostaurin and neratinib** cleared both checks at any higher limit. The first needed about four times our highest estimate of free drug in blood. The second needed about 2,936 times that estimate and reused a single growth measurement. Both missed at intermediate levels, in the individual samples and in our smoking checks. Terbinafine had a gene signal at over 42,000 times our highest estimate and lacked growth data.

The individual samples gave us pairs for **34** of the 144 single-level medicines when we ignored the blood limit. Two were on model lists, moclobemide and voriconazole. None of the 34 met the gene target twice. These samples overlap the published averages. They add no donors.

**If we reopen earlier misses too**, another 3 medicines have at least one pair with enough gene change and no recorded growth warning. Some lack growth data. Gefitinib could change at 10 µM, about 53 times our blood estimate. It did not hold up in the individual samples. Acetaminophen and diazoxide lack growth results at their alternative pairs.

[Exact pairs, estimates and individual samples](possible.csv) · [Other blood studies](../source_check/README.md) · [Earlier estimates](../media_limits/review.csv) · [Other growth tests](../growth_panels/README.md)

## How much turns on a single test?

| Ways to recheck the 209 | Still short at every possible limit |
|---|---:|
| Both the measured and ParticleGAN disease patterns give this answer | 209 |
| Allow any two levels at least twofold apart, even skipping a miss | 202 |
| Each possible pair includes a missed gene target measured on at least two plates | 168 |
| Also require two plates for both levels and no shared growth reading | 111 |
| Also check individual plates, solvent controls, alternative pairs and both disease patterns | **55** |

These are sensitivity checks. Sparse readings can fail the stricter evidence requirements even when the observed scores are identical. Blood concentrations are only a guide to exposure in tissue. Growth in other cells cannot establish safety.

[Earlier results](../parent_levels/current.csv) · [Both labs](../outside_growth/README.md) · [Smallest sets to compare](closest.csv) · [Methods and checks](REPLAY.md)
