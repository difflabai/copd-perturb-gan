# Can we tell which diabetes medicine prevents COPD flare-ups?

**We still can’t tell which drug prevents more flare-ups.** We used ParticleGAN and Google’s CellGemma to choose between diabetes medicines. We then checked the choice against trial records. This retrospective analysis cannot guide an individual treatment change.

Our model picked **empagliflozin over sitagliptin**. In the [direct trial](https://clinicaltrials.gov/study/NCT01177813?tab=results), **0 of 447** on empagliflozin and **1 of 223** on sitagliptin had a serious COPD report. The record alone cannot tell us whether anyone had fewer treated attacks. We found no second direct trial with that outcome for this pair.

The [largest linagliptin comparison](https://clinicaltrials.gov/study/NCT01243424?tab=results) illustrates why we kept the drug pairs separate. Against glimepiride, our pick linagliptin had 23 versus 26 people with a COPD report plus 2 versus 1 with an explicitly named infective attack. Some could be the same people. This gives **23–25 of 3,023 versus 26–27 of 3,010** and a range of 95% odds intervals from 0.46 to 1.73. The [smaller comparison](https://clinicaltrials.gov/study/NCT00622284?tab=results) went the other way with 3 of 776 versus 0 of 775.

**What would change our mind?** Compare treated flare-ups, admissions, breathing and everyday activity in people who have both diabetes and confirmed smoking-related COPD. Match smoking exposure, time since quitting, obstruction, earlier attacks and inhaler use. Track [ketoacidosis and other harms](METABOLIC.md). A [31-person study](https://pubmed.ncbi.nlm.nih.gov/43051472/) reported better walking and symptom scores after three months on empagliflozin. It had no comparison group. This is a research question, with no evidence here for changing inhalers or repairing damaged lungs.

## What did our broader search recover?

We kept the [original 11 trials](DIABETES_CHOICE.md), then added 19 that compared diabetes medicines directly. We checked all 30 for serious reports under the original name and under related names.

| Search | First 11 with counts | Added 19 with counts | Total | Trials with a lower rate on one drug | Pairs we could score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original name | 3 of 11 | 9 of 19 | 12 of 30 | 10 | 8 |
| Broader definition | 3 of 11 | 10 of 19 | 13 of 30 | 11 | 9 |

Of 18,704 participants in the 13 trials with counts, 70 to 73 had a serious report under the broader definition. We included explicitly named COPD attacks, including those with infection. We excluded bronchitis alone. One trial listed zero in both groups and another listed one in each group of 359. We left missing counts blank. Two terms can refer to one person. In each arm we took the largest listed count as the minimum and the sum, capped at group size, as the maximum. The range covers only the reports we found. People whose event was never listed could change the result.

**No direct trial ruled out equal odds.** To score a pair, one medicine had to have a lower reported proportion under every possible overlap in at least one trial, with no other trial giving the opposite result. We kept a pair with conflicting results out of the score. We counted a pair once even if several trials tested it.

![Of 18 drug pairs, nine had a lower rate of serious COPD reports on one drug. Only two kept the same lead when we changed one case. Every trial was consistent with chance.](../../../docs/matched-reports.svg)

## Did ParticleGAN help us choose?

**We found no reliable advantage.** Using the broader definition, our model picked the drug with a lower reported rate in 5 of 11 trials and 4 of 9 pairs. The model matched 2 of 3 pairs in the original trials and 2 of 6 in the added trials. After we dropped one pair at a time, the results ranged from 3 of 8 to 4 of 8. Drug order was a convention, with no clinical meaning. A rule that always takes one side can look good in a very small test.

| How we chose | Pairs that matched the lower reported rate |
| --- | ---: |
| ParticleGAN 0.19.1 Unified v17 + CellGemma | 4 of 9 |
| Measured tissue + CellGemma | 5 of 9 |
| Compressed tissue + CellGemma | 5 of 9 |
| Unified v21 profile + CellGemma | 5 of 9 |
| Always the first drug listed | 7 of 9 |
| Always the second drug listed | 2 of 9 |

**How easy was it to change a result?** After seeing the counts, we tried adding or removing a single affected person in one trial arm, keeping its size fixed. We tried each possible arm in turn. The same drug kept the lead in 4 of 11 trials and 2 of 9 pairs. It missed both of those pairs. [Canagliflozin](https://clinicaltrials.gov/study/NCT00968812?tab=results) had 0 of 968 versus 2 of 482 on glimepiride. [Empagliflozin](https://clinicaltrials.gov/study/NCT01167881?tab=results) had 2 of 765 versus 1 of 780 on glimepiride. In each trial the model chose the group with the higher rate. With two or three cases these are weak tests. This tests sensitivity to one record. It cannot correct incomplete reporting.

## Can a common placebo connect more trials?

We compared each drug with its own placebo for the original COPD term. These trials enrolled people with type 2 diabetes and established cardiovascular disease. They followed people for about three years on average or at the median, with different safety reporting windows.

| Trial and medicine | Active | Placebo | Odds ratio (95% interval) |
| --- | ---: | ---: | ---: |
| [TECOS](https://pubmed.ncbi.nlm.nih.gov/26052984/) · sitagliptin | 13 of 7,266 | 30 of 7,274 | 0.43 (0.21–0.86) |
| [EMPA-REG](https://pubmed.ncbi.nlm.nih.gov/26378978/) · empagliflozin | 16 of 4,687 | 11 of 2,333 | 0.72 (0.31–1.73) |
| [VERTIS CV](https://pubmed.ncbi.nlm.nih.gov/32966714/) · ertugliflozin | 17 of 5,493 | 14 of 2,745 | 0.61 (0.28–1.33) |

We estimated how each of the last two drugs compared with sitagliptin **through placebo**. A ratio below one favors the other drug. The estimates and 95% intervals were 1.64 (0.55–5.17) for empagliflozin and 1.38 (0.48–4.09) for ertugliflozin. Both point away from our preference for those drugs. For sitagliptin in TECOS alone, P = 0.014 became 0.61 after [the earlier 45-question adjustment](metabolic/multiplicity.csv).

These [indirect comparisons](https://training.cochrane.org/handbook/current/chapter-11) share TECOS. Removing either study in a comparison removes that estimate. Risk, other treatments and opportunities to observe an event can differ across trials. The registry windows extend up to 68 months in TECOS, five years in EMPA-REG and about six years in VERTIS CV. None of the six tests across the three projects passed the joint adjustment.

<details>
<summary>How we predicted, counted and checked the results</summary>

We published [the rules](https://github.com/difflabai/copd-perturb-gan/blob/57157db6e770ed7f4ec01bda929423c2b4644d22/research/treatment/current_v17/MATCHED_REPORTS_PLAN.md) and [the scores](https://github.com/difflabai/copd-perturb-gan/blob/64d26cc4eb819e2e066a737a41efaec1654e5000/research/treatment/current_v17/matched_reports/scores.csv) before merging the additional counts into this comparison. Earlier trial results were already known. We kept all eight earlier scores, added five medicines with comparable 1 µM inputs and ran each new CellGemma question twice. This is a modeled input concentration. It says nothing about a clinical dose. We used the same [balanced ranking and measured controls](FORMULATION_CHECK.md) as before. A repeated prediction adds no patient.

For the primary analysis, we calculated exact conditional 95% odds intervals at both extreme overlaps. We used a fixed-margin conditional comparison of the two active versus placebo odds ratios and adjusted the six two-sided tests together by Holm’s method. We required the model to beat the controls, keep its advantage with each pair left out and identify at least two independent, clear results for a pair with relevant patient evidence. None did. We added the [one-case check](https://github.com/difflabai/copd-perturb-gan/blob/30d06fcc665283e38bd5ddf277b15eb4c20106c4/research/treatment/current_v17/matched_reports_stress.py) after [saving the main results](https://github.com/difflabai/copd-perturb-gan/blob/3f47a28af44d470445bd0e78dcc81dc846d19a6b/research/treatment/current_v17/matched_reports/evaluation.json).

* [Trials, arm IDs, dates, blinding and reporting windows](matched_reports/protocols.csv) · [Terms and denominators](matched_reports/terms.csv) · [Other serious events and deaths](matched_reports/controls.csv)
* [Scores](matched_reports/scores.csv) · [Every trial](matched_reports/trial_errors.csv) · [Every pair](matched_reports/pairs.csv) · [Coverage](matched_reports/recovery.csv) · [Controls and chance](matched_reports/accuracy.csv) · [Remove a pair](matched_reports/omissions.csv)
* [Change one report](matched_reports/stress_trials.csv) · [Effect on drug pairs](matched_reports/stress_pairs.csv) · [Model after changes](matched_reports/stress_summary.csv)
* [Within each placebo trial](matched_reports/within.csv) · [Indirect estimates and adjusted tests](matched_reports/bridge.csv)

Use the [project environment](RELEASE.md) in this directory to check the saved model outputs and counts, then repeat the analysis.

```sh
export PYTHONPATH=..:../trial_effects
python matched_reports_infer.py --check
python matched_reports_counts.py --check
python matched_reports_eval.py --check
python matched_reports_stress.py --check
python -m unittest test_matched_reports test_matched_reports_stress
```

For a new inference check, pass the model snapshot and the release wheel to [the inference script](matched_reports_infer.py). Use `--prepare --check` for the prompts, then `--check` for inference. For raw extraction use [the counts script](matched_reports_counts.py) with `--archive` and `--active` pointing to the [earlier archives](METABOLIC.md) and [direct trial snapshot](DIABETES_CHOICE.md). Check hashes before interpreting an updated registry.

</details>
