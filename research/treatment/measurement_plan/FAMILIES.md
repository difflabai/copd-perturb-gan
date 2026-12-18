# Did the models pick the stronger response?

**A simple model picked the stronger response 58% of the time. ParticleGAN got 55% and 57%.** We can now check the search under the conditions of 13 missing COPD tests. We hid results for other compounds measured under the same conditions and predicted which would do better. All 116 comparison compounds fell short of the repeated gene response we wanted. A better guess about the order of two misses still leaves us without a treatment lead.

[See the chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#families) · [The 13 COPD tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=openmatch) · [Plan](FAMILY_PLAN.md) · [Locked predictions](https://github.com/difflabai/copd-perturb-gan/commit/061838705cd13bc1eaed324f61be7b0a4b0a2b23) · [Reproduce](REPLAY.md#compare-other-families)

## Should we trust a rank enough to change the next test?

**No.** Both ParticleGAN runs beat a coin flip on this internal test. Neither improved on a simple calculation using the measured responses in three other cell lines. For papaverine’s particular conditions, the two runs got 50.6% and 53.0% right across 949 comparisons of other compounds. Both ranges of uncertainty include 50%. The four missing lung cell readings for papaverine still matter.

| How we chose between two compounds | Correct | 95% range |
|---|---:|---:|
| Simple model using measured responses in other cells (direct ridge) | 57.9% | 52.8–62.8% |
| ParticleGAN, seed 22 | 55.4% | 50.5–60.1% |
| ParticleGAN, seed 251 | 57.1% | 51.9–62.0% |
| Average response in other cells | 55.9% | 51.1–60.6% |
| Middle response in other cells | 54.9% | 50.4–59.3% |
| CellGemma alone, average of three predictions | 54.6% | 48.7–60.4% |

Compared with direct ridge on the same pairs, the differences were −2.5 percentage points (−6.2 to +1.1) and −0.8 (−3.1 to +1.5). Removing the three CellGemma inputs changed ParticleGAN’s accuracy by +0.7 and −0.4 points. Both intervals for that change include zero. No result met the [improvement rule](FAMILY_PLAN.md#what-would-change-our-mind).

Using 25%, 50%, 75% and all the available training families gave direct ridge **56.3%, 57.6%, 57.6% and 57.9%**. Most of the observed gain came in the first half. More comparisons using the same compounds cannot tell us how well the models find a rare positive.

## How much independent information is there?

The 13 open tests share eight sets of lab conditions. We compared compounds from 115 families in 6,748 head-to-head tests. There were 1,203 distinct pairs of compounds and 1,192 distinct pairs of families. One pair can appear at several amounts or in several sets of cell lines. We averaged the fraction correct for each of the 13 questions. Giving each of the eight sets of conditions one vote instead gave 57.4% for direct ridge and 55.3% and 56.6% for ParticleGAN.

| Other checks, kept separate | Questions | Sets of conditions | Families | Unique compound pairs | Direct ridge | ParticleGAN 22 / 251 |
|---|---:|---:|---:|---:|---:|---:|
| COPD, one amount had already missed | 2 | 2 | 107 | 1,068 | 61.9% | 57.6% / 60.2% |
| Osteoporosis, one amount had already missed | 6 | 4 | 51 | 237 | 61.2% | 56.3% / 56.3% |
| Alzheimer’s, nearby amounts only | 14 | 7 | 52 | 245 | 47.3% | 50.1% / 46.6% |

Only one comparison compound, sapanisertib in the bone study, passed the repeated gene test. The same compound and amounts appeared under two sets of conditions. Of 22 comparisons involving that one result, direct ridge picked it 21 times and ParticleGAN picked it 16 and 21 times. This was a training compound we temporarily hid. It adds no independent treatment result. We saw no repeat hits among the other groups.

## Which tests gained useful comparisons?

The [earlier check](EXTEND.md) counted how many other drug families had a measurement at each amount. Different drugs could supply the two examples. We went back for **all** the eligible amounts, including ones we had only needed for the missing tests. We counted a family here only if **one compound** had both amounts. We required 30 families so a few similar compounds could not decide the result.

| Which tests had at least 30 families? | COPD | Osteoporosis | Alzheimer’s | Total |
|---|---:|---:|---:|---:|
| Tests with two amounts in other cells, before checking families | 68 | 26 | 68 | 162 |
| Both amounts in at least three lines, earlier data | 9 | 9 | 0 | 18 |
| Both amounts in at least three lines, full archive | 65 | 12 | 0 | 77 |
| At least three lines in common with the medicine | 23 | 6 | 0 | 29 |
| The same three lines across every comparison compound | 15 | 6 | 0 | 21 |
| Of those, still open if we keep existing misses | 13 | 0 | 0 | 13 |

**Papaverine in the COPD study** went from two to 98 families at both exact amounts in the same three lines. It is the only one of the 13 with two growth readings under the earlier blood estimate and no nearby warning. Four lung cell readings are still missing. That makes it useful for testing a prediction. We have no evidence here that it improves breathing. These data cannot establish safety.

**Rabeprazole in the osteoporosis study** has 43 families at the lower amount and 86 at the higher amount. Only 35 include a compound measured at both. Requiring three other lines at both amounts leaves 24 families. Requiring three of the six lines used for rabeprazole leaves nine. Fixing the same three lines for everyone leaves six. A new result could still [help compare the shortlists](RESPONSES.md#which-shared-test-has-the-most-supporting-information).

**For Alzheimer’s**, no comparison has more than two families under the strict rule. For [14 tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=nearbycells), other compounds have enough data at 0.37 and 1.11 µM. The tests use 0.37037 and 1.11111 µM. We keep these nearby amounts separate and never pool concentrations. An agreement on nearby amounts would still need checking at the intended ones.

[All 162 questions](../../../docs/comparisons/family-matches.csv) · [Which compounds matched](../../../docs/comparisons/family-members.csv)

## What counts as a match?

We started with 162 of the original 710 gaps. These have two usable concentrations in other cells. Of the 162, 114 could still pass if we retain the earlier gene readings. The other 48 already include a miss at an amount used for this comparison. A miss at an amount in a cell line cannot rule out a medicine for a person.

We recovered 4,305 qualifying study, compound and concentration combinations across 535 different compound identifiers. This includes 1,509 previously unused combinations. We require verified material, the same 24-hour time, at least two separate plates per amount in the target cell line and in each other line, and the same chemical parent. We exclude the target and its plates from the other lines. For the neural comparison we also exclude NEU. Each member of a family contributes at most one entry per test, with one compound selected per family. Plates and cells are technical measurements. They add no patients or donors.

For each missing comparison we chose the three available lines with the most qualifying families. We broke ties alphabetically and selected the first compound identifier in each family. We used only metadata. A fixed triple can be a subset of the lines originally available for the medicine. Tests sharing the same amount pair and triple share one comparison panel. There are 21 distinct panels for the 35 questions including nearby amounts. We do not have 35 independent studies.

The 30-family threshold, exact rule and limited allowance for nearby amounts were [recorded before fitting](https://github.com/difflabai/copd-perturb-gan/commit/f2f66a8c751d19827e41ee8cd554ce9755a8961c) after we inspected coverage. The nearby allowance permits a ratio of at most 1.002 in either direction at each concentration. Matching measurements from other cells cannot supply a missing result in the target cells. This analysis does not change any of the 710 original decisions.

## How we kept relatives out of the test

We used 91,691 distinct archived RNA profiles from other cell lines. We took turns hiding one of five groups of chemical families, including every amount and every related compound. Within each training set, we refit the prediction layers for CellGemma using five internal groups, and reran both ParticleGAN 0.18.1 searches with 24 examples and 1,200 steps. Eighteen of the 30 searches worked on the first attempt. Twelve needed the [recorded retry procedure](RETRY.md) after 22 numerical failures in total, including three runs that needed a circular shift. All 30 reproduced on refit. Numerical sensitivity remains a limitation.

Each comparison used one fitted model, the same two amounts and the same three other cell lines. Each drug’s score was its weaker prediction at the two amounts. We compared those scores with the lowest of four direct gene readings in the hidden cells, the first plate and the pooled remaining plates at each amount. No measured pair tied. We gave a prediction tie half credit. We recalculated the cutoff for a repeat response using only the other four groups in each study. All test groups contained comparable pairs.

The 95% ranges use 2,000 paired draws of whole chemical families within each held group, reusing the draws across questions and models. They describe the variation across families for fixed predictions. They leave out variation from changing the training population, model fitting and the choice of experiments. This is an internal check on previously used data. It cannot establish clinical benefit.

[All methods](../../../docs/comparisons/family-scores.csv) · [Paired differences](../../../docs/comparisons/family-gains.csv) · [Decisions](../../../docs/comparisons/family-decision.csv) · [Each set of conditions](../../../docs/comparisons/family-panels.csv) · [Each held group](../../../docs/comparisons/family-folds.csv) · [Cutoffs](../../../docs/comparisons/family-cutoffs.csv) · [Measurements](../../../docs/comparisons/family-observed.csv) · [Pair credits](../../../docs/comparisons/family-pairs.csv)
