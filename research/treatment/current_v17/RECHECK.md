# Did a second airway test back any medicine?

**No medicine cleared the whole sequence.** The drug we’d check first for an explanation is **vorinostat**. It came eighth in its group, outside the five ParticleGAN picked. It had only one early reading, then passed two follow-ups. The cells carried an inherited CFTR defect. This cannot tell us whether it improves mucus clearance in an airway damaged by smoking.

![In 20 checks ParticleGAN found 14 passes, the lab score nine and a random forest 16.](../../../docs/matched-retests.svg)

## What helped make a prediction?

**Keep the first lab measurement.** With it, ParticleGAN found 14 confirmed results in 20 picks. Without it the same search got two. Of the 14, nine also had two passing first measurements. Five had only one. A random selection would average 1.75 confirmations. A random forest got **16**, spanning **15** chemical families. The difference between ParticleGAN and the forest was −2, with a 95% range from −5 to +4. A regression using all the inputs tied ParticleGAN.

We counted a pass when both [human bronchial cells](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267) and [rat thyroid cells](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402) gave active calls for the same sample. Six picks missed the rat check. Four of those missed both. The assays measure different responses. They tell us about the altered channel, not lung repair.

## What about existing medicines?

We checked [all 36 matches to a registry or our earlier list](recheck/medicines.csv) separately, including salts. None of the 25 eligible for ranking made the ParticleGAN list. Three of 21 submissions linked to phase 4 records passed the follow-ups. All three lack a second early reading. The nominal amounts below are the human half-response and the rat 35% response, in µM.

| Compound | Human | Rat | What else we found |
|---|---:|---:|---|
| Vorinostat | 0.933 | 14.17 | An [additional test](https://pubchem.ncbi.nlm.nih.gov/bioassay/1224863) gave one active call and one unspecified. Neither airway donor had high growth in a [separate study](../wider_tests/outcomes.csv) at 5 µM. |
| Quinestrol | 3.31 | 25.12 | It came 213th. A different submission was inactive in an [imaging test](https://pubchem.ncbi.nlm.nih.gov/bioassay/1224864) at 10 µM. |
| Daunorubicin hydrochloride | 7.44 | 0.856 | This salt was outside the single-component ranking. No evidence here of better airway function at a tolerable exposure. |

Semaxanib on the earlier list also passed the two follow-ups (10.84 and 3.24 µM) with one initial reading and no phase 4 match. A registry entry cannot establish present access. [The two previous free blood estimates for vorinostat](../original_screens/README.md) were about 0.35 and 0.92 µM. Neither establishes an active free concentration in airway lining fluid. We would need a repeatable improvement in mucus movement with the barrier intact in cells from people with smoking-related COPD.

## What did we gain by going back to the original files?

We recovered 1,168 submissions with matching test IDs out of [347,982 screened](https://pubchem.ncbi.nlm.nih.gov/bioassay/720511). Of 331 initial positives with two readings, 26 lacked a matched set of follow-ups. Only 54 passed the full sequence. We left 69 multi-component structures out of the prediction test. Of **1,099** remaining structures in 737 families, **96** passed both follow-ups, 1,002 fell short and one was unclear. Only 296 had both first readings. Restricting the choice to the 289 with a clear initial pass gave 14 confirmations in 20 for ParticleGAN. This was a selected set of retests.

We checked [four more experiments](recheck/additional_counts.csv). Two matched 11 and 14 compound IDs and the others matched none. None identified the same submission. None covered the 20 ParticleGAN choices. We kept the [chemical matches](recheck/additional.csv) separate.

## Did ParticleGAN improve the choice?

**We did not see a consistent advantage.** We withheld entire chemical families and selected five compounds in each of four groups. With a quarter, half and all of the training families, ParticleGAN got 9, 9 and 14 passes out of 20. The search added one confirmation over the best starting rule, changing just one pick. After removing the largest family or excluding structures familiar to the earlier neuron models by connectivity and any unknown tokens, the count remained 14.

<details>
<summary>Compare the search, the individual tests and the controls</summary>

Each row gets 20 slots. Families counts distinct passing families. Overlap counts shared choices with ParticleGAN. Pair order is the share of comparisons where a known pass ranked above a known miss from a different family in the same group, with half credit for a tie. The last column gives the 95% interval for **ParticleGAN passes minus this rule’s passes**, keeping predictions fixed and drawing whole families again 10,000 times within group. A zero in the interval means we cannot distinguish the results here. These intervals do not account for trying many rules.

| How we chose | Pass | Unclear | Families | Overlap | Pair order | Difference |
|---|---:|---:|---:|---:|---:|---:|
| **ParticleGAN** | 14 | 0 | 12 | 20 | 75.6% | — |
| First lab score | 9 | 0 | 8 | 6 | 73.9% | -1 to 9 |
| Logistic, first results only | 13 | 0 | 11 | 7 | 75.1% | -2 to 8 |
| Logistic, all inputs | 14 | 0 | 12 | 9 | 77.3% | -4 to 6 |
| Ridge, all inputs | 13 | 0 | 11 | 10 | 77.0% | -4 to 6 |
| Random forest | 16 | 0 | 15 | 13 | 76.2% | -5 to 4 |
| Best starting rule | 13 | 0 | 11 | 19 | 74.8% | 0 to 3 |
| Fresh random proposals | 13 | 0 | 11 | 18 | 75.4% | -2 to 3 |
| Small random changes | 14 | 0 | 12 | 18 | 74.6% | -2 to 2 |
| Always use the generator | 13 | 0 | 11 | 18 | 76.1% | -2 to 4 |
| ParticleGAN, seed 22 | 14 | 0 | 12 | 20 | 75.8% | 0 to 1 |
| ParticleGAN, seed 251 | 15 | 0 | 13 | 19 | 75.3% | -2 to 1 |
| Omit first readings | 2 | 0 | 2 | 2 | 70.4% | 6 to 17 |
| Omit six other screens | 13 | 0 | 13 | 8 | 76.8% | -4 to 7 |
| Omit chemistry and both networks | 9 | 0 | 9 | 8 | 71.4% | 0 to 10 |
| Omit both networks | 12 | 0 | 11 | 12 | 74.6% | -3 to 7 |
| Use published tokenizer | 14 | 0 | 12 | 18 | 75.3% | -2 to 3 |
| Optimize pairs only | 14 | 0 | 12 | 9 | 76.4% | -6 to 6 |
| Availability alone | 2 | 0 | 2 | 0 | 59.4% | 7 to 17 |
| Shuffled labels | 1 | 0 | 1 | 0 | 54.2% | 7 to 18 |

[ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) proposed weights for 16 inputs. We used the best 24 of 64 starting rules as examples, trained Unified v21 for 1,200 updates and tested 24 new proposals per seed on training groups. The best starter stayed if no proposal scored higher. We averaged the two chosen sets of weights. On the full comparison, a proposal beat the starter in **4 of eight** training runs. The 24 proposals produced an average of **17.3 distinct lists** per run in the held group. We completed 88 generator fits including training sizes and controls. Repeated fitting adds no independent observations.

The search used the initial assay, chemical similarity, [ChemBERTa](RECHECK_PLAN.md), three frozen neuron models as one representation and six other lab screens. The two learned representations model chemical structure. We did not run CellGemma on these submissions. The published tokenizer gave identical inputs for different compounds on 50 rows. Reading whole chemical symbols removed those collisions. That correction did not give a reliable gain. The neuron training list included 15 exact parents and 27 matches by connectivity. These screens supply different outcomes. [Input coverage](recheck/network_coverage.csv) · [Token audit](recheck/tokens.csv) · [All 115 rankings and subsets](recheck/orders.csv.gz) · [Paired comparisons and unresolved bounds](recheck/tests.csv)

</details>

## Trace the result

This is retrospective work with [known examples](../original_screens/README.md). We held the response for an entire family out of fitting, including preprocessing. We used only the lowest eligible submission per full chemical key, then rechecked every registered form separately. A compound can have several submissions. A different sample never fills a missing measurement in this analysis. The selected follow-up subset does not provide a pass rate for the original library.

[Plan](RECHECK_PLAN.md) · [Initial measurement audit](RECHECK_READINGS.md) · [Training decision](RECHECK_FIT_PLAN.md) · [Scores locked before grading](https://github.com/difflabai/copd-perturb-gan/commit/e5636466e6520ec9c3ceae553f32341b80eaa56d) · [All submitted samples and calls](recheck/results.csv.gz) · [All choices](recheck/chosen.csv.gz) · [Extra chemical matches](recheck/additional.csv) · [Replay](RECHECK_REPLAY.md)
