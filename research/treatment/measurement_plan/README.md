# Did more comparisons uncover a treatment?

**No new drug passed both lab checks.** Looking at all usable amounts gave us **5,156 head-to-head comparisons, up from 1,270**. The first and remaining readings agreed on the order only 59% of the time. ParticleGAN did not improve on simple regression. [Compare any matched pair](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare) · [Results and uncertainty](HEAD_TO_HEAD.md)

**We tested 325 more compounds. None repeated the required gene response at both amounts.** We can now check neural predictions on 45 chemical families. A simple average got 56.7% right. ParticleGAN got 55.5% and 53.3%. [Different families](OUTSIDE.md) · [Coverage for 162 questions](EXPANDED.md)

**Keeping lab batches separate cut the lung score from about 55% to 50%.** Correcting how we taught the search helped on a problem with a known answer. Real measurements still left us short of usable examples. Removing just as much training data at random often hurt too. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [What we changed](BATCH.md)

**Finding 1,509 missing measurements gave us better comparisons.** A typical COPD pair had 101 matching training families, up from four. The two new ParticleGAN runs got 55% and 56% right. A simple rule got 56%. None of the five positive compounds used to start the matched searches was free of growth warnings. [Compare the studies](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [What we tried](MATCHING.md)

**ParticleGAN 0.19.0 fixed the repeated lists.** Out of 24 attempts, the new recipe proposed about 20 different top tens, up from about one. It still didn’t beat regression reliably. [Compare the runs](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals) · [What changed](PROPOSALS.md)

**We can rule out switching to the 18 December rankings without filling all 710 gaps.** Two lists share most of their picks in COPD and osteoporosis. In Alzheimer’s one run added a growth warning. If we keep all earlier misses, 55 tests get every difference down to one or two possible values. All 68 settle all 84 differences. If we [recheck single misses](REPEAT_BUDGET.md), those counts become 66 and 80. The decision stays the same. [Try a scenario](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html) · [How we know](BUDGET.md) · [Test list](../../../docs/comparisons/budget-steps.csv)

**We went from 85 to 241 comparisons using at least three other cell lines.** Checking 14 more drugs with fewer lines was possible, but the rankings became less reliable when we hid data. None of the additional drugs passed both lab checks. [Read the result](COVERAGE.md) · [All 255 comparisons](../../../docs/comparisons/expanded-results.csv)

**We can use other cells to make predictions for 258 of the 710 gaps.** We have two amounts for 162 and one usable amount for 96. A prediction still needs a lab check. [Find what’s missing for each medicine](https://difflabai.github.io/copd-perturb-gan/comparisons/#support) · [Which planned tests match?](SUPPORT.md)

**We found training examples at 578 of 600 amounts, up from 393.** CellGemma moved the only repeated signal from 20th to 5th. Both ParticleGAN runs already ranked it 2nd and the middle reading from other cells put it 1st. No new signal emerged. [What extra data changed](EXTEND.md) · [90 checks at one amount](GEMMA.md)

**A simple model picked the stronger gene response 58% of the time. ParticleGAN got 55% and 57%.** We hid results for 116 compounds under the conditions of 13 open COPD tests. All 116 fell short of a repeated response. [Why the order of two misses tells us so little](FAMILIES.md)

**We’d set aside 75 tests with repeat misses.** That would save 130 readings. In the Alzheimer’s study, a single miss sometimes hid two positives in other samples. [What we learned by hiding repeats](SINGLE.md) · [How the 710 gaps break down](https://difflabai.github.io/copd-perturb-gan/comparisons/#missing)

## Where do the first 19 tests come from?

**19 tests would help us judge both earlier versions.** Eighteen also check the third version. The original lists need 29 results and the corrected lists need 40. We only need 50 distinct drug and disease tests to learn all six differences in hit counts per disease in each version, if we keep earlier misses. No new medicine passed both lab checks. The original 710 incomplete comparisons remain open.

[19 shared tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both) · [All 50](../../../docs/comparisons/all-tests.csv) · [Find a medicine](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all) · [Reproduce the analysis](REPLAY.md)

## What can we learn before collecting more data?

We fixed a problem that pushed 43 medicines to the bottom of the Alzheimer’s rankings. We then asked which of two drugs had the stronger gene response when the lab used identical amounts. Across 659 comparisons in the osteoporosis study, the two revised ParticleGAN runs got 420 and 430 right. Direct regression got 417. We saw no clear advantage in any disease. [Correction and results](RESPONSES.md) · [Every matched pair](comparisons_at_same_levels.csv)

We checked whether each ParticleGAN run could find at least two more repeated signals than each of three simpler methods. With earlier misses kept, neither version in the bone study nor the original lung search could win by that much. All three revised searches also miss our growth warning requirement on the unresolved drugs. **No switch is justified.** [What the missing data can still change](margins.csv)

## How did we choose the original 29 tests?

[Original 29](../../../docs/comparisons/first-tests.csv) · [Original plan](PLAN.md)

Can we compare the models without filling every gap? Yes, for the difference in the **number of repeated signals** among ten picks. When two methods choose the same medicine, its result counts for both. The first ParticleGAN run and the simple median picked the same ten for COPD. They will tie on this question whatever happens in the lab.

| Comparisons in each disease | COPD | Osteoporosis | Alzheimer’s | Total |
|---|---:|---:|---:|---:|
| Missing in the original screen | 359 | 168 | 183 | 710 |
| Two levels with repeats in three or more other cell types | 59 | 18 | 61 | 138 |
| Picked by one method and left out by its competitor | 12 | 15 | 15 | 42 |
| Already missed at one or both levels | 5 | 8 | 0 | 13 |
| **Still need a first reading** | **7** | **7** | **15** | **29** |
| Maximum readings for these 29 if every stage passes | 28 | 28 | 60 | 116 |

We gave each method the same medicines and ten places in each disease. For both runs of ParticleGAN, the references were the median across other cell types, regression using measured inputs and regression using all inputs. For the 18 comparisons we would need 140 additional readings to fill every disputed record. **Starting with 29** is enough to find out which ones could still pass. Each first reading counts one drug on one plate at one level. A plate can carry many drugs. These counts exclude repeats after failed quality checks, controls, other safety measurements and functional tests.

The [18 ranges](differences.csv) give every missing result the chance to go either way. The second range keeps the observed misses. Six of the 13 already missed repeatedly even under a stricter check. For seven, one recorded miss is enough under the four-part rule. If a fresh study could replace old misses, use all 42. Shared picks still matter for total success rates. Adding the simple mean as another reference leaves 35 first tests. [All choices](choices.csv)

## Which comparisons have other lab data?

Only [four of the 29](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=four) have two distinct nearby growth readings that fit the earlier estimate of free drug in blood without a growth warning. They are useful for comparing methods. **None has passed the two-level gene test.** None of these four has growth data at both exact model levels.

| Disease and comparison | What we could learn | Limitation |
|---|---|---|
| COPD · levocetirizine | Both regression models picked it. Both ParticleGAN runs left it out. | Check exposure in the airways and whether mucus clearance and barrier function improve. |
| COPD · clotrimazole | Only one ParticleGAN run left it out. | We lack a comparable peak for the earlier proposal. The separate airway screen didn’t show high growth in both donors. |
| Osteoporosis · rabeprazole | Both regressions picked it. Neither ParticleGAN run did. | The earlier growth-supported plan uses lower levels. We need to measure bone formation as well as breakdown. |
| Alzheimer’s · cimetidine | The two ParticleGAN runs disagree. The earlier lists also disagree. | The earlier plan uses lower levels. A separate neuron result missed at a higher amount. Verify brain exposure, structure and function. |

Disulfiram and capivasertib have growth warnings. Keep both visible in the model audit. The remaining 23 have insufficient growth evidence under this rule. A growth result in another system cannot establish safety. Only imatinib, outside these 29, has an exact match to a retained plan among all [1,527 possible pairs](REPLAY.md). Other cell types cannot settle what happens in the target.

**Using the fewest new readings alone would be misleading.** Searching all pairs could cut the cost of complete records for the 138 comparisons from 489 to 468 readings. All 13 changed pairs already include a miss. Seven of those changes would replace a pair whose answer is still open. We kept the preselected levels for comparisons.

## Would stopping after one miss work?

Each level needs a positive first plate and a positive result from the remaining plates together. A miss at either level keeps that pair from passing. Replaying 236 observed pairs took **239 of 1,314** readings. We then tried every first plate and recalculated the remaining measurements. Across [2,429 choices](ORDER.md), the cost ranged from 239 to 241 and the same signal survived.

| Historical check | Medicines | All readings | Lower first | Possible totals | Signals |
|---|---:|---:|---:|---:|---:|
| COPD | 108 | 616 | 108 | 108 | 0 |
| Osteoporosis | 121 | 567 | 124 | 124 | 1 |
| Alzheimer’s | 7 | 131 | 7 | 7–9 | 0 |

[Pralatrexate](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/paired_levels/README.md) had a conflicting growth result. We would set it aside. The saving comes from a strict rule and many early misses. The larger the true hit rate, the less a shortcut can save. Three later group signals at single levels would have gone unseen. We still need full measurements for continuous scores, repeatability or a different definition of success.

## What can we already set aside?

**136 comparisons cannot pass if we keep the old readings at the earlier levels.** Filling those blanks would take 287 readings. Even if we set aside only the 75 backed by repeat misses, we save 130. The one unconfirmed signal in lung cells weakened when we accounted for smoking history. [See the calculation](REUSE.md) · [Find a result](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=skip)

## Did better blood data help?

**We recovered useful information for [five comparisons](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=updated).** In the lung and bone studies, both carglumic acid and vismodegib missed the gene target at the levels we could check. In the bone study, all the umeclidinium levels tested were too high to make this comparison. [See what we could set aside and what still needs measuring](EXPOSURE.md).

These checks use individual lab samples and specific blood measurements. We kept the original screen and the 29 tests unchanged.

## What did we learn about all 710?

* **552 originally needed gene readings.** At the earlier levels, 415 need two new levels, 93 need another level and 44 need only repeats. Completing these records at the earlier levels would take 1,950 readings. Allowing different levels reduces the minimum to 1,947. This is a separate question from comparing the models. [Every gap](gaps.csv)
* **158 initially needed a blood or identity check.** These can share [96 source reviews](reviews.csv), one for each exact medicine and issue. Of 93 needing an exposure check, 49 still lack two usable lab readings under the earlier generous limits. For 26, one review could inform two projects with pairs on file. None passed both checks in that analysis. All six form questions require the lab and product records to be checked separately.
* **32 earlier plans reduce to [26 combinations of medicine and levels](materials.csv).** Lorazepam appears at the same two levels in three diseases. Bosutinib, dabrafenib, nilutamide and riluzole each have a shared pair in two. Reuse the records, retain separate disease measurements. Nilutamide and riluzole have strict two-lab growth support in both projects.
* **Other lab outcomes add information to 289 rows.** We matched 156 to [growth in two donors](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/), 132 to [tau and cell energy in neurons](https://pmc.ncbi.nlm.nih.gov/articles/PMC6414424/) and one to the [published bone shortlist](https://www.mdpi.com/2227-9059/10/2/426). The other 33 matches to the bone library have no individual result. Leflunomide appeared in both the airway signals and the bone shortlist. The [parent exposure and lung concerns](../second_donor/EXPOSURE.md) remain. None of the seven signals had confirmed exposure in our earlier range. [Separate results](other_results.csv)

The [original search](https://difflabai.github.io/copd-perturb-gan/searches/) still has 340 misses, one study-dependent result and 710 gaps. The [gain from 85 to 236 comparisons](../paired_levels/README.md) concerns an additional check of the models on drugs with earlier results. None of the extra 151 closes an original gap. No finding here establishes treatment benefit, repair or acceptable harms in people.
