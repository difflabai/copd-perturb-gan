# How we compared two types of diabetes medicine

22 December 2026 · [Main answer](DIABETES_CHOICE.md) · [Plan before the new predictions](https://github.com/difflabai/copd-perturb-gan/tree/b63a09c6d69ad755e80ba2f255ccbbc7241d767e/research/treatment/current_v17/DIABETES_CHOICE_PLAN.md) · [Choices before we joined the counts](https://github.com/difflabai/copd-perturb-gan/tree/e766c38f2e6b56c0fd7c79609badb315ba69dc55/research/treatment/current_v17/diabetes_choice)

**Our question was empagliflozin versus sitagliptin.** We also checked all 15 pairings of five SGLT2 inhibitors and three DPP-4 inhibitors. This study uses existing data. Trial descriptions, earlier research and some event names were already known. Saving a ranking before combining these files does not turn it into a prospective clinical trial.

## What we could compare directly

From [40,836 registrations](../trial_events/REPLAY.md), we found [49 possible matches](diabetes_choice/screen.csv). We kept 11 randomized trials with masked groups, at least 300 participants overall and the same background treatment policy. They covered seven different drug pairs and 6,689 people in the groups reporting serious adverse events. We combined disjoint doses within a trial and counted any common comparison group once. Five trials overlapped our earlier 97. The other six added **no informative comparison of a serious report of chronic obstructive pulmonary disease**.

We compared the odds of a report with an SGLT2 drug versus a DPP-4 drug within each study, then combined the information using an [exact calculation](metabolic_math.py). Below one means fewer reports in the SGLT2 group. An informative trial had complete counts and could distinguish the two arms. A missing term provided no information. A zero or an unbounded estimate can arise from a single event on one side. A dash means no estimate.

| Serious report | With counts out of 11 | Informative | Odds ratio | 95% interval |
| --- | ---: | ---: | ---: | --- |
| Chronic obstructive pulmonary disease | 3 | 3 | 0.309 | 0.005 to 6.170 |
| Infective exacerbation of chronic obstructive airways disease | 0 | 0 | — | — |
| Pneumonia | 6 | 5 | 0.390 | 0.034 to 2.803 |
| Diabetic ketoacidosis | 2 | 1 | 0.000 | 0.000 to 19.420 |
| Hypoglycaemia | 0 | 0 | — | — |
| Dehydration | 1 | 1 | 0.484 | 0.006 to 38.105 |
| Urinary tract infection | 2 | 2 | unbounded | 0.204 to unbounded |
| People with any serious report | 11 | 11 | 1.118 | 0.848 to 1.481 |
| Reported deaths | 3 | 2 | unbounded | 0.417 to unbounded |

For the exact drug pair, the odds ratio estimate reaches zero, with an upper 95% limit of 19.46. Leaving out either short dose study made no difference to the three informative counts. No study supplied the separate label for an infectious flare. The five informative pneumonia comparisons were also inconclusive.

**Harms.** In the selected groups, 154 of 4,117 versus 91 of 2,572 people had a serious event. Only three trials provided the separate death counts, 3 of 790 versus 0 of 795. The limited reporting, different durations and small numbers leave substantial uncertainty. Individual reports can overlap. We did not add them to estimate a total. The absence of a term here cannot rule out a known risk.

[Groups and denominators](diabetes_choice/groups_used.csv) · [Events](diabetes_choice/events.csv) · [Separate drug pairs](diabetes_choice/comparisons.csv) · [One trial left out](diabetes_choice/omissions.csv) · [Registry sources](diabetes_choice/sources.csv)

## Did the models add information?

[ParticleGAN 0.19.1 with Unified v17](FORMULATION_CHECK.md) estimated the tissue difference for whole lung. Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) received the resulting pattern, drug name and structure at a nominal 1 µM. We kept the first two positions, both directions of change and blank subtraction. All eight drugs plus the blank gave matching predictions on repeat. This is a predicted response. It does not measure exposure, tolerability or a clinical effect.

For each class we averaged its drug scores with equal weight. For the named pair we compared just the two drug scores. Those answers can differ. We counted a direction once per informative pair, even if it appeared in several studies.

| Method | Higher average | Named pick | Direction matched |
| --- | --- | --- | ---: |
| ParticleGAN v17 | SGLT2 | empagliflozin | 2 of 3 |
| ParticleGAN v21 | DPP-4 | empagliflozin | 3 of 3 |
| Measured tissue | DPP-4 | empagliflozin | 2 of 3 |
| Compressed tissue | DPP-4 | empagliflozin | 3 of 3 |
| Changed the question only | DPP-4 | empagliflozin | 2 of 3 |
| Changed the scoring only | DPP-4 | empagliflozin | 3 of 3 |
| Always SGLT2 | SGLT2 | empagliflozin | 2 of 3 |
| Always DPP-4 | DPP-4 | sitagliptin | 1 of 3 |

Empagliflozin ranked first of eight. Only three pairs had an event to compare. The model picked the side with fewer reports in two, just like always picking the SGLT2 drug. A simpler representation of the same tissue got all three right. Each rests on a single report. Subtracting the response in reference tissue switched the class choice to DPP-4 but kept empagliflozin.

No approach met the [planned test](DIABETES_CHOICE_PLAN.md) for an advantage of v17. It would need at least three informative pairs and a higher correct count than every main baseline even after omitting each trial. The [three disease decisions](diabetes_choice/family.csv) also required matching evidence from two sources after accounting for all three primary questions within each source. None qualified.

[Predictions](diabetes_choice/scores.csv) · [Class and drug choices](diabetes_choice/choices.csv) · [Observed directions](diabetes_choice/directions.csv) · [Robustness](diabetes_choice/accuracy.csv)

## What the separate survey could add

We used [MEPS](../daily_function/REPLAY.md), a US household survey. We kept people with diabetes reporting purchases during their first interview from 2013 onward, with one studied medicine from either class, in years containing both comparison groups. We required age 40 or older and reported emphysema or chronic bronchitis. The main outcome was a lung-related hospital stay in the second year. A purchase cannot establish continued use. We did not add these people to trial totals.

Seven survey starting years contributed both classes. Only five had both named drugs, with fewer than ten empagliflozin users and 17 sitagliptin users with follow-up. The combined emergency visit or admission, new stair difficulty and any hospital stay all lacked support. Admission history and current smoking data cannot establish duration since quitting or lung damage.

The [survey analysis](diabetes_meps.py) uses the original design and weights, then balances the groups on recorded health, other medicines, demographics and year. We required at least 100 eligible and 80 measured per group, 10 with and 10 without the outcome per group, 12 clusters per side and 12 design degrees of freedom, effective counts of 45 or more and standardized differences at most 0.10. Secondary checks used the earlier limits of 40 measured, 10 with and 10 without the outcome, eight clusters and eight degrees of freedom, effective counts of 25 and balance within 0.15. Unsupported estimates are withheld. Treatment choice, kidney function, diabetes severity and unrecorded health changes can bias comparisons.

[Coverage](diabetes_choice/coverage.csv) · [Primary survey estimates](diabetes_choice/survey.csv) · [Secondary checks](diabetes_choice/checks.csv)

## Reproduce the results

Use [the same Python environment](RELEASE.md) from this directory. Check saved outputs offline.

```sh
python -B diabetes_infer.py --saved
python -B diabetes_rank.py --check
python -B diabetes_events.py --check
python -B diabetes_eval.py --check
python -B -m unittest test_diabetes_choice
```

For a full check, use the [original trial pages](../trial_events/REPLAY.md) as `$LABELS`, [MEPS files](../daily_function/REPLAY.md) as `$MEPS`, and the same model and wheel as in [the tissue replay](FORMULATION_CHECK.md). Store the registry results outside the checkout. Only run the download command when refreshing an external cache. Changes in a source file require review.

```sh
python -B diabetes_arms.py "$LABELS" --check
python -B diabetes_infer.py "$GEMMA" --wheel "$WHEEL" --prepare --check
python -B diabetes_infer.py "$GEMMA" --wheel "$WHEEL" --check
python -B diabetes_rank.py --check
python -B diabetes_events.py --cache "$EVENTS" --download
python -B diabetes_events.py --cache "$EVENTS" --check
python -B diabetes_meps.py "$MEPS" --check
python -B diabetes_eval.py --peers "$PEER1/summary.json" "$PEER2/summary.json" --check
```

Set `$PEER1` and `$PEER2` to the corresponding diabetes_choice directories in [osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/tree/e81dc2bf388fc0c76904c5284ea244a3c0a021fe/research/treatment/current_v17/diabetes_choice) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/tree/76abaaf26d88a7e9d7c3d55b7d60e18865061c9f/research/treatment/current_v17/diabetes_choice). These links fix the versions used here.
