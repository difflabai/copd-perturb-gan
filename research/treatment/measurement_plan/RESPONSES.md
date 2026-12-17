# What can we learn when data are scarce?

**We found a way to make a fairer comparison with the data we already have.** We can compare two drugs head to head if both were measured at exactly the same two amounts. The closest contest was in the osteoporosis study. Two ParticleGAN runs got 420 and 430 of 659 comparisons right. Direct regression got 417. We have no clear winner and no new treatment.

[Find the 19 shared tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both) · [All 50](../../../docs/comparisons/all-tests.csv) · [Frozen plan](RESPONSE_PLAN.md) · [Run it again](REPLAY.md)

## What was wrong with our search?

In the original Alzheimer’s comparison, 56 training examples covered only two nearly identical combinations of amounts. We subtracted the training mean and divided by a tiny spread. The most extreme unmeasured case was over 19,000 training standard deviations away on this scale. The two amount terms could overwhelm all 14 cell responses. All four fitted models ranked the same 18 medicines first, followed by the other 43 outside their training range. The median across cell lines did not use those amount terms.

We kept the original rankings. We replaced the two numeric amounts with the weaker measured gene response at each amount, taking the median across other cell lines after comparing the first plate with the remaining plates in each line. We still require both amounts in every reference line, at least three lines, a factor of at least two between levels, and both amounts within our earlier estimate of free drug in blood for the primary comparison. This change removes a numerical shortcut. A pattern in the data can still reveal the amount indirectly.

The two revised ParticleGAN lists now include six and seven of the 43. Each retained only four and three of its original ten, respectively. We do not know whether the replacements perform better in the missing cells. [Every score change](../../../docs/comparisons/response-shifts.csv) · [Old and revised ranks](joint.csv)

## Did it help on results we already have?

We replayed the [fixed plan](https://github.com/difflabai/copd-perturb-gan/commit/7bdd2a17f7cba6e6b69c4c4f71b320b286c1e963) on previously published measurements. We committed [scores and shortlists for all three projects](https://github.com/difflabai/copd-perturb-gan/commit/bd63b45dcccd709aebdf489a75150f33292d511a) and the [bone shortlist](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6dbc138c78089e7f4c7a28b74bc87679c0d28fb5) before joining outcomes for this replay. These results were already accessible. We need an independent set to confirm any improvement.

The table shows agreement between the predicted order and the actual order of the weakest measured gene response. A rank correlation of 1 means exact agreement, 0 means no tendency to order drugs together, and −1 means opposite order.

| Study | Held out drugs (families) | ParticleGAN before | ParticleGAN revised | Direct regression | Full regression | Median |
|---|---:|---:|---:|---:|---:|---:|
| COPD | 108 (98) | .225 / .190 | .207 / .112 | .171 | .169 | .157 |
| Osteoporosis | 121 (112) | .241 / .191 | .323 / .421 | .355 | .342 | .227 |
| Alzheimer’s | 7 (6) | −.643 / −.536 | −.536 / −.107 | 0 | .500 | −.571 |

* In the bone study, the changes from the original runs were +.082 (95% interval −.016 to +.195) and +.229 (+.063 to +.411). Compared with revised direct regression they were −.032 (−.231 to +.169) and +.066 (−.100 to +.236). The second run improved against its earlier self. Neither showed a reliable lead over direct regression.
* Of 236 results, only pralatrexate in the bone study had the repeated signal. All five rules picked it. A separate nearby growth reading was low. The stricter growth comparison lacked two distinct usable readings. This leaves an important reason to doubt the signal. Neither the knowledge of gene activity nor the growth check shows fracture prevention.
* In COPD neither version found a repeated signal. In Alzheimer’s we could not fill ten places. Neither comparison can tell us which method captures more hits. We left Alzheimer’s out of the ten-place leaderboard.
* Removing the blood limit gives a separate, overlapping set of 510 pairs. Among 251 lung, 239 bone and 20 neural results there were zero, two and zero repeated signals. Every main method found one of the two in the bone study. Success above the limit would not establish achievable exposure.

We used the released ParticleGAN 0.18.1 with the Alzheimer’s unified_v17 recipe, seeds 22 and 251. Each disease had its own search. ParticleGAN proposed combinations of 16 weights using 24 of 64 starting examples. We kept the original family splits, the 300, 750 and 1,200 step checkpoints, the same fitting and selection folds and simple random and starting-vector controls. Matched lines came from the same disease search. Direct regression uses nine measured inputs. Full regression and ParticleGAN also have seven summaries based on generated patterns. Both regressions use a penalty of one. The [scores](../../../docs/comparisons/response-scores.csv) include the 25%, 50%, 75% and full training curves, mean, median and weaker median. The [intervals](../../../docs/comparisons/response-intervals.csv) use 2,000 paired draws of whole drug families. The number of independent families, especially six in Alzheimer’s, limits this estimate.

## What if we hold the amounts exactly equal?

We added this question **after looking at the primary results**. We compared drugs from different families at identical low and high amounts in each study. We omitted tied outcomes and gave a tied prediction half credit. Removing the two numeric amount terms from the old models changes no such comparison. They cancel within each pair.

| Study | Drugs compared | Comparisons | ParticleGAN 22 | ParticleGAN 251 | Direct regression | Full regression |
|---|---:|---:|---:|---:|---:|---:|
| COPD | 98 | 758 | 430 | 427 | 434 | 433 |
| Osteoporosis | 115 | 659 | 420 | 430 | 417 | 410 |
| Alzheimer’s | 6 | 7 | 1 | 3 | 3 | 5 |

The rows do not represent additional experiments. Common amounts contribute more pairs and drugs occur in multiple pairs. We resampled whole families from the eligible drugs in each study, multiplied the two family counts for each pair and kept draws containing a comparison. For the bone study, the differences from direct regression were +0.5 percentage points (95% interval −11.0 to +13.1) and +2.0 (−8.3 to +13.4). Excluding nearby growth warnings left 554 comparisons with 325 and 338 right against 326 for direct regression. In COPD the same check left 467 with 263 and 275 right against 263. Missing growth evidence still limits both analyses. [Every pair](comparisons_at_same_levels.csv) · [Counts and uncertainty](same_amounts.csv)

## Which new results would change the answer?

For the 138 unresolved drug and disease pairs with matched data elsewhere, we compared ten picks from each run against ten each from median, direct regression and full regression. We need a hit or miss only where a pair of methods disagree to compute their difference in hit counts. Already observed misses stay fixed here. We did not fill any gap with a prediction.

| Disease | Original | Revised | Needed in both | Distinct tests | ParticleGAN changed at least one pick |
|---|---:|---:|---:|---:|---:|
| COPD | 7 | 8 | 4 | 11 | 6 |
| Osteoporosis | 7 | 4 | 4 | 7 | 4 |
| Alzheimer’s | 15 | 28 | 11 | 32 | 17 |
| **Total** | **29** | **40** | **19** | **50** | **27** |

These are 49 medicines across 50 drug and disease pairs. Each lacks both amounts in the target cells. We can start with 19 readings, up to 76 if all four readings are needed per test. All 50 need at most 200. These counts exclude controls, safety measurements and any follow-up. They do not cover total hit rates, functional outcomes or uncertainty about untested drugs. The [earlier screen](REUSE.md) and [different lower levels](README.md#which-comparisons-have-other-lab-data) answer separate questions.

## Can we rule out a win without any new measurements?

Our earlier standard requires two extra repeat signals per ten picks, for both runs against all three references. We calculated the smallest of the six differences for every possible assignment of missing hits. One calculation groups identical picks and counts assignments using binomial coefficients. A second enumerates two halves independently and matches the six differences. The complete counts agree. **The numbers of assignments do not give probabilities.**

| Disease | Best possible smallest difference, original | Revised | What this rules out |
|---|---:|---:|---|
| COPD | 0 | +2 | One original run exactly ties the median. The revised comparison reaches +2 in only one of 256 assignments. It needs disulfiram to pass despite a growth warning. |
| Osteoporosis | 0 | 0 | Neither version can win by two if we retain earlier misses. There are only 17 families. |
| Alzheimer’s | +2 | +4 | Both margins are possible. No single result decides the revised comparison. |

Even if we reopen **all** misses, the original lung comparison and revised bone comparison cannot win by two. The original bone margin becomes possible only if we reopen some misses. Growth warnings exceed at least one simpler shortlist in every revised search of these 138 pairs. No new measurements are needed to decline a switch under our current requirements. If the question is the exact hit-count differences, the 19 shared tests are the most reusable starting point.

For the original Alzheimer’s lists only 182 of 32,768 assignments reach this margin. Both carbamazepine and valproic acid must pass, and cimetidine, erythromycin and methocarbamol must miss. Those five outcomes alone are insufficient. This is a constraint on a model score. A [trial in 313 people with moderate Alzheimer’s](https://pubmed.ncbi.nlm.nih.gov/21810649/) found no slowing of decline with divalproex and reported adverse effects. The [short carbamazepine study](https://pubmed.ncbi.nlm.nih.gov/11739066/) concerned behavior. Neither result supports using these drugs to preserve memory here.

[Bounds with misses retained, repeat misses retained and all reopened](margins.csv) · [Each result held fixed in turn](constraints.csv) · [Coverage and warnings](shortlist_bounds.csv)

## Which shared test has the most supporting information?

The same methods disagree twice for one lung medicine (bupropion), one bone medicine (rabeprazole) and three in Alzheimer’s (valproic acid, febuxostat and deoxycholic acid). Only **rabeprazole** also has two nearby growth readings within the earlier blood estimate and no growth warning. The two regressions both placed it second originally and third after revision. Neither ParticleGAN run picked it in either version. This makes it a useful check of the search.

The missing gene measurements are in THP-1 cells at 0.00949668 and 0.0411523 µM. Six other cell lines have both levels. Growth readings at 0.009765625 and 0.0390625 µM use different amounts. Both proposed levels fit the earlier 0.0576 µM estimate and the lower revised estimate of about 0.0421 µM using [fasted and fed groups in the product monograph](https://sandoz-ca.cms.sandoz.com/sites/default/files/Media%20Documents/Sandoz%C2%AE%20Rabeprazole%20Monograph.pdf#page=36). A blood peak cannot establish active exposure in bone. The [product label, section 5.5](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1eb38279-0237-4967-be7a-c53a826c1138) warns of a possible association between high-dose or long-term use and fractures. **This comparison gives no reason to take rabeprazole for osteoporosis.**

Clotrimazole in COPD is the only other shared test with two nearby readings meeting that growth check. The updated exposure review is incomplete and the earlier airway check did not show high growth in both donors. Of the other 17, disulfiram and capivasertib have growth warnings and 15 have inadequate matching growth evidence. Keeping them in the accounting prevents a favorable selection of results. No new donors, patient outcomes or evidence of repair were added.
